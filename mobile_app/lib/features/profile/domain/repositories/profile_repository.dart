import '../../../../core/error/result.dart';
import '../entities/user_profile.dart';

abstract class ProfileRepository {
  Future<Result<List<UserProfile>>> getProfiles();

  Future<Result<UserProfile>> createProfile(UserProfile profile);

  Future<Result<UserProfile>> updateProfile(UserProfile profile);

  Future<Result<void>> deleteProfile(int userId);

  Future<Result<int?>> getActiveProfileId();

  Future<Result<void>> setActiveProfileId(int userId);
}
