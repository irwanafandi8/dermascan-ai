import '../../../../core/error/failures.dart';
import '../../../../core/error/result.dart';
import '../../domain/entities/history_entities.dart';
import '../../domain/repositories/history_repository.dart';
import '../datasources/history_local_data_source.dart';

class HistoryRepositoryImpl implements HistoryRepository {
  const HistoryRepositoryImpl(this.localDataSource);

  final HistoryLocalDataSource localDataSource;

  @override
  Future<Result<List<HistorySummary>>> getHistoryList(int userId) async {
    try {
      final rows = await localDataSource.getHistoryList(userId);
      return Result.success(List<HistorySummary>.from(rows));
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<List<HistoryLesionGroup>>> getLesionGroups(int userId) async {
    try {
      final rows = await localDataSource.getLesionGroups(userId);
      return Result.success(List<HistoryLesionGroup>.from(rows));
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<List<HistorySummary>>> getLesionTimeline({
    required int userId,
    required String lesionGroupId,
  }) async {
    try {
      final rows = await localDataSource.getLesionTimeline(
        userId: userId,
        lesionGroupId: lesionGroupId,
      );
      return Result.success(List<HistorySummary>.from(rows));
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<HistoryDetail>> getHistoryDetail(int screeningId) async {
    try {
      final detail = await localDataSource.getHistoryDetail(screeningId);
      return Result.success(detail);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<void>> updateNotes({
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

  @override
  Future<Result<void>> deleteScreening(int screeningId) async {
    try {
      await localDataSource.deleteScreening(screeningId);
      return const Result.success(null);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }
}
