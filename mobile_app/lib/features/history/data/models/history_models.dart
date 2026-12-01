import '../../../screening/domain/entities/clinical_symptoms_input.dart';
import '../../../screening/domain/entities/screening_result.dart';
import '../../domain/entities/history_entities.dart';

DateTime _parseTimestamp(Object? raw) {
  if (raw is String) {
    final normalized = raw.contains(' ') ? raw.replaceFirst(' ', 'T') : raw;
    return DateTime.tryParse(normalized) ?? DateTime.now();
  }
  return DateTime.now();
}

class HistorySummaryModel extends HistorySummary {
  const HistorySummaryModel({
    required super.screeningId,
    required super.userId,
    super.lesionGroupId,
    required super.imagePath,
    required super.finalConfidence,
    required super.createdAt,
    required super.diseaseCode,
    required super.diseaseName,
    required super.severityLevel,
  });

  factory HistorySummaryModel.fromMap(Map<String, Object?> map) {
    return HistorySummaryModel(
      screeningId: (map['screening_id'] as num).toInt(),
      userId: (map['user_id'] as num).toInt(),
      lesionGroupId: map['lesion_group_id'] as String?,
      imagePath: map['image_path'] as String,
      finalConfidence: (map['final_confidence'] as num).toDouble(),
      createdAt: _parseTimestamp(map['created_at']),
      diseaseCode: map['disease_code'] as String,
      diseaseName: map['disease_name'] as String,
      severityLevel: map['severity_level'] as String,
    );
  }
}

class HistoryLesionGroupModel extends HistoryLesionGroup {
  const HistoryLesionGroupModel({
    required super.lesionGroupId,
    required super.screeningCount,
    required super.firstAt,
    required super.lastAt,
    super.latestImagePath,
    super.latestDiseaseCode,
    super.latestDiseaseName,
    super.latestSeverityLevel,
    super.latestBodyLocation,
  });

  factory HistoryLesionGroupModel.fromMap(Map<String, Object?> map) {
    return HistoryLesionGroupModel(
      lesionGroupId: map['lesion_group_id'] as String,
      screeningCount: (map['n'] as num).toInt(),
      firstAt: _parseTimestamp(map['first_at']),
      lastAt: _parseTimestamp(map['last_at']),
      latestImagePath: map['latest_image_path'] as String?,
      latestDiseaseCode: map['latest_disease_code'] as String?,
      latestDiseaseName: map['latest_disease_name'] as String?,
      latestSeverityLevel: map['latest_severity_level'] as String?,
      latestBodyLocation: map['latest_body_location'] as String?,
    );
  }
}

class HistoryDetailModel extends HistoryDetail {
  const HistoryDetailModel({
    required super.screeningId,
    required super.userId,
    super.lesionGroupId,
    required super.imagePath,
    required super.cnnConfidence,
    required super.lgbmConfidence,
    required super.finalConfidence,
    super.userNotes,
    required super.createdAt,
    required super.diseaseCode,
    required super.diseaseName,
    required super.severityLevel,
    required super.description,
    required super.initialRecommendation,
    required super.medicalDisclaimer,
    required super.symptoms,
    required super.topPredictions,
  });

  factory HistoryDetailModel.fromRows({
    required Map<String, Object?> screeningRow,
    required Map<String, Object?> symptomRow,
    required List<Map<String, Object?>> predictionRows,
  }) {
    final symptoms = ClinicalSymptomsInput(
      age: (symptomRow['age_at_screening'] as num).toInt(),
      gender: symptomRow['gender'] as String,
      bodyLocation: symptomRow['body_location'] as String,
      isItching: (symptomRow['is_itching'] as num).toInt() == 1,
      isPainful: (symptomRow['is_painful'] as num).toInt() == 1,
      isGrowing: (symptomRow['is_growing'] as num).toInt() == 1,
      isBleeding: (symptomRow['is_bleeding'] as num).toInt() == 1,
      isChanged: ((symptomRow['is_changed'] as num?)?.toInt() ?? 0) == 1,
      isElevated: ((symptomRow['is_elevated'] as num?)?.toInt() ?? 0) == 1,
      durationDays: (symptomRow['duration_days'] as num?)?.toInt(),
    );

    final top = predictionRows
        .map(
          (row) => TopPrediction(
            rankOrder: (row['rank_order'] as num).toInt(),
            diseaseCode: row['disease_code'] as String,
            diseaseName: row['disease_name'] as String,
            severityLevel: row['severity_level'] as String,
            cnnProb: (row['cnn_prob'] as num).toDouble(),
            lgbmProb: (row['lgbm_prob'] as num).toDouble(),
            fusionProb: (row['fusion_prob'] as num).toDouble(),
          ),
        )
        .toList();

    return HistoryDetailModel(
      screeningId: (screeningRow['screening_id'] as num).toInt(),
      userId: (screeningRow['user_id'] as num).toInt(),
      lesionGroupId: screeningRow['lesion_group_id'] as String?,
      imagePath: screeningRow['image_path'] as String,
      cnnConfidence: (screeningRow['cnn_confidence'] as num).toDouble(),
      lgbmConfidence: (screeningRow['lgbm_confidence'] as num).toDouble(),
      finalConfidence: (screeningRow['final_confidence'] as num).toDouble(),
      userNotes: screeningRow['user_notes'] as String?,
      createdAt: _parseTimestamp(screeningRow['created_at']),
      diseaseCode: screeningRow['disease_code'] as String,
      diseaseName: screeningRow['disease_name'] as String,
      severityLevel: screeningRow['severity_level'] as String,
      description: screeningRow['description'] as String,
      initialRecommendation: screeningRow['initial_recommendation'] as String,
      medicalDisclaimer: screeningRow['medical_disclaimer'] as String,
      symptoms: symptoms,
      topPredictions: List<TopPrediction>.unmodifiable(top),
    );
  }
}
