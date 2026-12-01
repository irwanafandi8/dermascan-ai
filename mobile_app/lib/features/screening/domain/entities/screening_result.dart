import 'package:equatable/equatable.dart';

import 'clinical_symptoms_input.dart';

class FusionWeights extends Equatable {
  const FusionWeights({required this.cnn, required this.lgbm});

  final double cnn;
  final double lgbm;

  @override
  List<Object?> get props => [cnn, lgbm];
}

class PrimaryPrediction extends Equatable {
  const PrimaryPrediction({
    required this.diseaseCode,
    required this.diseaseName,
    required this.severityLevel,
    required this.cnnConfidence,
    required this.lgbmConfidence,
    required this.finalConfidence,
    required this.description,
    required this.initialRecommendation,
  });

  final String diseaseCode;
  final String diseaseName;
  final String severityLevel;
  final double cnnConfidence;
  final double lgbmConfidence;
  final double finalConfidence;
  final String description;
  final String initialRecommendation;

  @override
  List<Object?> get props => [
        diseaseCode,
        diseaseName,
        severityLevel,
        cnnConfidence,
        lgbmConfidence,
        finalConfidence,
        description,
        initialRecommendation,
      ];
}

class TopPrediction extends Equatable {
  const TopPrediction({
    required this.rankOrder,
    required this.diseaseCode,
    required this.diseaseName,
    required this.severityLevel,
    required this.cnnProb,
    required this.lgbmProb,
    required this.fusionProb,
  });

  final int rankOrder;
  final String diseaseCode;
  final String diseaseName;
  final String severityLevel;
  final double cnnProb;
  final double lgbmProb;
  final double fusionProb;

  @override
  List<Object?> get props => [
        rankOrder,
        diseaseCode,
        diseaseName,
        severityLevel,
        cnnProb,
        lgbmProb,
        fusionProb,
      ];
}

/// Raw multimodal prediction returned by `POST /api/v1/screenings/analyze`.
class AnalyzeResponse extends Equatable {
  const AnalyzeResponse({
    required this.inferenceTimeMs,
    required this.fusionWeights,
    required this.primaryPrediction,
    required this.topPredictions,
    required this.medicalDisclaimer,
  });

  final int inferenceTimeMs;
  final FusionWeights fusionWeights;
  final PrimaryPrediction primaryPrediction;
  final List<TopPrediction> topPredictions;
  final String medicalDisclaimer;

  @override
  List<Object?> get props => [
        inferenceTimeMs,
        fusionWeights,
        primaryPrediction,
        topPredictions,
        medicalDisclaimer,
      ];
}

/// Complete persisted screening result after atomic 3-table SQLite save.
class ScreeningResult extends Equatable {
  const ScreeningResult({
    required this.screeningId,
    required this.userId,
    required this.lesionGroupId,
    required this.savedImagePath,
    required this.inferenceTimeMs,
    required this.fusionWeights,
    required this.primaryPrediction,
    required this.topPredictions,
    required this.symptoms,
    required this.medicalDisclaimer,
    this.userNotes,
    required this.createdAt,
  });

  final int screeningId;
  final int userId;
  final String lesionGroupId;
  final String savedImagePath;
  final int inferenceTimeMs;
  final FusionWeights fusionWeights;
  final PrimaryPrediction primaryPrediction;
  final List<TopPrediction> topPredictions;
  final ClinicalSymptomsInput symptoms;
  final String medicalDisclaimer;
  final String? userNotes;
  final DateTime createdAt;

  ScreeningResult copyWith({String? userNotes, bool clearUserNotes = false}) {
    return ScreeningResult(
      screeningId: screeningId,
      userId: userId,
      lesionGroupId: lesionGroupId,
      savedImagePath: savedImagePath,
      inferenceTimeMs: inferenceTimeMs,
      fusionWeights: fusionWeights,
      primaryPrediction: primaryPrediction,
      topPredictions: topPredictions,
      symptoms: symptoms,
      medicalDisclaimer: medicalDisclaimer,
      userNotes: clearUserNotes ? null : (userNotes ?? this.userNotes),
      createdAt: createdAt,
    );
  }

  @override
  List<Object?> get props => [
        screeningId,
        userId,
        lesionGroupId,
        savedImagePath,
        inferenceTimeMs,
        fusionWeights,
        primaryPrediction,
        topPredictions,
        symptoms,
        medicalDisclaimer,
        userNotes,
        createdAt,
      ];
}

/// Summary of an existing lesion tracking group (`DATABASE.md` section 5).
class LesionGroupSummary extends Equatable {
  const LesionGroupSummary({
    required this.lesionGroupId,
    required this.screeningCount,
    required this.firstScreenedAt,
    required this.lastScreenedAt,
    this.latestBodyLocation,
    this.latestDiseaseName,
  });

  final String lesionGroupId;
  final int screeningCount;
  final String firstScreenedAt;
  final String lastScreenedAt;
  final String? latestBodyLocation;
  final String? latestDiseaseName;

  @override
  List<Object?> get props => [
        lesionGroupId,
        screeningCount,
        firstScreenedAt,
        lastScreenedAt,
        latestBodyLocation,
        latestDiseaseName,
      ];
}
