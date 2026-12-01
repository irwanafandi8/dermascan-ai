import '../../../../core/constants/db_constants.dart';
import '../../domain/entities/user_profile.dart';

class UserProfileModel extends UserProfile {
  const UserProfileModel({
    super.userId,
    required super.fullName,
    required super.gender,
    required super.birthDate,
    super.createdAt,
    super.updatedAt,
  });

  factory UserProfileModel.fromEntity(UserProfile entity) {
    return UserProfileModel(
      userId: entity.userId,
      fullName: entity.fullName,
      gender: entity.gender,
      birthDate: entity.birthDate,
      createdAt: entity.createdAt,
      updatedAt: entity.updatedAt,
    );
  }

  factory UserProfileModel.fromMap(Map<String, Object?> map) {
    final birthRaw = map[UsersColumns.birthDate] as String;
    final createdRaw = map[UsersColumns.createdAt] as String?;
    final updatedRaw = map[UsersColumns.updatedAt] as String?;

    return UserProfileModel(
      userId: map[UsersColumns.userId] as int?,
      fullName: map[UsersColumns.fullName] as String,
      gender: map[UsersColumns.gender] as String,
      birthDate: DateTime.parse(birthRaw),
      createdAt: createdRaw != null ? DateTime.tryParse(createdRaw) : null,
      updatedAt: updatedRaw != null ? DateTime.tryParse(updatedRaw) : null,
    );
  }

  Map<String, Object?> toInsertMap() {
    return {
      UsersColumns.fullName: fullName.trim(),
      UsersColumns.gender: gender,
      UsersColumns.birthDate: birthDateIso,
    };
  }

  Map<String, Object?> toUpdateMap() {
    return {
      UsersColumns.fullName: fullName.trim(),
      UsersColumns.gender: gender,
      UsersColumns.birthDate: birthDateIso,
      UsersColumns.updatedAt: DateTime.now().toIso8601String(),
    };
  }
}
