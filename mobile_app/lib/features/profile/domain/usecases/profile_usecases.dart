import '../../../../core/error/result.dart';
import '../entities/user_profile.dart';
import '../repositories/profile_repository.dart';

class GetProfilesUseCase {
  const GetProfilesUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<List<UserProfile>>> call() => _repository.getProfiles();
}

class CreateProfileUseCase {
  const CreateProfileUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<UserProfile>> call(UserProfile profile) =>
      _repository.createProfile(profile);
}

class UpdateProfileUseCase {
  const UpdateProfileUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<UserProfile>> call(UserProfile profile) =>
      _repository.updateProfile(profile);
}

class DeleteProfileUseCase {
  const DeleteProfileUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<void>> call(int userId) => _repository.deleteProfile(userId);
}

class GetActiveProfileIdUseCase {
  const GetActiveProfileIdUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<int?>> call() => _repository.getActiveProfileId();
}

class SetActiveProfileIdUseCase {
  const SetActiveProfileIdUseCase(this._repository);

  final ProfileRepository _repository;

  Future<Result<void>> call(int userId) => _repository.setActiveProfileId(userId);
}
