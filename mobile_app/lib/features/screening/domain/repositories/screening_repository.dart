import '../../../../core/error/result.dart';
import '../entities/clinical_symptoms_input.dart';
import '../entities/screening_result.dart';

abstract class ScreeningRepository {
  Future<Result<ScreeningResult>> analyzeAndSaveScreening({
    required int userId,
    required String imagePath,
    required String lesionGroupId,
    required ClinicalSymptomsInput symptoms,
    String? userNotes,
  });

  Future<Result<List<LesionGroupSummary>>> getLesionGroups(int userId);

  Future<Result<void>> updateScreeningNotes({
    required int screeningId,
    required String? userNotes,
  });
}
