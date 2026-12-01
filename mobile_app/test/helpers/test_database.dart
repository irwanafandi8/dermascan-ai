import 'dart:io';

import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/database/disease_seeder.dart';
import 'package:sqflite/sqflite.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

/// Initializes sqflite FFI once (call from `setUpAll`).
void initSqfliteFfi() {
  sqfliteFfiInit();
  databaseFactory = databaseFactoryFfi;
}

Future<String> loadSeedAsset() => File('assets/seed/diseases_seed.json').readAsString();

DiseaseSeeder testSeeder() => DiseaseSeeder(loadJson: loadSeedAsset);

/// Fresh in-memory database (each call is an independent database).
Future<(AppDatabase, Database)> openInMemoryDatabase() async {
  final appDb = AppDatabase(seeder: testSeeder(), pathOverride: inMemoryDatabasePath);
  return (appDb, await appDb.database);
}

Future<int> insertUser(Database db, {String name = 'Budi'}) {
  return db.insert('users', {
    'full_name': name,
    'gender': 'L',
    'birth_date': '1990-05-17',
  });
}

Future<int> diseaseId(DatabaseExecutor db, String code) async {
  final rows = await db.query(
    'diseases',
    columns: ['disease_id'],
    where: 'disease_code = ?',
    whereArgs: [code],
  );
  return rows.first['disease_id']! as int;
}

Future<int> insertScreening(
  DatabaseExecutor db, {
  required int userId,
  required int primaryDiseaseId,
  String? lesionGroupId = 'grp-1',
  String imagePath = '/tmp/scr_1.jpg',
}) {
  return db.insert('screenings', {
    'user_id': userId,
    'primary_disease_id': primaryDiseaseId,
    'lesion_group_id': lesionGroupId,
    'image_path': imagePath,
    'cnn_confidence': 82.40,
    'lgbm_confidence': 71.20,
    'final_confidence': 78.48,
  });
}

Future<void> insertSymptoms(DatabaseExecutor db, int screeningId) async {
  await db.insert('clinical_symptoms', {
    'screening_id': screeningId,
    'age_at_screening': 45,
    'gender': 'L',
    'body_location': 'FACE',
    'is_itching': 1,
    'is_painful': 0,
    'is_growing': 1,
    'is_bleeding': 0,
    'is_changed': 1,
    'is_elevated': 1,
    'duration_days': 30,
  });
}

Future<void> insertPrediction(
  DatabaseExecutor db, {
  required int screeningId,
  required int diseaseRowId,
  required int rank,
}) async {
  await db.insert('screening_predictions', {
    'screening_id': screeningId,
    'disease_id': diseaseRowId,
    'cnn_prob': 40.0,
    'lgbm_prob': 30.0,
    'fusion_prob': 35.0,
    'rank_order': rank,
  });
}

Future<int> countRows(DatabaseExecutor db, String table) async {
  return Sqflite.firstIntValue(await db.rawQuery('SELECT COUNT(*) FROM $table')) ?? -1;
}
