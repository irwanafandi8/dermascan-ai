import 'package:equatable/equatable.dart';

import '../../domain/entities/history_entities.dart';

sealed class HistoryState extends Equatable {
  const HistoryState();

  @override
  List<Object?> get props => [];
}

class HistoryInitial extends HistoryState {
  const HistoryInitial();
}

class HistoryLoading extends HistoryState {
  const HistoryLoading();
}

class HistoryLoaded extends HistoryState {
  const HistoryLoaded({
    required this.userId,
    required this.items,
    required this.lesionGroups,
  });

  final int userId;
  final List<HistorySummary> items;
  final List<HistoryLesionGroup> lesionGroups;

  @override
  List<Object?> get props => [userId, items, lesionGroups];
}

class HistoryError extends HistoryState {
  const HistoryError(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
