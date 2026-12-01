import 'package:equatable/equatable.dart';

import '../../../../core/error/failures.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../../domain/entities/screening_result.dart';

sealed class ScreeningState extends Equatable {
  const ScreeningState(this.draft);

  final ScreeningDraft draft;

  @override
  List<Object?> get props => [draft];
}

class ScreeningDraftState extends ScreeningState {
  const ScreeningDraftState(super.draft);
}

class ScreeningLoadingState extends ScreeningState {
  const ScreeningLoadingState(super.draft);
}

class ScreeningSuccessState extends ScreeningState {
  const ScreeningSuccessState({
    required this.result,
    required ScreeningDraft draft,
  }) : super(draft);

  final ScreeningResult result;

  @override
  List<Object?> get props => [result, draft];
}

/// Preserves the exact [draft] (photo, lesionGroupId, all symptoms) so
/// [RetryScreeningEvent] can re-submit immediately without re-filling (FR-07).
class ScreeningFailureState extends ScreeningState {
  const ScreeningFailureState({
    required ScreeningDraft draft,
    required this.failure,
  }) : super(draft);

  final Failure failure;

  @override
  List<Object?> get props => [draft, failure];
}
