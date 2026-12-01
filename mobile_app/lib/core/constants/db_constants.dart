/// SQLite table and column names (DATABASE.md section 3). Scores are stored as percent 0-100.
class DbConstants {
  const DbConstants._();

  static const String fileName = 'dermascan.db';
  static const int version = 1;
  static const String imageDirName = 'screening_images';
}

class DbTables {
  const DbTables._();

  static const String users = 'users';
  static const String diseases = 'diseases';
  static const String screenings = 'screenings';
  static const String clinicalSymptoms = 'clinical_symptoms';
  static const String screeningPredictions = 'screening_predictions';

  static const List<String> all = [
    users,
    diseases,
    screenings,
    clinicalSymptoms,
    screeningPredictions,
  ];
}

class UsersColumns {
  const UsersColumns._();

  static const String userId = 'user_id';
  static const String fullName = 'full_name';
  static const String gender = 'gender';
  static const String birthDate = 'birth_date';
  static const String createdAt = 'created_at';
  static const String updatedAt = 'updated_at';
}

class DiseasesColumns {
  const DiseasesColumns._();

  static const String diseaseId = 'disease_id';
  static const String diseaseCode = 'disease_code';
  static const String diseaseName = 'disease_name';
  static const String severityLevel = 'severity_level';
  static const String description = 'description';
  static const String initialRecommendation = 'initial_recommendation';
  static const String medicalDisclaimer = 'medical_disclaimer';
}

class ScreeningsColumns {
  const ScreeningsColumns._();

  static const String screeningId = 'screening_id';
  static const String userId = 'user_id';
  static const String primaryDiseaseId = 'primary_disease_id';
  static const String lesionGroupId = 'lesion_group_id';
  static const String imagePath = 'image_path';
  static const String cnnConfidence = 'cnn_confidence';
  static const String lgbmConfidence = 'lgbm_confidence';
  static const String finalConfidence = 'final_confidence';
  static const String userNotes = 'user_notes';
  static const String createdAt = 'created_at';
}

class ClinicalSymptomsColumns {
  const ClinicalSymptomsColumns._();

  static const String symptomId = 'symptom_id';
  static const String screeningId = 'screening_id';
  static const String ageAtScreening = 'age_at_screening';
  static const String gender = 'gender';
  static const String bodyLocation = 'body_location';
  static const String isItching = 'is_itching';
  static const String isPainful = 'is_painful';
  static const String isGrowing = 'is_growing';
  static const String isBleeding = 'is_bleeding';
  static const String isChanged = 'is_changed';
  static const String isElevated = 'is_elevated';
  static const String durationDays = 'duration_days';
}

class ScreeningPredictionsColumns {
  const ScreeningPredictionsColumns._();

  static const String predictionId = 'prediction_id';
  static const String screeningId = 'screening_id';
  static const String diseaseId = 'disease_id';
  static const String cnnProb = 'cnn_prob';
  static const String lgbmProb = 'lgbm_prob';
  static const String fusionProb = 'fusion_prob';
  static const String rankOrder = 'rank_order';
}
