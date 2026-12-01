import 'package:equatable/equatable.dart';

/// User profile entity stored locally in SQLite (`users` table).
class UserProfile extends Equatable {
  const UserProfile({
    this.userId,
    required this.fullName,
    required this.gender,
    required this.birthDate,
    this.createdAt,
    this.updatedAt,
  });

  final int? userId;
  final String fullName;

  /// Canonical API/DB gender code: `'L'` (Laki-laki) or `'P'` (Perempuan).
  final String gender;

  /// Date of birth (stored as `YYYY-MM-DD` in SQLite).
  final DateTime birthDate;
  final DateTime? createdAt;
  final DateTime? updatedAt;

  /// Computes exact completed years of age at [referenceDate] (defaults to today).
  int ageAt([DateTime? referenceDate]) {
    final now = referenceDate ?? DateTime.now();
    var age = now.year - birthDate.year;
    final hasHadBirthday =
        now.month > birthDate.month ||
        (now.month == birthDate.month && now.day >= birthDate.day);
    if (!hasHadBirthday) {
      age--;
    }
    return age < 0 ? 0 : age;
  }

  /// Convenience getter for current age.
  int get age => ageAt();

  /// Formatted `YYYY-MM-DD` string for SQLite storage.
  String get birthDateIso {
    final y = birthDate.year.toString().padLeft(4, '0');
    final m = birthDate.month.toString().padLeft(2, '0');
    final d = birthDate.day.toString().padLeft(2, '0');
    return '$y-$m-$d';
  }

  UserProfile copyWith({
    int? userId,
    String? fullName,
    String? gender,
    DateTime? birthDate,
    DateTime? createdAt,
    DateTime? updatedAt,
  }) {
    return UserProfile(
      userId: userId ?? this.userId,
      fullName: fullName ?? this.fullName,
      gender: gender ?? this.gender,
      birthDate: birthDate ?? this.birthDate,
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
    );
  }

  @override
  List<Object?> get props => [
        userId,
        fullName,
        gender,
        birthDate,
        createdAt,
        updatedAt,
      ];
}
