import '../../../../core/error/result.dart';
import '../entities/history_entities.dart';
import '../repositories/history_repository.dart';

class GetHistoryListUseCase {
  const GetHistoryListUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<List<HistorySummary>>> call(int userId) =>
      repository.getHistoryList(userId);
}

class GetHistoryLesionGroupsUseCase {
  const GetHistoryLesionGroupsUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<List<HistoryLesionGroup>>> call(int userId) =>
      repository.getLesionGroups(userId);
}

class GetLesionTimelineUseCase {
  const GetLesionTimelineUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<List<HistorySummary>>> call({
    required int userId,
    required String lesionGroupId,
  }) =>
      repository.getLesionTimeline(
        userId: userId,
        lesionGroupId: lesionGroupId,
      );
}

class GetHistoryDetailUseCase {
  const GetHistoryDetailUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<HistoryDetail>> call(int screeningId) =>
      repository.getHistoryDetail(screeningId);
}

class UpdateHistoryNotesUseCase {
  const UpdateHistoryNotesUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<void>> call({
    required int screeningId,
    required String? userNotes,
  }) =>
      repository.updateNotes(screeningId: screeningId, userNotes: userNotes);
}

class DeleteHistoryScreeningUseCase {
  const DeleteHistoryScreeningUseCase(this.repository);

  final HistoryRepository repository;

  Future<Result<void>> call(int screeningId) =>
      repository.deleteScreening(screeningId);
}
