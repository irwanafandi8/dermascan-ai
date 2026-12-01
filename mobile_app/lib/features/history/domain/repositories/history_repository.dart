import '../../../../core/error/result.dart';
import '../entities/history_entities.dart';

abstract class HistoryRepository {
  Future<Result<List<HistorySummary>>> getHistoryList(int userId);

  Future<Result<List<HistoryLesionGroup>>> getLesionGroups(int userId);

  Future<Result<List<HistorySummary>>> getLesionTimeline({
    required int userId,
    required String lesionGroupId,
  });

  Future<Result<HistoryDetail>> getHistoryDetail(int screeningId);

  Future<Result<void>> updateNotes({
    required int screeningId,
    required String? userNotes,
  });

  Future<Result<void>> deleteScreening(int screeningId);
}
