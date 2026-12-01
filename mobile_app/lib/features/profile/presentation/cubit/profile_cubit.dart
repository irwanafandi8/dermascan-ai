import 'package:flutter_bloc/flutter_bloc.dart';

import '../../domain/entities/user_profile.dart';
import '../../domain/usecases/profile_usecases.dart';
import 'profile_state.dart';

class ProfileCubit extends Cubit<ProfileState> {
  ProfileCubit({
    required this.getProfiles,
    required this.createProfile,
    required this.updateProfile,
    required this.deleteProfile,
    required this.getActiveProfileId,
    required this.setActiveProfileId,
  }) : super(const ProfileInitial());

  final GetProfilesUseCase getProfiles;
  final CreateProfileUseCase createProfile;
  final UpdateProfileUseCase updateProfile;
  final DeleteProfileUseCase deleteProfile;
  final GetActiveProfileIdUseCase getActiveProfileId;
  final SetActiveProfileIdUseCase setActiveProfileId;

  Future<void> loadProfiles({int? preferredActiveId}) async {
    emit(const ProfileLoading());
    final listResult = await getProfiles();
    await listResult.fold<Future<void>>(
      (failure) async => emit(ProfileError(failure.message)),
      (profiles) async {
        if (profiles.isEmpty) {
          emit(const ProfileEmpty());
          return;
        }
        int? targetId = preferredActiveId;
        if (targetId == null) {
          final activeRes = await getActiveProfileId();
          targetId = activeRes.valueOrNull;
        }
        final active = profiles.firstWhere(
          (p) => p.userId == targetId,
          orElse: () => profiles.first,
        );
        if (active.userId != null && active.userId != targetId) {
          await setActiveProfileId(active.userId!);
        }
        emit(ProfileLoaded(profiles: profiles, activeProfile: active));
      },
    );
  }

  Future<bool> createUserProfile({
    required String fullName,
    required String gender,
    required DateTime birthDate,
    bool activate = true,
  }) async {
    final trimmed = fullName.trim();
    if (trimmed.isEmpty) {
      emit(const ProfileError('Nama lengkap wajib diisi.'));
      return false;
    }

    final result = await createProfile(
      UserProfile(fullName: trimmed, gender: gender, birthDate: birthDate),
    );
    return result.fold<Future<bool>>(
      (failure) async {
        emit(ProfileError(failure.message));
        return false;
      },
      (created) async {
        if (activate && created.userId != null) {
          await setActiveProfileId(created.userId!);
        }
        await loadProfiles(preferredActiveId: activate ? created.userId : null);
        return true;
      },
    );
  }

  Future<bool> updateUserProfile(UserProfile profile) async {
    final trimmed = profile.fullName.trim();
    if (trimmed.isEmpty) {
      emit(const ProfileError('Nama lengkap wajib diisi.'));
      return false;
    }

    final result = await updateProfile(profile.copyWith(fullName: trimmed));
    return result.fold<Future<bool>>(
      (failure) async {
        emit(ProfileError(failure.message));
        return false;
      },
      (updated) async {
        final currentActiveId = state is ProfileLoaded
            ? (state as ProfileLoaded).activeProfile.userId
            : updated.userId;
        await loadProfiles(preferredActiveId: currentActiveId);
        return true;
      },
    );
  }

  Future<bool> deleteUserProfile(int userId) async {
    final result = await deleteProfile(userId);
    return result.fold<Future<bool>>(
      (failure) async {
        emit(ProfileError(failure.message));
        return false;
      },
      (_) async {
        await loadProfiles();
        return true;
      },
    );
  }

  Future<void> switchProfile(int userId) async {
    final current = state;
    if (current is! ProfileLoaded) {
      await loadProfiles(preferredActiveId: userId);
      return;
    }
    final match = current.profiles.where((p) => p.userId == userId).toList();
    if (match.isEmpty) return;

    await setActiveProfileId(userId);
    emit(ProfileLoaded(profiles: current.profiles, activeProfile: match.first));
  }
}
