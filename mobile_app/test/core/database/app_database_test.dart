import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/core/constants/db_constants.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/database/disease_seeder.dart';
import 'package:mobile_app/core/error/exceptions.dart';
import 'package:sqflite/sqflite.dart';

import '../../helpers/test_database.dart';

void main() {
  setUpAll(initSqfliteFfi);

  late AppDatabase appDb;
  late Database db;

  setUp(() async {
    (appDb, db) = await openInMemoryDatabase();
  });

  tearDown(() => appDb.close());

  group('F-01 schema & foreign keys', () {
    test('creates exactly the 5 tables and 3 indexes from DATABASE.md', () async {
      final tables = await db.rawQuery(
        "SELECT name FROM sqlite_master WHERE type = 'table' "
        "AND name NOT LIKE 'sqlite_%' AND name != 'android_metadata'",
      );
      expect(
        tables.map((r) => r['name']).toSet(),
        DbTables.all.toSet(),
      );

      final indexes = await db.rawQuery(
        "SELECT name FROM sqlite_master WHERE type = 'index' AND name LIKE 'idx_%'",
      );
      expect(indexes.map((r) => r['name']).toSet(), {
        'idx_screenings_user_date',
        'idx_screenings_lesion_group',
        'idx_predictions_screening_rank',
      });
    });

    test('PRAGMA foreign_keys is ON', () async {
      final result = await db.rawQuery('PRAGMA foreign_keys');
      expect(result.first.values.first, 1);
    });

    test('inserting a screening with a non-existent user_id fails', () async {
      final ack = await diseaseId(db, 'ACK');
      await expectLater(
        insertScreening(db, userId: 9999, primaryDiseaseId: ack),
        throwsA(isA<DatabaseException>()),
      );
      expect(await countRows(db, 'screenings'), 0);
    });

    test('CHECK constraints reject invalid gender and out-of-range scores', () async {
      await expectLater(
        db.insert('users', {'full_name': 'X', 'gender': 'Z', 'birth_date': '2000-01-01'}),
        throwsA(isA<DatabaseException>()),
      );

      final userId = await insertUser(db);
      final ack = await diseaseId(db, 'ACK');
      await expectLater(
        db.insert('screenings', {
          'user_id': userId,
          'primary_disease_id': ack,
          'image_path': '/tmp/x.jpg',
          'cnn_confidence': 150.0,
          'lgbm_confidence': 10.0,
          'final_confidence': 10.0,
        }),
        throwsA(isA<DatabaseException>()),
      );
    });

    test('column constants match the real schema', () async {
      final expected = <String, Set<String>>{
        DbTables.users: {
          UsersColumns.userId, UsersColumns.fullName, UsersColumns.gender,
          UsersColumns.birthDate, UsersColumns.createdAt, UsersColumns.updatedAt,
        },
        DbTables.diseases: {
          DiseasesColumns.diseaseId, DiseasesColumns.diseaseCode, DiseasesColumns.diseaseName,
          DiseasesColumns.severityLevel, DiseasesColumns.description,
          DiseasesColumns.initialRecommendation, DiseasesColumns.medicalDisclaimer,
        },
        DbTables.screenings: {
          ScreeningsColumns.screeningId, ScreeningsColumns.userId,
          ScreeningsColumns.primaryDiseaseId, ScreeningsColumns.lesionGroupId,
          ScreeningsColumns.imagePath, ScreeningsColumns.cnnConfidence,
          ScreeningsColumns.lgbmConfidence, ScreeningsColumns.finalConfidence,
          ScreeningsColumns.userNotes, ScreeningsColumns.createdAt,
        },
        DbTables.clinicalSymptoms: {
          ClinicalSymptomsColumns.symptomId, ClinicalSymptomsColumns.screeningId,
          ClinicalSymptomsColumns.ageAtScreening, ClinicalSymptomsColumns.gender,
          ClinicalSymptomsColumns.bodyLocation, ClinicalSymptomsColumns.isItching,
          ClinicalSymptomsColumns.isPainful, ClinicalSymptomsColumns.isGrowing,
          ClinicalSymptomsColumns.isBleeding, ClinicalSymptomsColumns.isChanged,
          ClinicalSymptomsColumns.isElevated, ClinicalSymptomsColumns.durationDays,
        },
        DbTables.screeningPredictions: {
          ScreeningPredictionsColumns.predictionId, ScreeningPredictionsColumns.screeningId,
          ScreeningPredictionsColumns.diseaseId, ScreeningPredictionsColumns.cnnProb,
          ScreeningPredictionsColumns.lgbmProb, ScreeningPredictionsColumns.fusionProb,
          ScreeningPredictionsColumns.rankOrder,
        },
      };
      for (final entry in expected.entries) {
        final info = await db.rawQuery('PRAGMA table_info(${entry.key})');
        expect(info.map((r) => r['name']).toSet(), entry.value, reason: entry.key);
      }
    });
  });

  group('F-02 disease seeder', () {
    test('seeds the 6 canonical classes in alphabetical order with correct severity', () async {
      final rows = await db.query('diseases', orderBy: 'disease_id ASC');
      expect(rows.map((r) => r['disease_code']).toList(), DiseaseSeeder.classOrder);

      final severity = {for (final r in rows) r['disease_code']: r['severity_level']};
      expect(severity, {
        'ACK': 'SEDANG',
        'BCC': 'TINGGI',
        'MEL': 'TINGGI',
        'NEV': 'RENDAH',
        'SCC': 'TINGGI',
        'SEK': 'RENDAH',
      });
      for (final r in rows) {
        expect(r['medical_disclaimer'], contains('bukan merupakan diagnosis'));
      }
    });

    test('is idempotent: calling twice keeps 6 rows', () async {
      final seeder = testSeeder();
      expect(await seeder.seedIfEmpty(db), 0);
      expect(await seeder.seedIfEmpty(db), 0);
      expect(await countRows(db, 'diseases'), 6);
    });

    test('stays at 6 rows after closing and reopening a file database', () async {
      final dir = await Directory.systemTemp.createTemp('dermascan_db_');
      final path = '${dir.path}/test.db';
      try {
        final first = AppDatabase(seeder: testSeeder(), pathOverride: path);
        expect(await countRows(await first.database, 'diseases'), 6);
        await first.close();

        final second = AppDatabase(seeder: testSeeder(), pathOverride: path);
        expect(await countRows(await second.database, 'diseases'), 6);
        await second.close();
      } finally {
        await dir.delete(recursive: true);
      }
    });

    test('bundled asset is identical to docs/project-kit/fixtures/diseases_seed.json', () async {
      final asset = jsonDecode(await loadSeedAsset());
      final fixture = jsonDecode(
        await File('../docs/project-kit/fixtures/diseases_seed.json').readAsString(),
      );
      expect(asset, fixture);
    });

    test('rejects a seed that does not contain exactly the 6 classes', () async {
      await db.delete('diseases');
      final bad = DiseaseSeeder(
        loadJson: () async => jsonEncode({
          'diseases': [
            {
              'disease_code': 'ACK',
              'disease_name': 'x',
              'severity_level': 'SEDANG',
              'description': 'x',
              'initial_recommendation': 'x',
              'medical_disclaimer': 'x',
            },
          ],
        }),
      );
      await expectLater(bad.seedIfEmpty(db), throwsA(isA<CacheException>()));
      expect(await countRows(db, 'diseases'), 0);
    });
  });

  group('F-03 atomic save of 1 screening + 1 symptoms + 3 predictions', () {
    test('commits all rows and supports the standard JOIN query', () async {
      final userId = await insertUser(db);
      final bcc = await diseaseId(db, 'BCC');
      final scc = await diseaseId(db, 'SCC');
      final ack = await diseaseId(db, 'ACK');

      final screeningId = await db.transaction((txn) async {
        final sid = await insertScreening(txn, userId: userId, primaryDiseaseId: bcc);
        await insertSymptoms(txn, sid);
        await insertPrediction(txn, screeningId: sid, diseaseRowId: bcc, rank: 1);
        await insertPrediction(txn, screeningId: sid, diseaseRowId: scc, rank: 2);
        await insertPrediction(txn, screeningId: sid, diseaseRowId: ack, rank: 3);
        return sid;
      });

      expect(await countRows(db, 'screenings'), 1);
      expect(await countRows(db, 'clinical_symptoms'), 1);
      expect(await countRows(db, 'screening_predictions'), 3);

      final history = await db.rawQuery(
        'SELECT s.screening_id, d.disease_code, d.severity_level '
        'FROM screenings s JOIN diseases d ON d.disease_id = s.primary_disease_id '
        'WHERE s.user_id = ? ORDER BY s.created_at DESC',
        [userId],
      );
      expect(history.single['screening_id'], screeningId);
      expect(history.single['disease_code'], 'BCC');
      expect(history.single['severity_level'], 'TINGGI');

      final top3 = await db.rawQuery(
        'SELECT d.disease_code FROM screening_predictions p '
        'JOIN diseases d ON d.disease_id = p.disease_id '
        'WHERE p.screening_id = ? ORDER BY p.rank_order ASC',
        [screeningId],
      );
      expect(top3.map((r) => r['disease_code']).toList(), ['BCC', 'SCC', 'ACK']);
    });

    test('rolls back every table when a later insert fails', () async {
      final userId = await insertUser(db);
      final bcc = await diseaseId(db, 'BCC');

      await expectLater(
        db.transaction((txn) async {
          final sid = await insertScreening(txn, userId: userId, primaryDiseaseId: bcc);
          await insertSymptoms(txn, sid);
          await insertPrediction(txn, screeningId: sid, diseaseRowId: bcc, rank: 1);
          // Unknown disease_id violates the foreign key -> whole transaction must roll back.
          await insertPrediction(txn, screeningId: sid, diseaseRowId: 9999, rank: 2);
        }),
        throwsA(isA<DatabaseException>()),
      );

      expect(await countRows(db, 'screenings'), 0);
      expect(await countRows(db, 'clinical_symptoms'), 0);
      expect(await countRows(db, 'screening_predictions'), 0);
    });

    test('lesion timeline query returns screenings in ascending date order', () async {
      final userId = await insertUser(db);
      final nev = await diseaseId(db, 'NEV');
      for (final stamp in ['2026-03-01 10:00:00', '2026-01-01 10:00:00', '2026-02-01 10:00:00']) {
        await db.insert('screenings', {
          'user_id': userId,
          'primary_disease_id': nev,
          'lesion_group_id': 'grp-A',
          'image_path': '/tmp/$stamp.jpg',
          'cnn_confidence': 70.0,
          'lgbm_confidence': 60.0,
          'final_confidence': 66.0,
          'created_at': stamp,
        });
      }
      final timeline = await db.rawQuery(
        'SELECT s.created_at FROM screenings s JOIN diseases d ON d.disease_id = s.primary_disease_id '
        'WHERE s.user_id = ? AND s.lesion_group_id = ? ORDER BY s.created_at ASC',
        [userId, 'grp-A'],
      );
      expect(
        timeline.map((r) => r['created_at']).toList(),
        ['2026-01-01 10:00:00', '2026-02-01 10:00:00', '2026-03-01 10:00:00'],
      );
    });
  });

  group('F-05 cascade and restrict', () {
    late int userId;
    late int screeningId;
    late int bcc;

    setUp(() async {
      userId = await insertUser(db);
      bcc = await diseaseId(db, 'BCC');
      screeningId = await insertScreening(db, userId: userId, primaryDiseaseId: bcc);
      await insertSymptoms(db, screeningId);
      for (var rank = 1; rank <= 3; rank++) {
        await insertPrediction(db, screeningId: screeningId, diseaseRowId: bcc, rank: rank);
      }
    });

    test('deleting a screening cascades to symptoms and predictions', () async {
      await db.delete('screenings', where: 'screening_id = ?', whereArgs: [screeningId]);
      expect(await countRows(db, 'screenings'), 0);
      expect(await countRows(db, 'clinical_symptoms'), 0);
      expect(await countRows(db, 'screening_predictions'), 0);
      expect(await countRows(db, 'users'), 1);
      expect(await countRows(db, 'diseases'), 6);
    });

    test('deleting a user cascades through all screening tables, keeps diseases', () async {
      final second = await insertScreening(db, userId: userId, primaryDiseaseId: bcc);
      await insertSymptoms(db, second);

      await db.delete('users', where: 'user_id = ?', whereArgs: [userId]);
      expect(await countRows(db, 'users'), 0);
      expect(await countRows(db, 'screenings'), 0);
      expect(await countRows(db, 'clinical_symptoms'), 0);
      expect(await countRows(db, 'screening_predictions'), 0);
      expect(await countRows(db, 'diseases'), 6);
    });

    test('deleting a disease that is referenced is blocked by RESTRICT', () async {
      await expectLater(
        db.delete('diseases', where: 'disease_id = ?', whereArgs: [bcc]),
        throwsA(isA<DatabaseException>()),
      );
      expect(await countRows(db, 'diseases'), 6);
      expect(await countRows(db, 'screenings'), 1);
    });

    test('a disease that is not referenced can still be deleted', () async {
      final mel = await diseaseId(db, 'MEL');
      expect(await db.delete('diseases', where: 'disease_id = ?', whereArgs: [mel]), 1);
      expect(await countRows(db, 'diseases'), 5);
    });
  });
}
