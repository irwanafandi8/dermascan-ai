import 'package:sqflite/sqflite.dart';

import '../../../../core/constants/db_constants.dart';
import '../../../../core/database/app_database.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/storage/local_image_storage.dart';
import '../models/history_models.dart';

abstract class HistoryLocalDataSource {
  Future<List<HistorySummaryModel>> getHistoryList(int userId);

  Future<List<HistoryLesionGroupModel>> getLesionGroups(int userId);

  Future<List<HistorySummaryModel>> getLesionTimeline({
    required int userId,
    required String lesionGroupId,
  });

  Future<HistoryDetailModel> getHistoryDetail(int screeningId);

  Future<void> updateNotes({
    required int screeningId,
    required String? userNotes,
  });

  Future<void> deleteScreening(int screeningId);
}

class HistoryLocalDataSourceImpl implements HistoryLocalDataSource {
  const HistoryLocalDataSourceImpl({
    required this.appDatabase,
    required this.imageStorage,
  });

  final AppDatabase appDatabase;
  final LocalImageStorage imageStorage;

  @override
  Future<List<HistorySummaryModel>> getHistoryList(int userId) async {
    try {
      final db = await appDatabase.database;
      final rows = await db.rawQuery(
        '''
SELECT s.screening_id, s.user_id, s.image_path, s.final_confidence,
       s.created_at, s.lesion_group_id,
       d.disease_code, d.disease_name, d.severity_level
  FROM screenings s
  JOIN diseases d ON d.disease_id = s.primary_disease_id
 WHERE s.user_id = ?
 ORDER BY s.created_at DESC, s.screening_id DESC
''',
        [userId],
      );
      return rows.map(HistorySummaryModel.fromMap).toList();
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat riwayat skrining: $e');
    }
  }

  @override
  Future<List<HistoryLesionGroupModel>> getLesionGroups(int userId) async {
    try {
      final db = await appDatabase.database;
      final rows = await db.rawQuery(
        '''
SELECT s.lesion_group_id,
       COUNT(*) AS n,
       MIN(s.created_at) AS first_at,
       MAX(s.created_at) AS last_at,
       (SELECT s2.image_path
          FROM screenings s2
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_image_path,
       (SELECT d.disease_code
          FROM screenings s2
          JOIN diseases d ON d.disease_id = s2.primary_disease_id
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_disease_code,
       (SELECT d.disease_name
          FROM screenings s2
          JOIN diseases d ON d.disease_id = s2.primary_disease_id
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_disease_name,
       (SELECT d.severity_level
          FROM screenings s2
          JOIN diseases d ON d.disease_id = s2.primary_disease_id
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_severity_level,
       (SELECT cs.body_location
          FROM clinical_symptoms cs
          JOIN screenings s2 ON s2.screening_id = cs.screening_id
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_body_location
  FROM screenings s
 WHERE s.user_id = ? AND s.lesion_group_id IS NOT NULL
 GROUP BY s.lesion_group_id
 ORDER BY last_at DESC
''',
        [userId],
      );
      return rows.map(HistoryLesionGroupModel.fromMap).toList();
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat kelompok lesi: $e');
    }
  }

  @override
  Future<List<HistorySummaryModel>> getLesionTimeline({
    required int userId,
    required String lesionGroupId,
  }) async {
    try {
      final db = await appDatabase.database;
      final rows = await db.rawQuery(
        '''
SELECT s.screening_id, s.user_id, s.image_path, s.final_confidence,
       s.created_at, s.lesion_group_id,
       d.disease_code, d.disease_name, d.severity_level
  FROM screenings s
  JOIN diseases d ON d.disease_id = s.primary_disease_id
 WHERE s.user_id = ? AND s.lesion_group_id = ?
 ORDER BY s.created_at ASC, s.screening_id ASC
''',
        [userId, lesionGroupId],
      );
      return rows.map(HistorySummaryModel.fromMap).toList();
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat linimasa lesi: $e');
    }
  }

  @override
  Future<HistoryDetailModel> getHistoryDetail(int screeningId) async {
    try {
      final db = await appDatabase.database;
      final screeningRows = await db.rawQuery(
        '''
SELECT s.*, d.disease_code, d.disease_name, d.severity_level,
       d.description, d.initial_recommendation, d.medical_disclaimer
  FROM screenings s
  JOIN diseases d ON d.disease_id = s.primary_disease_id
 WHERE s.screening_id = ?
 LIMIT 1
''',
        [screeningId],
      );
      if (screeningRows.isEmpty) {
        throw CacheException('Data riwayat skrining #$screeningId tidak ditemukan.');
      }

      final symptomRows = await db.query(
        DbTables.clinicalSymptoms,
        where: '${ClinicalSymptomsColumns.screeningId} = ?',
        whereArgs: [screeningId],
        limit: 1,
      );
      if (symptomRows.isEmpty) {
        throw CacheException('Data gejala klinis untuk skrining #$screeningId tidak ditemukan.');
      }

      final predictionRows = await db.rawQuery(
        '''
SELECT p.rank_order, p.cnn_prob, p.lgbm_prob, p.fusion_prob,
       d.disease_code, d.disease_name, d.severity_level
  FROM screening_predictions p
  JOIN diseases d ON d.disease_id = p.disease_id
 WHERE p.screening_id = ?
 ORDER BY p.rank_order ASC
''',
        [screeningId],
      );

      return HistoryDetailModel.fromRows(
        screeningRow: screeningRows.first,
        symptomRow: symptomRows.first,
        predictionRows: predictionRows,
      );
    } on AppException {
      rethrow;
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat detail skrining: $e');
    }
  }

  @override
  Future<void> updateNotes({
    required int screeningId,
    required String? userNotes,
  }) async {
    try {
      final db = await appDatabase.database;
      final updated = await db.update(
        DbTables.screenings,
        {ScreeningsColumns.userNotes: userNotes},
        where: '${ScreeningsColumns.screeningId} = ?',
        whereArgs: [screeningId],
      );
      if (updated == 0) {
        throw CacheException('Data skrining #$screeningId tidak ditemukan.');
      }
    } on AppException {
      rethrow;
    } on DatabaseException catch (e) {
      throw CacheException('Gagal menyimpan catatan: $e');
    }
  }

  @override
  Future<void> deleteScreening(int screeningId) async {
    try {
      final db = await appDatabase.database;
      // DATABASE.md section 6.4: read image_path -> DELETE (ON DELETE CASCADE) -> delete file.
      final rows = await db.query(
        DbTables.screenings,
        columns: [ScreeningsColumns.imagePath],
        where: '${ScreeningsColumns.screeningId} = ?',
        whereArgs: [screeningId],
        limit: 1,
      );
      final imagePath = rows.isNotEmpty
          ? rows.first[ScreeningsColumns.imagePath] as String?
          : null;

      await db.delete(
        DbTables.screenings,
        where: '${ScreeningsColumns.screeningId} = ?',
        whereArgs: [screeningId],
      );

      if (imagePath != null) {
        await imageStorage.delete(imagePath);
      }
    } on DatabaseException catch (e) {
      throw CacheException('Gagal menghapus riwayat skrining: $e');
    }
  }
}
