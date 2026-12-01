import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get_it/get_it.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/theme/app_theme.dart';
import 'package:mobile_app/features/history/domain/entities/history_entities.dart';
import 'package:mobile_app/features/history/presentation/cubit/history_cubit.dart';
import 'package:mobile_app/features/history/presentation/cubit/history_state.dart';
import 'package:mobile_app/features/history/presentation/pages/history_detail_page.dart';
import 'package:mobile_app/features/screening/domain/entities/clinical_symptoms_input.dart';
import 'package:mobile_app/features/screening/domain/entities/screening_result.dart';
import 'package:mobile_app/injection_container.dart';
import 'package:sqflite/sqflite.dart';

import '../../helpers/test_database.dart';

void main() {
  setUpAll(initSqfliteFfi);

  group('F-11 HistoryCubit offline CRUD, lesion timeline ASC, edit notes, cascade+file delete', () {
    late Directory tmpDir;
    late GetIt locator;
    late Database db;
    late int userId;

    setUp(() async {
      tmpDir = await Directory.systemTemp.createTemp('dermascan_history_');
      locator = GetIt.asNewInstance();
      await registerCoreDependencies(
        locator,
        apiBaseUrl: 'http://10.0.2.2:8000',
        databasePath: inMemoryDatabasePath,
        seedLoader: loadSeedAsset,
        profilePrefsDirProvider: () async => tmpDir,
        imageStorageBaseDirProvider: () async => tmpDir,
      );
      db = await locator<AppDatabase>().database;
      userId = await insertUser(db, name: 'Irwan Offline');
    });

    tearDown(() async {
      await locator<AppDatabase>().close();
      await tmpDir.delete(recursive: true);
    });

    Future<int> seedCompleteScreening({
      required String diseaseCode,
      required String lesionGroupId,
      required String createdAt,
      required String imagePath,
      double finalConfidence = 78.50,
    }) async {
      final primaryId = await diseaseId(db, diseaseCode);
      final ackId = await diseaseId(db, 'ACK');
      final nevId = await diseaseId(db, 'NEV');

      final sid = await db.insert('screenings', {
        'user_id': userId,
        'primary_disease_id': primaryId,
        'lesion_group_id': lesionGroupId,
        'image_path': imagePath,
        'cnn_confidence': 80.0,
        'lgbm_confidence': 77.0,
        'final_confidence': finalConfidence,
        'created_at': createdAt,
      });
      await insertSymptoms(db, sid);
      await insertPrediction(db, screeningId: sid, diseaseRowId: primaryId, rank: 1);
      await insertPrediction(db, screeningId: sid, diseaseRowId: ackId, rank: 2);
      await insertPrediction(db, screeningId: sid, diseaseRowId: nevId, rank: 3);
      return sid;
    }

    blocTest<HistoryCubit, HistoryState>(
      'emits [HistoryLoading, HistoryLoaded] offline with newest-first ordering',
      build: () => locator<HistoryCubit>(),
      setUp: () async {
        await seedCompleteScreening(
          diseaseCode: 'NEV',
          lesionGroupId: 'grp-1',
          createdAt: '2026-01-10 08:00:00',
          imagePath: '${tmpDir.path}/old.jpg',
          finalConfidence: 65.0,
        );
        await seedCompleteScreening(
          diseaseCode: 'BCC',
          lesionGroupId: 'grp-1',
          createdAt: '2026-02-15 09:30:00',
          imagePath: '${tmpDir.path}/new.jpg',
          finalConfidence: 82.0,
        );
      },
      act: (cubit) => cubit.loadHistory(userId),
      wait: const Duration(milliseconds: 200),
      expect: () => [
        const HistoryLoading(),
        isA<HistoryLoaded>()
            .having((s) => s.items.length, 'items.length', 2)
            .having((s) => s.items.first.diseaseCode, 'newest first', 'BCC')
            .having((s) => s.items.last.diseaseCode, 'oldest last', 'NEV')
            .having((s) => s.lesionGroups.length, 'groups count', 1)
            .having((s) => s.lesionGroups.single.screeningCount, 'group count', 2),
      ],
    );

    test('loadTimeline returns ASC order per lesion_group_id, loadDetail & updateNotes work offline', () async {
      final s1 = await seedCompleteScreening(
        diseaseCode: 'NEV',
        lesionGroupId: 'grp-timeline',
        createdAt: '2026-03-01 10:00:00',
        imagePath: '${tmpDir.path}/t3.jpg',
        finalConfidence: 74.0,
      );
      final s2 = await seedCompleteScreening(
        diseaseCode: 'ACK',
        lesionGroupId: 'grp-timeline',
        createdAt: '2026-01-01 10:00:00',
        imagePath: '${tmpDir.path}/t1.jpg',
        finalConfidence: 55.0,
      );
      final s3 = await seedCompleteScreening(
        diseaseCode: 'BCC',
        lesionGroupId: 'grp-timeline',
        createdAt: '2026-02-01 10:00:00',
        imagePath: '${tmpDir.path}/t2.jpg',
        finalConfidence: 68.0,
      );
      // Different group should not appear in grp-timeline
      await seedCompleteScreening(
        diseaseCode: 'SEK',
        lesionGroupId: 'grp-other',
        createdAt: '2026-01-15 10:00:00',
        imagePath: '${tmpDir.path}/other.jpg',
      );

      final cubit = locator<HistoryCubit>();
      final timelineRes = await cubit.loadTimeline(
        userId: userId,
        lesionGroupId: 'grp-timeline',
      );
      expect(timelineRes.isSuccess, isTrue);
      final timeline = timelineRes.valueOrNull!;
      expect(timeline.map((e) => e.screeningId).toList(), [s2, s3, s1]);

      // Load detail & update notes
      final detailBefore = (await cubit.loadDetail(s3)).valueOrNull!;
      expect(detailBefore.diseaseCode, 'BCC');
      expect(detailBefore.topPredictions.length, 3);
      expect(detailBefore.symptoms.bodyLocation, 'FACE');
      expect(detailBefore.medicalDisclaimer.toLowerCase(), contains('bukan merupakan diagnosis'));

      expect(
        await cubit.updateNotes(screeningId: s3, userNotes: 'Catatan perkembangan lesi'),
        isTrue,
      );
      final detailAfter = (await cubit.loadDetail(s3)).valueOrNull!;
      expect(detailAfter.userNotes, 'Catatan perkembangan lesi');

      await cubit.close();
    });

    test('deleteScreening cascades 3 SQLite tables AND deletes physical image file', () async {
      final photo = File('${tmpDir.path}/scr_delete_me.jpg');
      await photo.writeAsString('photo-bytes-to-remove');

      final sid = await seedCompleteScreening(
        diseaseCode: 'BCC',
        lesionGroupId: 'grp-del',
        createdAt: '2026-02-20 11:00:00',
        imagePath: photo.path,
      );

      expect(await photo.exists(), isTrue);
      expect(await countRows(db, 'screenings'), 1);
      expect(await countRows(db, 'clinical_symptoms'), 1);
      expect(await countRows(db, 'screening_predictions'), 3);

      final cubit = locator<HistoryCubit>();
      final deleted = await cubit.deleteScreening(userId: userId, screeningId: sid);
      expect(deleted, isTrue);

      // All 3 screening tables are empty, diseases catalog stays 6, physical file is deleted!
      expect(await countRows(db, 'screenings'), 0);
      expect(await countRows(db, 'clinical_symptoms'), 0);
      expect(await countRows(db, 'screening_predictions'), 0);
      expect(await countRows(db, 'diseases'), 6);
      expect(await photo.exists(), isFalse);
      expect((cubit.state as HistoryLoaded).items, isEmpty);

      await cubit.close();
    });
  });

  group('F-12 / G-06 HistoryDetailPage disclaimer & Clean Architecture audit', () {
    testWidgets('HistoryDetailPage always displays MedicalDisclaimerBanner', (tester) async {
      final detail = HistoryDetail(
        screeningId: 1,
        userId: 1,
        lesionGroupId: 'grp-1',
        imagePath: '/nonexistent/detail.jpg',
        cnnConfidence: 75.0,
        lgbmConfidence: 65.0,
        finalConfidence: 70.0,
        createdAt: DateTime(2026, 12, 1, 9, 0),
        diseaseCode: 'ACK',
        diseaseName: 'Actinic Keratosis',
        severityLevel: 'SEDANG',
        description: 'Bercak kasar akibat paparan UV.',
        initialRecommendation: 'Konsultasikan ke dokter kulit dan gunakan SPF 30+.',
        medicalDisclaimer:
            'Hasil ini merupakan skrining awal berbasis kecerdasan buatan dan bukan merupakan diagnosis medis resmi dokter.',
        symptoms: const ClinicalSymptomsInput(
          age: 50,
          gender: 'L',
          bodyLocation: 'FACE',
          isItching: true,
          isPainful: false,
          isGrowing: false,
          isBleeding: false,
          isChanged: false,
          isElevated: false,
        ),
        topPredictions: const [
          TopPrediction(
            rankOrder: 1,
            diseaseCode: 'ACK',
            diseaseName: 'Actinic Keratosis',
            severityLevel: 'SEDANG',
            cnnProb: 75.0,
            lgbmProb: 65.0,
            fusionProb: 70.0,
          ),
        ],
      );

      final locator = GetIt.asNewInstance();
      late Directory tmpDir;
      await tester.runAsync(() async {
        tmpDir = await Directory.systemTemp.createTemp('dermascan_detail_w_');
        await registerCoreDependencies(
          locator,
          apiBaseUrl: 'http://10.0.2.2:8000',
          databasePath: inMemoryDatabasePath,
          seedLoader: loadSeedAsset,
          profilePrefsDirProvider: () async => tmpDir,
          imageStorageBaseDirProvider: () async => tmpDir,
        );
      });
      final cubit = locator<HistoryCubit>();

      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.light(),
          home: BlocProvider<HistoryCubit>.value(
            value: cubit,
            child: HistoryDetailPage(screeningId: 1, initialDetail: detail),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('medical_disclaimer_banner')), findsOneWidget);
      expect(find.textContaining('bukan merupakan diagnosis medis resmi dokter'), findsOneWidget);
      expect(find.text('Risiko Sedang'), findsWidgets);

      await tester.runAsync(() async {
        await cubit.close();
        await locator<AppDatabase>().close();
        await tmpDir.delete(recursive: true);
      });
    });

    test('history domain/ and presentation/ have 0 dio/sqflite imports', () async {
      final root = Directory('lib/features/history');
      final files = root
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.dart'));

      for (final file in files) {
        final path = file.path.replaceAll(r'\', '/');
        if (path.contains('/domain/') || path.contains('/presentation/')) {
          final content = await file.readAsString();
          expect(content.contains('package:dio'), isFalse, reason: path);
          expect(content.contains('package:sqflite'), isFalse, reason: path);
        }
        if (path.contains('/domain/')) {
          final content = await file.readAsString();
          expect(content.contains('package:flutter/'), isFalse, reason: path);
        }
      }
    });
  });
}
