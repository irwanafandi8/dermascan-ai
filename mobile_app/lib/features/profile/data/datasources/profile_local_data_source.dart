import 'dart:io';

import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:sqflite/sqflite.dart';

import '../../../../core/constants/db_constants.dart';
import '../../../../core/database/app_database.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/storage/local_image_storage.dart';
import '../models/user_profile_model.dart';

abstract class ProfileLocalDataSource {
  Future<List<UserProfileModel>> getProfiles();
  Future<UserProfileModel> createProfile(UserProfileModel model);
  Future<UserProfileModel> updateProfile(UserProfileModel model);
  Future<void> deleteProfile(int userId);
  Future<int?> getActiveProfileId();
  Future<void> setActiveProfileId(int userId);
}

class ProfileLocalDataSourceImpl implements ProfileLocalDataSource {
  ProfileLocalDataSourceImpl({
    required this.appDatabase,
    required this.imageStorage,
    Future<Directory> Function()? prefsDirProvider,
  }) : _prefsDirProvider = prefsDirProvider ?? getApplicationDocumentsDirectory;

  final AppDatabase appDatabase;
  final LocalImageStorage imageStorage;
  final Future<Directory> Function() _prefsDirProvider;

  static const String _activeProfileFileName = 'active_profile_id.txt';

  Future<File> _activeProfileFile() async {
    final dir = await _prefsDirProvider();
    return File(p.join(dir.path, _activeProfileFileName));
  }

  @override
  Future<List<UserProfileModel>> getProfiles() async {
    try {
      final db = await appDatabase.database;
      final rows = await db.query(
        DbTables.users,
        orderBy: '${UsersColumns.userId} ASC',
      );
      return rows.map(UserProfileModel.fromMap).toList();
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memuat daftar profil: $e');
    }
  }

  @override
  Future<UserProfileModel> createProfile(UserProfileModel model) async {
    try {
      final db = await appDatabase.database;
      final id = await db.insert(
        DbTables.users,
        model.toInsertMap(),
        conflictAlgorithm: ConflictAlgorithm.abort,
      );
      final rows = await db.query(
        DbTables.users,
        where: '${UsersColumns.userId} = ?',
        whereArgs: [id],
      );
      if (rows.isEmpty) {
        throw const CacheException('Profil gagal dibaca setelah disimpan.');
      }
      return UserProfileModel.fromMap(rows.first);
    } on DatabaseException catch (e) {
      throw CacheException('Gagal membuat profil: $e');
    }
  }

  @override
  Future<UserProfileModel> updateProfile(UserProfileModel model) async {
    final id = model.userId;
    if (id == null) {
      throw const CacheException('user_id wajib diisi untuk memperbarui profil.');
    }
    try {
      final db = await appDatabase.database;
      final count = await db.update(
        DbTables.users,
        model.toUpdateMap(),
        where: '${UsersColumns.userId} = ?',
        whereArgs: [id],
      );
      if (count == 0) {
        throw CacheException('Profil dengan ID $id tidak ditemukan.');
      }
      final rows = await db.query(
        DbTables.users,
        where: '${UsersColumns.userId} = ?',
        whereArgs: [id],
      );
      return UserProfileModel.fromMap(rows.first);
    } on DatabaseException catch (e) {
      throw CacheException('Gagal memperbarui profil: $e');
    }
  }

  @override
  Future<void> deleteProfile(int userId) async {
    try {
      final db = await appDatabase.database;
      // DATABASE.md section 6.4: collect image_path before cascade delete, then remove files.
      final screeningRows = await db.query(
        DbTables.screenings,
        columns: [ScreeningsColumns.imagePath],
        where: '${ScreeningsColumns.userId} = ?',
        whereArgs: [userId],
      );
      final imagePaths = screeningRows
          .map((r) => r[ScreeningsColumns.imagePath] as String?)
          .whereType<String>()
          .toList();

      await db.delete(
        DbTables.users,
        where: '${UsersColumns.userId} = ?',
        whereArgs: [userId],
      );

      await imageStorage.deleteAll(imagePaths);

      final activeId = await getActiveProfileId();
      if (activeId == userId) {
        final file = await _activeProfileFile();
        if (await file.exists()) {
          await file.delete();
        }
      }
    } on DatabaseException catch (e) {
      throw CacheException('Gagal menghapus profil: $e');
    }
  }

  @override
  Future<int?> getActiveProfileId() async {
    try {
      final file = await _activeProfileFile();
      if (!await file.exists()) return null;
      final raw = (await file.readAsString()).trim();
      return int.tryParse(raw);
    } on FileSystemException {
      return null;
    }
  }

  @override
  Future<void> setActiveProfileId(int userId) async {
    try {
      final file = await _activeProfileFile();
      await file.parent.create(recursive: true);
      await file.writeAsString(userId.toString());
    } on FileSystemException catch (e) {
      throw CacheException('Gagal menyimpan profil aktif: ${e.message}');
    }
  }
}
