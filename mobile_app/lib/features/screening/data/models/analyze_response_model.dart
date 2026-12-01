import '../../../../core/error/exceptions.dart';
import '../../domain/entities/screening_result.dart';

class FusionWeightsModel extends FusionWeights {
  const FusionWeightsModel({required super.cnn, required super.lgbm});

  factory FusionWeightsModel.fromJson(Map<String, dynamic> json) {
    return FusionWeightsModel(
      cnn: (json['cnn'] as num).toDouble(),
      lgbm: (json['lgbm'] as num).toDouble(),
    );
  }
}

class PrimaryPredictionModel extends PrimaryPrediction {
  const PrimaryPredictionModel({
    required super.diseaseCode,
    required super.diseaseName,
    required super.severityLevel,
    required super.cnnConfidence,
    required super.lgbmConfidence,
    required super.finalConfidence,
    required super.description,
    required super.initialRecommendation,
  });

  factory PrimaryPredictionModel.fromJson(Map<String, dynamic> json) {
    return PrimaryPredictionModel(
      diseaseCode: json['disease_code'] as String,
      diseaseName: json['disease_name'] as String,
      severityLevel: json['severity_level'] as String,
      cnnConfidence: (json['cnn_confidence'] as num).toDouble(),
      lgbmConfidence: (json['lgbm_confidence'] as num).toDouble(),
      finalConfidence: (json['final_confidence'] as num).toDouble(),
      description: json['description'] as String,
      initialRecommendation: json['initial_recommendation'] as String,
    );
  }
}

class TopPredictionModel extends TopPrediction {
  const TopPredictionModel({
    required super.rankOrder,
    required super.diseaseCode,
    required super.diseaseName,
    required super.severityLevel,
    required super.cnnProb,
    required super.lgbmProb,
    required super.fusionProb,
  });

  factory TopPredictionModel.fromJson(Map<String, dynamic> json) {
    return TopPredictionModel(
      rankOrder: (json['rank_order'] as num).toInt(),
      diseaseCode: json['disease_code'] as String,
      diseaseName: json['disease_name'] as String,
      severityLevel: json['severity_level'] as String,
      cnnProb: (json['cnn_prob'] as num).toDouble(),
      lgbmProb: (json['lgbm_prob'] as num).toDouble(),
      fusionProb: (json['fusion_prob'] as num).toDouble(),
    );
  }
}

class AnalyzeResponseModel extends AnalyzeResponse {
  const AnalyzeResponseModel({
    required super.inferenceTimeMs,
    required super.fusionWeights,
    required super.primaryPrediction,
    required super.topPredictions,
    required super.medicalDisclaimer,
  });

  factory AnalyzeResponseModel.fromJson(Map<String, dynamic> json) {
    try {
      final topRaw = json['top_predictions'] as List<dynamic>;
      final topList = topRaw
          .map((item) => TopPredictionModel.fromJson(item as Map<String, dynamic>))
          .toList();
      if (topList.isEmpty) {
        throw const FormatException('top_predictions kosong');
      }
      return AnalyzeResponseModel(
        inferenceTimeMs: (json['inference_time_ms'] as num).toInt(),
        fusionWeights: FusionWeightsModel.fromJson(
          json['fusion_weights'] as Map<String, dynamic>,
        ),
        primaryPrediction: PrimaryPredictionModel.fromJson(
          json['primary_prediction'] as Map<String, dynamic>,
        ),
        topPredictions: List<TopPrediction>.unmodifiable(topList),
        medicalDisclaimer: json['medical_disclaimer'] as String,
      );
    } catch (e) {
      throw ServerException(
        statusCode: 200,
        errorCode: 'INVALID_RESPONSE_SCHEMA',
        message: 'Respons analisis dari server tidak valid: $e',
      );
    }
  }
}

class LesionGroupSummaryModel extends LesionGroupSummary {
  const LesionGroupSummaryModel({
    required super.lesionGroupId,
    required super.screeningCount,
    required super.firstScreenedAt,
    required super.lastScreenedAt,
    super.latestBodyLocation,
    super.latestDiseaseName,
  });

  factory LesionGroupSummaryModel.fromMap(Map<String, Object?> map) {
    return LesionGroupSummaryModel(
      lesionGroupId: map['lesion_group_id'] as String,
      screeningCount: (map['n'] as num).toInt(),
      firstScreenedAt: map['first_at'] as String,
      lastScreenedAt: map['last_at'] as String,
      latestBodyLocation: map['latest_body_location'] as String?,
      latestDiseaseName: map['latest_disease_name'] as String?,
    );
  }
}
