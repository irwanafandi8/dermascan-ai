import 'package:sqflite/sqflite.dart';

import '../../../../core/constants/db_constants.dart';
import '../../../../core/database/app_database.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/storage/local_image_storage.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../../domain/entities/screening_result.dart';
import '../models/analyze_response_model.dart';

abstract class ScreeningLocalDataSource {
  Future<ScreeningResult> saveScreening({
    required int userId,
    required String sourceImagePath,
    required String lesionGroupId,
    required ClinicalSymptomsInput symptoms,
    required AnalyzeResponse response,
    String? userNotes,
  });

  Future<List<LesionGroupSummaryModel>> getLesionGroups(int userId);

  Future<void> updateNotes({
    required int screeningId,
    required String? userNotes,
  });
}

class ScreeningLocalDataSourceImpl implements ScreeningLocalDataSource {
  const ScreeningLocalDataSourceImpl({
    required this.appDatabase,
    required this.imageStorage,
  });

  final AppDatabase appDatabase;
  final LocalImageStorage imageStorage;

  @override
  Future<ScreeningResult> saveScreening({
    required int userId,
    required String sourceImagePath,
    required String lesionGroupId,
    required ClinicalSymptomsInput symptoms,
    required AnalyzeResponse response,
    String? userNotes,
  }) async {
    final db = await appDatabase.database;
    final savedImagePath = await imageStorage.copyToPrivate(sourceImagePath);

    try {
      final (screeningId, createdAt) = await db.transaction<(int, DateTime)>((txn) async {
        Future<int> resolveDiseaseId(String code) async {
          final rows = await txn.query(
            DbTables.diseases,
            columns: [DiseasesColumns.diseaseId],
            where: '${DiseasesColumns.diseaseCode} = ?',
            whereArgs: [code],
          );
          if (rows.isEmpty) {
            throw CacheException('Kode penyakit tidak dikenal di database lokal: $code');
          }
          return rows.first[DiseasesColumns.diseaseId]! as int;
        }

        final primaryDiseaseId = await resolveDiseaseId(
          response.primaryPrediction.diseaseCode,
        );

        final sid = await txn.insert(DbTables.screenings, {
          ScreeningsColumns.userId: userId,
          ScreeningsColumns.primaryDiseaseId: primaryDiseaseId,
          ScreeningsColumns.lesionGroupId: lesionGroupId,
          ScreeningsColumns.imagePath: savedImagePath,
          ScreeningsColumns.cnnConfidence: response.primaryPrediction.cnnConfidence,
          ScreeningsColumns.lgbmConfidence: response.primaryPrediction.lgbmConfidence,
          ScreeningsColumns.finalConfidence: response.primaryPrediction.finalConfidence,
          ScreeningsColumns.userNotes: userNotes,
        });

        await txn.insert(DbTables.clinicalSymptoms, {
          ClinicalSymptomsColumns.screeningId: sid,
          ClinicalSymptomsColumns.ageAtScreening: symptoms.age,
          ClinicalSymptomsColumns.gender: symptoms.gender,
          ClinicalSymptomsColumns.bodyLocation: symptoms.bodyLocation,
          ClinicalSymptomsColumns.isItching: symptoms.isItching ? 1 : 0,
          ClinicalSymptomsColumns.isPainful: symptoms.isPainful ? 1 : 0,
          ClinicalSymptomsColumns.isGrowing: symptoms.isGrowing ? 1 : 0,
          ClinicalSymptomsColumns.isBleeding: symptoms.isBleeding ? 1 : 0,
          ClinicalSymptomsColumns.isChanged: symptoms.isChanged ? 1 : 0,
          ClinicalSymptomsColumns.isElevated: symptoms.isElevated ? 1 : 0,
          ClinicalSymptomsColumns.durationDays: symptoms.durationDays,
        });

        for (final pred in response.topPredictions) {
          final predDiseaseId = await resolveDiseaseId(pred.diseaseCode);
          await txn.insert(DbTables.screeningPredictions, {
            ScreeningPredictionsColumns.screeningId: sid,
            ScreeningPredictionsColumns.diseaseId: predDiseaseId,
            ScreeningPredictionsColumns.cnnProb: pred.cnnProb,
            ScreeningPredictionsColumns.lgbmProb: pred.lgbmProb,
            ScreeningPredictionsColumns.fusionProb: pred.fusionProb,
            ScreeningPredictionsColumns.rankOrder: pred.rankOrder,
          });
        }

        final insertedRow = await txn.query(
          DbTables.screenings,
          columns: [ScreeningsColumns.createdAt],
          where: '${ScreeningsColumns.screeningId} = ?',
          whereArgs: [sid],
        );
        final rawCreated = insertedRow.isNotEmpty
            ? insertedRow.first[ScreeningsColumns.createdAt] as String?
            : null;
        final created = (rawCreated != null ? DateTime.tryParse(rawCreated) : null) ??
            DateTime.now();
        return (sid, created);
      });

      return ScreeningResult(
        screeningId: screeningId,
        userId: userId,
        lesionGroupId: lesionGroupId,
        savedImagePath: savedImagePath,
        inferenceTimeMs: response.inferenceTimeMs,
        fusionWeights: response.fusionWeights,
        primaryPrediction: response.primaryPrediction,
        topPredictions: response.topPredictions,
        symptoms: symptoms,
        medicalDisclaimer: response.medicalDisclaimer,
        userNotes: userNotes,
        createdAt: createdAt,
      );
    } catch (e) {
      // G-05 / DATABASE.md section 6.3: delete copied file when DB transaction fails.
      await imageStorage.delete(savedImagePath);
      if (e is AppException) rethrow;
      throw CacheException('Gagal menyimpan hasil skrining ke database lokal: $e');
    }
  }

  @override
  Future<List<LesionGroupSummaryModel>> getLesionGroups(int userId) async {
    try {
      final db = await appDatabase.database;
      final rows = await db.rawQuery(
        '''
SELECT s.lesion_group_id,
       COUNT(*) AS n,
       MIN(s.created_at) AS first_at,
       MAX(s.created_at) AS last_at,
       (SELECT cs.body_location
          FROM clinical_symptoms cs
          JOIN screenings s2 ON s2.screening_id = cs.screening_id
         WHERE s2.user_id = s.user_id AND s2.lesion_group_id = s.lesion_group_id
         ORDER BY s2.created_at DESC, s2.screening_id DESC
         LIMIT 1) AS latest_body_location,
       (SELECT d.disease_name
          FROM screenings s3
          JOIN diseases d ON d.disease_id = s3.primary_disease_id
         WHERE s3.user_id = s.user_id AND s3.lesion_group_id = s.lesion_group_id
         ORDER BY s3.created_at DESC, s3.screening_id DESC
         LIMIT 1) AS latest_disease_name
  FROM screenings s
 WHERE s.user_id = ? AND s.lesion_group_id IS NOT NULL
 GROUP BY s.lesion_group_id
 ORDER BY last_at DESC
''',
        [userId],
      );
      return rows.map(LesionGroupSummaryModel.fromMap).toList();
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat daftar kelompok lesi: $e');
    }
  }

  @override
  Future<void> updateNotes({
    required int screeningId,
    required String? userNotes,
  }) async {
    try {
      final db = await appDatabase.database;
      await db.update(
        DbTables.screenings,
        {ScreeningsColumns.userNotes: userNotes},
        where: '${ScreeningsColumns.screeningId} = ?',
        whereArgs: [screeningId],
      );
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memperbarui catatan skrining: $e');
    }
  }
}
