import '../../../../core/error/failures.dart';
import '../../../../core/error/result.dart';
import '../../domain/entities/user_profile.dart';
import '../../domain/repositories/profile_repository.dart';
import '../datasources/profile_local_data_source.dart';
import '../models/user_profile_model.dart';

class ProfileRepositoryImpl implements ProfileRepository {
  const ProfileRepositoryImpl(this._localDataSource);

  final ProfileLocalDataSource _localDataSource;

  @override
  Future<Result<List<UserProfile>>> getProfiles() async {
    try {
      final profiles = await _localDataSource.getProfiles();
      return Result.success(List<UserProfile>.from(profiles));
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<UserProfile>> createProfile(UserProfile profile) async {
    try {
      final created = await _localDataSource.createProfile(
        UserProfileModel.fromEntity(profile),
      );
      return Result.success(created);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<UserProfile>> updateProfile(UserProfile profile) async {
    try {
      final updated = await _localDataSource.updateProfile(
        UserProfileModel.fromEntity(profile),
      );
      return Result.success(updated);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<void>> deleteProfile(int userId) async {
    try {
      await _localDataSource.deleteProfile(userId);
      return const Result.success(null);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<int?>> getActiveProfileId() async {
    try {
      final id = await _localDataSource.getActiveProfileId();
      return Result.success(id);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }

  @override
  Future<Result<void>> setActiveProfileId(int userId) async {
    try {
      await _localDataSource.setActiveProfileId(userId);
      return const Result.success(null);
    } catch (e) {
      return Result.failure(failureFromException(e));
    }
  }
}
