import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/result.dart';
import '../../domain/entities/history_entities.dart';
import '../../domain/usecases/history_usecases.dart';
import 'history_state.dart';

/// 100% offline Cubit managing screening history, lesion groups, detail, notes, and delete.
class HistoryCubit extends Cubit<HistoryState> {
  HistoryCubit({
    required this.getHistoryList,
    required this.getLesionGroups,
    required this.getLesionTimeline,
    required this.getHistoryDetail,
    required this.updateHistoryNotes,
    required this.deleteHistoryScreening,
  }) : super(const HistoryInitial());

  final GetHistoryListUseCase getHistoryList;
  final GetHistoryLesionGroupsUseCase getLesionGroups;
  final GetLesionTimelineUseCase getLesionTimeline;
  final GetHistoryDetailUseCase getHistoryDetail;
  final UpdateHistoryNotesUseCase updateHistoryNotes;
  final DeleteHistoryScreeningUseCase deleteHistoryScreening;

  Future<void> loadHistory(int userId) async {
    emit(const HistoryLoading());
    final listRes = await getHistoryList(userId);
    final groupsRes = await getLesionGroups(userId);

    if (listRes.isFailure) {
      emit(HistoryError(listRes.failureOrNull!.message));
      return;
    }
    if (groupsRes.isFailure) {
      emit(HistoryError(groupsRes.failureOrNull!.message));
      return;
    }

    emit(
      HistoryLoaded(
        userId: userId,
        items: listRes.valueOrNull ?? const [],
        lesionGroups: groupsRes.valueOrNull ?? const [],
      ),
    );
  }

  Future<Result<HistoryDetail>> loadDetail(int screeningId) {
    return getHistoryDetail(screeningId);
  }

  Future<Result<List<HistorySummary>>> loadTimeline({
    required int userId,
    required String lesionGroupId,
  }) {
    return getLesionTimeline(userId: userId, lesionGroupId: lesionGroupId);
  }

  Future<bool> updateNotes({
    required int screeningId,
    required String? userNotes,
  }) async {
    final normalized = (userNotes == null || userNotes.trim().isEmpty)
        ? null
        : userNotes.trim();
    final res = await updateHistoryNotes(
      screeningId: screeningId,
      userNotes: normalized,
    );
    return res.isSuccess;
  }

  Future<bool> deleteScreening({
    required int userId,
    required int screeningId,
  }) async {
    final res = await deleteHistoryScreening(screeningId);
    return res.fold<Future<bool>>(
      (failure) async {
        emit(HistoryError(failure.message));
        return false;
      },
      (_) async {
        await loadHistory(userId);
        return true;
      },
    );
  }
}
