import 'package:equatable/equatable.dart';

import '../../domain/entities/user_profile.dart';

sealed class ProfileState extends Equatable {
  const ProfileState();

  @override
  List<Object?> get props => [];
}

class ProfileInitial extends ProfileState {
  const ProfileInitial();
}

class ProfileLoading extends ProfileState {
  const ProfileLoading();
}

class ProfileEmpty extends ProfileState {
  const ProfileEmpty();
}

class ProfileLoaded extends ProfileState {
  const ProfileLoaded({
    required this.profiles,
    required this.activeProfile,
  });

  final List<UserProfile> profiles;
  final UserProfile activeProfile;

  @override
  List<Object?> get props => [profiles, activeProfile];
}

class ProfileError extends ProfileState {
  const ProfileError(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
