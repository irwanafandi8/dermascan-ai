import '../../../../core/error/failures.dart';
import '../../../../core/error/result.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../../domain/entities/screening_result.dart';
import '../../domain/repositories/screening_repository.dart';
import '../datasources/screening_local_data_source.dart';
import '../datasources/screening_remote_data_source.dart';

class ScreeningRepositoryImpl implements ScreeningRepository {
  const ScreeningRepositoryImpl({
    required this.remoteDataSource,
    required this.localDataSource,
  });

  final ScreeningRemoteDataSource remoteDataSource;
  final ScreeningLocalDataSource localDataSource;

  @override
  Future<Result<ScreeningResult>> analyzeAndSaveScreening({
    required int userId,
    required String imagePath,
    required String lesionGroupId,
    required ClinicalSymptomsInput symptoms,
    String? userNotes,
  }) async {
    try {
      final remoteResponse = await remoteDataSource.analyzeScreening(
        imagePath: imagePath,
        symptoms: symptoms,
      );
      final savedResult = await localDataSource.saveScreening(
        userId: userId,
        sourceImagePath: imagePath,
        lesionGroupId: lesionGroupId,
        symptoms: symptoms,
        response: remoteResponse,
        userNotes: userNotes,
      );
      return Result.success(savedResult);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<List<LesionGroupSummary>>> getLesionGroups(int userId) async {
    try {
      final groups = await localDataSource.getLesionGroups(userId);
      return Result.success(List<LesionGroupSummary>.from(groups));
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<void>> updateScreeningNotes({
    required int screeningId,
    required String? userNotes,
  }) async {
    try {
      await localDataSource.updateNotes(
        screeningId: screeningId,
        userNotes: userNotes,
      );
      return const Result.success(null);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }
}
