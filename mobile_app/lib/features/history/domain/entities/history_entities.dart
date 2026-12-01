import 'package:equatable/equatable.dart';

import '../../../screening/domain/entities/clinical_symptoms_input.dart';
import '../../../screening/domain/entities/screening_result.dart';

/// Compact history item returned by `screenings JOIN diseases` (DATABASE.md section 5).
class HistorySummary extends Equatable {
  const HistorySummary({
    required this.screeningId,
    required this.userId,
    this.lesionGroupId,
    required this.imagePath,
    required this.finalConfidence,
    required this.createdAt,
    required this.diseaseCode,
    required this.diseaseName,
    required this.severityLevel,
  });

  final int screeningId;
  final int userId;
  final String? lesionGroupId;
  final String imagePath;
  final double finalConfidence;
  final DateTime createdAt;
  final String diseaseCode;
  final String diseaseName;
  final String severityLevel;

  @override
  List<Object?> get props => [
        screeningId,
        userId,
        lesionGroupId,
        imagePath,
        finalConfidence,
        createdAt,
        diseaseCode,
        diseaseName,
        severityLevel,
      ];
}

/// Grouped lesion summary for the "Kelompok Lesi" tab.
class HistoryLesionGroup extends Equatable {
  const HistoryLesionGroup({
    required this.lesionGroupId,
    required this.screeningCount,
    required this.firstAt,
    required this.lastAt,
    this.latestImagePath,
    this.latestDiseaseCode,
    this.latestDiseaseName,
    this.latestSeverityLevel,
    this.latestBodyLocation,
  });

  final String lesionGroupId;
  final int screeningCount;
  final DateTime firstAt;
  final DateTime lastAt;
  final String? latestImagePath;
  final String? latestDiseaseCode;
  final String? latestDiseaseName;
  final String? latestSeverityLevel;
  final String? latestBodyLocation;

  @override
  List<Object?> get props => [
        lesionGroupId,
        screeningCount,
        firstAt,
        lastAt,
        latestImagePath,
        latestDiseaseCode,
        latestDiseaseName,
        latestSeverityLevel,
        latestBodyLocation,
      ];
}

/// Full offline screening detail including symptoms, Top-3 predictions, and disclaimer.
class HistoryDetail extends Equatable {
  const HistoryDetail({
    required this.screeningId,
    required this.userId,
    this.lesionGroupId,
    required this.imagePath,
    required this.cnnConfidence,
    required this.lgbmConfidence,
    required this.finalConfidence,
    this.userNotes,
    required this.createdAt,
    required this.diseaseCode,
    required this.diseaseName,
    required this.severityLevel,
    required this.description,
    required this.initialRecommendation,
    required this.medicalDisclaimer,
    required this.symptoms,
    required this.topPredictions,
  });

  final int screeningId;
  final int userId;
  final String? lesionGroupId;
  final String imagePath;
  final double cnnConfidence;
  final double lgbmConfidence;
  final double finalConfidence;
  final String? userNotes;
  final DateTime createdAt;
  final String diseaseCode;
  final String diseaseName;
  final String severityLevel;
  final String description;
  final String initialRecommendation;
  final String medicalDisclaimer;
  final ClinicalSymptomsInput symptoms;
  final List<TopPrediction> topPredictions;

  HistoryDetail copyWith({String? userNotes, bool clearUserNotes = false}) {
    return HistoryDetail(
      screeningId: screeningId,
      userId: userId,
      lesionGroupId: lesionGroupId,
      imagePath: imagePath,
      cnnConfidence: cnnConfidence,
      lgbmConfidence: lgbmConfidence,
      finalConfidence: finalConfidence,
      userNotes: clearUserNotes ? null : (userNotes ?? this.userNotes),
      createdAt: createdAt,
      diseaseCode: diseaseCode,
      diseaseName: diseaseName,
      severityLevel: severityLevel,
      description: description,
      initialRecommendation: initialRecommendation,
      medicalDisclaimer: medicalDisclaimer,
      symptoms: symptoms,
      topPredictions: topPredictions,
    );
  }

  @override
  List<Object?> get props => [
        screeningId,
        userId,
        lesionGroupId,
        imagePath,
        cnnConfidence,
        lgbmConfidence,
        finalConfidence,
        userNotes,
        createdAt,
        diseaseCode,
        diseaseName,
        severityLevel,
        description,
        initialRecommendation,
        medicalDisclaimer,
        symptoms,
        topPredictions,
      ];
}
