import 'dart:convert';
import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/error/exceptions.dart';
import 'package:mobile_app/core/error/failures.dart';
import 'package:mobile_app/core/network/api_error_parser.dart';
import 'package:mobile_app/core/network/dio_client.dart';
import 'package:mobile_app/core/storage/local_image_storage.dart';
import 'package:mobile_app/features/screening/data/datasources/screening_local_data_source.dart';
import 'package:mobile_app/features/screening/data/datasources/screening_remote_data_source.dart';
import 'package:mobile_app/features/screening/data/models/analyze_response_model.dart';
import 'package:mobile_app/features/screening/data/repositories/screening_repository_impl.dart';
import 'package:mobile_app/features/screening/domain/entities/clinical_symptoms_input.dart';
import 'package:mobile_app/features/screening/domain/entities/screening_result.dart';
import 'package:mobile_app/features/screening/domain/usecases/screening_usecases.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_bloc.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_event.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_state.dart';
import 'package:mocktail/mocktail.dart';
import 'package:sqflite/sqflite.dart';

import '../../helpers/test_database.dart';

class _MockDioClient extends Mock implements DioClient {}

class _MockRemoteDataSource extends Mock implements ScreeningRemoteDataSource {}

ClinicalSymptomsInput _sampleSymptoms() => const ClinicalSymptomsInput(
      age: 45,
      gender: 'L',
      bodyLocation: 'FACE',
      isItching: true,
      isPainful: false,
      isGrowing: true,
      isBleeding: false,
      isChanged: true,
      isElevated: true,
      durationDays: 30,
    );

Future<AnalyzeResponseModel> _loadSuccessFixture(String code) async {
  final raw = await File('../docs/project-kit/fixtures/analyze_success_$code.json').readAsString();
  return AnalyzeResponseModel.fromJson(jsonDecode(raw) as Map<String, dynamic>);
}

void main() {
  setUpAll(() {
    initSqfliteFfi();
    registerFallbackValue(_sampleSymptoms());
    registerFallbackValue(FormData());
  });

  group('F-06 contract fixture parsing (ACK, BCC, NEV, errors, body locations)', () {
    test('parses analyze_success_ACK, BCC, and NEV fixtures accurately', () async {
      for (final (code, expectedSev) in [
        ('ACK', 'SEDANG'),
        ('BCC', 'TINGGI'),
        ('NEV', 'RENDAH'),
      ]) {
        final model = await _loadSuccessFixture(code);
        expect(model.primaryPrediction.diseaseCode, code);
        expect(model.primaryPrediction.severityLevel, expectedSev);
        expect(model.topPredictions.length, 3);
        expect(
          model.topPredictions.map((e) => e.rankOrder).toList(),
          [1, 2, 3],
        );
        expect(
          model.primaryPrediction.finalConfidence,
          model.topPredictions.first.fusionProb,
        );
        expect(
          model.medicalDisclaimer.toLowerCase(),
          contains('bukan merupakan diagnosis'),
        );
      }
    });

    test('parses all 5 standard error fixtures into ServerException & ServerFailure', () async {
      final raw = jsonDecode(
        await File('../docs/project-kit/fixtures/error_responses.json').readAsString(),
      ) as Map<String, dynamic>;

      for (final entry in raw.entries) {
        final status = int.parse(entry.key);
        final payload = entry.value as Map<String, dynamic>;
        final ex = parseErrorBody(status, payload);
        final failure = failureFromException(ex);

        expect(ex.statusCode, status);
        expect(ex.errorCode, payload['error_code']);
        expect(failure, isA<ServerFailure>());
        expect((failure as ServerFailure).message, payload['message']);
      }
    });

    test('BodyLocationInfo matches fixtures/body_location_labels.json', () async {
      final fixture = jsonDecode(
        await File('../docs/project-kit/fixtures/body_location_labels.json').readAsString(),
      ) as Map<String, dynamic>;
      expect(BodyLocationInfo.labels, fixture);
    });

    test('ScreeningRemoteDataSource sends all 9 clinical fields + duration_days via FormData', () async {
      final tmp = await Directory.systemTemp.createTemp('dermascan_remote_');
      try {
        final img = File('${tmp.path}/sample.jpg');
        await img.writeAsBytes([0xFF, 0xD8, 0xFF, 0xE0]);

        final bccJson = jsonDecode(
          await File('../docs/project-kit/fixtures/analyze_success_BCC.json').readAsString(),
        ) as Map<String, dynamic>;

        final mockDio = _MockDioClient();
        FormData? capturedForm;
        when(() => mockDio.postMultipart(any(), any())).thenAnswer((inv) async {
          capturedForm = inv.positionalArguments[1] as FormData;
          return bccJson;
        });

        final ds = ScreeningRemoteDataSourceImpl(mockDio);
        final res = await ds.analyzeScreening(
          imagePath: img.path,
          symptoms: _sampleSymptoms(),
        );

        expect(res.primaryPrediction.diseaseCode, 'BCC');
        expect(capturedForm, isNotNull);
        expect(capturedForm!.files.single.key, 'image');

        final fieldsMap = {for (final f in capturedForm!.fields) f.key: f.value};
        expect(fieldsMap, {
          'age': '45',
          'gender': 'L',
          'body_location': 'FACE',
          'is_itching': '1',
          'is_painful': '0',
          'is_growing': '1',
          'is_bleeding': '0',
          'is_changed': '1',
          'is_elevated': '1',
          'duration_days': '30',
        });
      } finally {
        await tmp.delete(recursive: true);
      }
    });
  });

  group('F-04 atomic save & orphan photo cleanup on DB rollback', () {
    late Directory tmpDir;
    late AppDatabase appDb;
    late Database db;
    late LocalImageStorage storage;
    late ScreeningLocalDataSourceImpl localDs;

    setUp(() async {
      tmpDir = await Directory.systemTemp.createTemp('dermascan_f04_');
      (appDb, db) = await openInMemoryDatabase();
      storage = LocalImageStorage(baseDirProvider: () async => tmpDir);
      localDs = ScreeningLocalDataSourceImpl(
        appDatabase: appDb,
        imageStorage: storage,
      );
    });

    tearDown(() async {
      await appDb.close();
      await tmpDir.delete(recursive: true);
    });

    test('rolls back all 3 tables AND deletes copied private photo when mid-transaction fails', () async {
      final userId = await insertUser(db);
      final srcPhoto = File('${tmpDir.path}/camera_capture.jpg');
      await srcPhoto.writeAsString('raw-photo-content');

      final validBcc = await _loadSuccessFixture('BCC');
      // Corrupt the 3rd prediction's diseaseCode so the transaction fails mid-way!
      final badResponse = AnalyzeResponse(
        inferenceTimeMs: validBcc.inferenceTimeMs,
        fusionWeights: validBcc.fusionWeights,
        primaryPrediction: validBcc.primaryPrediction,
        topPredictions: [
          validBcc.topPredictions[0],
          validBcc.topPredictions[1],
          const TopPrediction(
            rankOrder: 3,
            diseaseCode: 'UNKNOWN_DISEASE',
            diseaseName: 'Invalid',
            severityLevel: 'RENDAH',
            cnnProb: 1.0,
            lgbmProb: 1.0,
            fusionProb: 1.0,
          ),
        ],
        medicalDisclaimer: validBcc.medicalDisclaimer,
      );

      await expectLater(
        localDs.saveScreening(
          userId: userId,
          sourceImagePath: srcPhoto.path,
          lesionGroupId: 'grp-rollback',
          symptoms: _sampleSymptoms(),
          response: badResponse,
        ),
        throwsA(isA<CacheException>()),
      );

      // All 3 screening tables must remain empty
      expect(await countRows(db, 'screenings'), 0);
      expect(await countRows(db, 'clinical_symptoms'), 0);
      expect(await countRows(db, 'screening_predictions'), 0);

      // Private screening_images directory must contain 0 orphan files, while source stays intact
      final privateDir = Directory('${tmpDir.path}/screening_images');
      if (await privateDir.exists()) {
        expect(privateDir.listSync(), isEmpty);
      }
      expect(await srcPhoto.exists(), isTrue);
    });

    test('saves atomically, retrieves lesion groups, and updates user_notes', () async {
      final userId = await insertUser(db);
      final srcPhoto = File('${tmpDir.path}/capture_ok.jpg');
      await srcPhoto.writeAsString('photo-ok');

      final nev = await _loadSuccessFixture('NEV');
      final saved = await localDs.saveScreening(
        userId: userId,
        sourceImagePath: srcPhoto.path,
        lesionGroupId: 'uuid-lesion-1',
        symptoms: _sampleSymptoms(),
        response: nev,
      );

      expect(saved.screeningId, greaterThan(0));
      expect(await File(saved.savedImagePath).exists(), isTrue);
      expect(await countRows(db, 'screenings'), 1);
      expect(await countRows(db, 'clinical_symptoms'), 1);
      expect(await countRows(db, 'screening_predictions'), 3);

      final groups = await localDs.getLesionGroups(userId);
      expect(groups.length, 1);
      expect(groups.single.lesionGroupId, 'uuid-lesion-1');
      expect(groups.single.screeningCount, 1);
      expect(groups.single.latestBodyLocation, 'FACE');

      await localDs.updateNotes(
        screeningId: saved.screeningId,
        userNotes: 'Pantau 2 minggu lagi',
      );
      final rows = await db.query(
        'screenings',
        where: 'screening_id = ?',
        whereArgs: [saved.screeningId],
      );
      expect(rows.single['user_notes'], 'Pantau 2 minggu lagi');
    });
  });

  group('F-07, F-08, F-09 ScreeningBloc flows', () {
    late Directory tmpDir;
    late AppDatabase appDb;
    late Database db;
    late int userId;
    late File samplePhoto;
    late _MockRemoteDataSource mockRemote;
    late ScreeningRepositoryImpl repository;

    setUp(() async {
      tmpDir = await Directory.systemTemp.createTemp('dermascan_bloc_');
      (appDb, db) = await openInMemoryDatabase();
      userId = await insertUser(db);
      samplePhoto = File('${tmpDir.path}/draft_photo.jpg');
      await samplePhoto.writeAsString('jpeg-bytes');

      mockRemote = _MockRemoteDataSource();
      final localDs = ScreeningLocalDataSourceImpl(
        appDatabase: appDb,
        imageStorage: LocalImageStorage(baseDirProvider: () async => tmpDir),
      );
      repository = ScreeningRepositoryImpl(
        remoteDataSource: mockRemote,
        localDataSource: localDs,
      );
    });

    tearDown(() async {
      await appDb.close();
      await tmpDir.delete(recursive: true);
    });

    ScreeningBloc buildBloc() => ScreeningBloc(
          analyzeAndSaveScreening: AnalyzeAndSaveScreeningUseCase(repository),
          updateScreeningNotes: UpdateScreeningNotesUseCase(repository),
          uuidGenerator: () => 'fixed-uuid-1234',
        );

    blocTest<ScreeningBloc, ScreeningState>(
      'F-07: draft -> loading -> success persists 3 tables and emits ScreeningSuccessState',
      build: () {
        when(
          () => mockRemote.analyzeScreening(
            imagePath: any(named: 'imagePath'),
            symptoms: any(named: 'symptoms'),
          ),
        ).thenAnswer((_) async => _loadSuccessFixture('BCC'));
        return buildBloc();
      },
      act: (bloc) {
        bloc
          ..add(ImageSelectedEvent(samplePhoto.path))
          ..add(
            const SymptomUpdatedEvent(
              bodyLocation: 'FACE',
              symptomKey: SymptomKeys.isItching,
              symptomValue: true,
              durationDays: 14,
            ),
          )
          ..add(SubmitScreeningEvent(userId: userId, age: 36, gender: 'L'));
      },
      wait: const Duration(milliseconds: 250),
      expect: () => [
        isA<ScreeningDraftState>(),
        isA<ScreeningDraftState>(),
        isA<ScreeningLoadingState>()
            .having((s) => s.draft.lesionGroupId, 'lesionGroupId', 'fixed-uuid-1234'),
        isA<ScreeningSuccessState>()
            .having((s) => s.result.primaryPrediction.diseaseCode, 'code', 'BCC')
            .having((s) => s.result.lesionGroupId, 'lesionGroupId', 'fixed-uuid-1234'),
      ],
      verify: (_) async {
        expect(await countRows(db, 'screenings'), 1);
        expect(await countRows(db, 'clinical_symptoms'), 1);
        expect(await countRows(db, 'screening_predictions'), 3);
      },
    );

    test('F-08: network failure preserves draft; RetryScreeningEvent succeeds without re-filling', () async {
      var attempt = 0;
      when(
        () => mockRemote.analyzeScreening(
          imagePath: any(named: 'imagePath'),
          symptoms: any(named: 'symptoms'),
        ),
      ).thenAnswer((_) async {
        attempt++;
        if (attempt == 1) {
          throw const NetworkException();
        }
        return _loadSuccessFixture('ACK');
      });

      final bloc = buildBloc();
      bloc
        ..add(ImageSelectedEvent(samplePhoto.path))
        ..add(
          const LesionGroupSelectedEvent(
            isFollowUpMode: true,
            lesionGroupId: 'existing-lesion-group-99',
          ),
        )
        ..add(
          const SymptomUpdatedEvent(
            bodyLocation: 'ARM',
            symptomKey: SymptomKeys.isGrowing,
            symptomValue: true,
            durationDays: 21,
          ),
        )
        ..add(SubmitScreeningEvent(userId: userId, age: 50, gender: 'P'));

      await expectLater(
        bloc.stream,
        emitsThrough(isA<ScreeningFailureState>()),
      );

      final failedState = bloc.state as ScreeningFailureState;
      expect(failedState.failure, isA<NetworkFailure>());
      // Verify draft is 100% preserved!
      expect(failedState.draft.imagePath, samplePhoto.path);
      expect(failedState.draft.lesionGroupId, 'existing-lesion-group-99');
      expect(failedState.draft.bodyLocation, 'ARM');
      expect(failedState.draft.symptoms[SymptomKeys.isGrowing], isTrue);
      expect(failedState.draft.durationDays, 21);

      // Trigger retry without re-entering any form field
      bloc.add(const RetryScreeningEvent());
      await expectLater(
        bloc.stream,
        emitsInOrder([
          isA<ScreeningLoadingState>(),
          isA<ScreeningSuccessState>(),
        ]),
      );

      final successState = bloc.state as ScreeningSuccessState;
      expect(successState.result.primaryPrediction.diseaseCode, 'ACK');
      expect(successState.result.lesionGroupId, 'existing-lesion-group-99');
      expect(attempt, 2);

      await bloc.close();
    });

    blocTest<ScreeningBloc, ScreeningState>(
      'F-09: blocks submit with ValidationFailure when photo or bodyLocation is missing',
      build: buildBloc,
      act: (bloc) async {
        // Missing photo
        bloc.add(SubmitScreeningEvent(userId: userId, age: 30, gender: 'L'));
        await Future<void>.delayed(Duration.zero);
        // Has photo, but still missing bodyLocation
        bloc
          ..add(ImageSelectedEvent(samplePhoto.path))
          ..add(SubmitScreeningEvent(userId: userId, age: 30, gender: 'L'));
      },
      expect: () => [
        isA<ScreeningFailureState>()
            .having((s) => s.failure, 'failure', isA<ValidationFailure>()),
        isA<ScreeningDraftState>(),
        isA<ScreeningFailureState>()
            .having((s) => s.failure, 'failure', isA<ValidationFailure>())
            .having(
              (s) => s.failure.message,
              'msg',
              contains('Lokasi lesi'),
            ),
      ],
      verify: (_) {
        verifyNever(
          () => mockRemote.analyzeScreening(
            imagePath: any(named: 'imagePath'),
            symptoms: any(named: 'symptoms'),
          ),
        );
      },
    );
  });

  group('Clean Architecture layer lint (G-04)', () {
    test('screening domain/ and presentation/ do not import sqflite or dio', () async {
      final root = Directory('lib/features/screening');
      final dartFiles = root
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.dart'));

      for (final file in dartFiles) {
        final normalized = file.path.replaceAll(r'\', '/');
        if (normalized.contains('/domain/') || normalized.contains('/presentation/')) {
          final content = await file.readAsString();
          expect(content.contains('package:sqflite'), isFalse, reason: normalized);
          expect(content.contains('package:dio'), isFalse, reason: normalized);
        }
        if (normalized.contains('/domain/')) {
          final content = await file.readAsString();
          expect(content.contains('package:flutter/'), isFalse, reason: normalized);
        }
      }
    });
  });
}
