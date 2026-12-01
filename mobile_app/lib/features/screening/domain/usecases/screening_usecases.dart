import '../../../../core/error/result.dart';
import '../entities/clinical_symptoms_input.dart';
import '../entities/screening_result.dart';
import '../repositories/screening_repository.dart';

class AnalyzeAndSaveParams {
  const AnalyzeAndSaveParams({
    required this.userId,
    required this.imagePath,
    required this.lesionGroupId,
    required this.symptoms,
    this.userNotes,
  });

  final int userId;
  final String imagePath;
  final String lesionGroupId;
  final ClinicalSymptomsInput symptoms;
  final String? userNotes;
}

class AnalyzeAndSaveScreeningUseCase {
  const AnalyzeAndSaveScreeningUseCase(this.repository);

  final ScreeningRepository repository;

  Future<Result<ScreeningResult>> call(AnalyzeAndSaveParams params) {
    return repository.analyzeAndSaveScreening(
      userId: params.userId,
      imagePath: params.imagePath,
      lesionGroupId: params.lesionGroupId,
      symptoms: params.symptoms,
      userNotes: params.userNotes,
    );
  }
}

class GetLesionGroupsUseCase {
  const GetLesionGroupsUseCase(this.repository);

  final ScreeningRepository repository;

  Future<Result<List<LesionGroupSummary>>> call(int userId) {
    return repository.getLesionGroups(userId);
  }
}

class UpdateScreeningNotesUseCase {
  const UpdateScreeningNotesUseCase(this.repository);

  final ScreeningRepository repository;

  Future<Result<void>> call({required int screeningId, required String? userNotes}) {
    return repository.updateScreeningNotes(
      screeningId: screeningId,
      userNotes: userNotes,
    );
  }
}
