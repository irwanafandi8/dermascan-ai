import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:uuid/uuid.dart';

import '../../../../core/error/failures.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../../domain/usecases/screening_usecases.dart';
import 'screening_event.dart';
import 'screening_state.dart';

class ScreeningBloc extends Bloc<ScreeningEvent, ScreeningState> {
  ScreeningBloc({
    required this.analyzeAndSaveScreening,
    required this.updateScreeningNotes,
    String Function()? uuidGenerator,
  })  : _generateUuid = uuidGenerator ?? const Uuid().v4,
        super(const ScreeningDraftState(ScreeningDraft())) {
    on<ImageSelectedEvent>(_onImageSelected);
    on<LesionGroupSelectedEvent>(_onLesionGroupSelected);
    on<SymptomUpdatedEvent>(_onSymptomUpdated);
    on<SubmitScreeningEvent>(_onSubmitScreening);
    on<RetryScreeningEvent>(_onRetryScreening);
    on<ResetScreeningEvent>(_onResetScreening);
    on<ScreeningResultNotesUpdatedEvent>(_onResultNotesUpdated);
  }

  final AnalyzeAndSaveScreeningUseCase analyzeAndSaveScreening;
  final UpdateScreeningNotesUseCase updateScreeningNotes;
  final String Function() _generateUuid;

  void _onImageSelected(
    ImageSelectedEvent event,
    Emitter<ScreeningState> emit,
  ) {
    final nextDraft = state.draft.copyWith(imagePath: event.imagePath);
    emit(ScreeningDraftState(nextDraft));
  }

  void _onLesionGroupSelected(
    LesionGroupSelectedEvent event,
    Emitter<ScreeningState> emit,
  ) {
    final nextDraft = state.draft.copyWith(
      isFollowUpMode: event.isFollowUpMode,
      lesionGroupId: event.lesionGroupId,
      clearLesionGroupId: event.lesionGroupId == null,
    );
    emit(ScreeningDraftState(nextDraft));
  }

  void _onSymptomUpdated(
    SymptomUpdatedEvent event,
    Emitter<ScreeningState> emit,
  ) {
    var updatedSymptoms = Map<String, bool?>.from(state.draft.symptoms);
    if (event.symptomKey != null && SymptomKeys.all.contains(event.symptomKey)) {
      updatedSymptoms[event.symptomKey!] = event.symptomValue;
    }

    final nextDraft = state.draft.copyWith(
      userId: event.userId,
      age: event.age,
      gender: event.gender,
      bodyLocation: event.bodyLocation,
      symptoms: Map<String, bool?>.unmodifiable(updatedSymptoms),
      durationDays: event.durationDays,
      clearDurationDays: event.clearDurationDays,
      userNotes: event.userNotes,
      clearUserNotes: event.clearUserNotes,
    );
    emit(ScreeningDraftState(nextDraft));
  }

  Future<void> _onSubmitScreening(
    SubmitScreeningEvent event,
    Emitter<ScreeningState> emit,
  ) async {
    if (state is ScreeningLoadingState) return;

    var candidate = state.draft.copyWith(
      userId: event.userId,
      age: event.age,
      gender: event.gender,
    );

    // DESIGN.md section 6: every screening always gets a lesion_group_id.
    if (!candidate.isFollowUpMode &&
        (candidate.lesionGroupId == null || candidate.lesionGroupId!.trim().isEmpty)) {
      candidate = candidate.copyWith(lesionGroupId: _generateUuid());
    }

    await _executeSubmission(candidate, emit);
  }

  Future<void> _onRetryScreening(
    RetryScreeningEvent event,
    Emitter<ScreeningState> emit,
  ) async {
    if (state is ScreeningLoadingState) return;
    await _executeSubmission(state.draft, emit);
  }

  Future<void> _executeSubmission(
    ScreeningDraft draft,
    Emitter<ScreeningState> emit,
  ) async {
    final validationErr = draft.validationError;
    if (validationErr != null) {
      emit(
        ScreeningFailureState(
          draft: draft,
          failure: ValidationFailure(validationErr),
        ),
      );
      return;
    }

    final ensuredGroupId = (draft.lesionGroupId != null && draft.lesionGroupId!.trim().isNotEmpty)
        ? draft.lesionGroupId!
        : _generateUuid();
    final readyDraft = draft.copyWith(lesionGroupId: ensuredGroupId);

    emit(ScreeningLoadingState(readyDraft));

    final result = await analyzeAndSaveScreening(
      AnalyzeAndSaveParams(
        userId: readyDraft.userId!,
        imagePath: readyDraft.imagePath!,
        lesionGroupId: ensuredGroupId,
        symptoms: readyDraft.toSymptomsInput(),
        userNotes: readyDraft.userNotes,
      ),
    );

    result.fold(
      (failure) => emit(ScreeningFailureState(draft: readyDraft, failure: failure)),
      (saved) => emit(ScreeningSuccessState(result: saved, draft: readyDraft)),
    );
  }

  void _onResetScreening(
    ResetScreeningEvent event,
    Emitter<ScreeningState> emit,
  ) {
    emit(
      ScreeningDraftState(
        ScreeningDraft(
          userId: event.userId,
          age: event.age,
          gender: event.gender,
        ),
      ),
    );
  }

  Future<void> _onResultNotesUpdated(
    ScreeningResultNotesUpdatedEvent event,
    Emitter<ScreeningState> emit,
  ) async {
    final current = state;
    if (current is! ScreeningSuccessState) return;

    final normalized = (event.userNotes == null || event.userNotes!.trim().isEmpty)
        ? null
        : event.userNotes!.trim();
    final res = await updateScreeningNotes(
      screeningId: current.result.screeningId,
      userNotes: normalized,
    );
    res.fold(
      (_) {},
      (_) => emit(
        ScreeningSuccessState(
          result: current.result.copyWith(
            userNotes: normalized,
            clearUserNotes: normalized == null,
          ),
          draft: current.draft.copyWith(
            userNotes: normalized,
            clearUserNotes: normalized == null,
          ),
        ),
      ),
    );
  }
}
