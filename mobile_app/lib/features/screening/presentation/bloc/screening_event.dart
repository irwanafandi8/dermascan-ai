import 'package:equatable/equatable.dart';

sealed class ScreeningEvent extends Equatable {
  const ScreeningEvent();

  @override
  List<Object?> get props => [];
}

class ImageSelectedEvent extends ScreeningEvent {
  const ImageSelectedEvent(this.imagePath);

  final String imagePath;

  @override
  List<Object?> get props => [imagePath];
}

class LesionGroupSelectedEvent extends ScreeningEvent {
  const LesionGroupSelectedEvent({
    this.lesionGroupId,
    this.isFollowUpMode = false,
  });

  final String? lesionGroupId;
  final bool isFollowUpMode;

  @override
  List<Object?> get props => [lesionGroupId, isFollowUpMode];
}

class SymptomUpdatedEvent extends ScreeningEvent {
  const SymptomUpdatedEvent({
    this.userId,
    this.age,
    this.gender,
    this.bodyLocation,
    this.symptomKey,
    this.symptomValue,
    this.durationDays,
    this.clearDurationDays = false,
    this.userNotes,
    this.clearUserNotes = false,
  });

  final int? userId;
  final int? age;
  final String? gender;
  final String? bodyLocation;
  final String? symptomKey;
  final bool? symptomValue;
  final int? durationDays;
  final bool clearDurationDays;
  final String? userNotes;
  final bool clearUserNotes;

  @override
  List<Object?> get props => [
        userId,
        age,
        gender,
        bodyLocation,
        symptomKey,
        symptomValue,
        durationDays,
        clearDurationDays,
        userNotes,
        clearUserNotes,
      ];
}

class SubmitScreeningEvent extends ScreeningEvent {
  const SubmitScreeningEvent({
    this.userId,
    this.age,
    this.gender,
  });

  final int? userId;
  final int? age;
  final String? gender;

  @override
  List<Object?> get props => [userId, age, gender];
}

class RetryScreeningEvent extends ScreeningEvent {
  const RetryScreeningEvent();
}

class ResetScreeningEvent extends ScreeningEvent {
  const ResetScreeningEvent({
    this.userId,
    this.age,
    this.gender,
  });

  final int? userId;
  final int? age;
  final String? gender;

  @override
  List<Object?> get props => [userId, age, gender];
}

class ScreeningResultNotesUpdatedEvent extends ScreeningEvent {
  const ScreeningResultNotesUpdatedEvent(this.userNotes);

  final String? userNotes;

  @override
  List<Object?> get props => [userNotes];
}
