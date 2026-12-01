import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get_it/get_it.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/storage/local_image_storage.dart';
import 'package:mobile_app/features/profile/data/datasources/profile_local_data_source.dart';
import 'package:mobile_app/features/profile/data/models/user_profile_model.dart';
import 'package:mobile_app/features/profile/domain/entities/user_profile.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_cubit.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_state.dart';
import 'package:mobile_app/injection_container.dart';
import 'package:sqflite/sqflite.dart';

import '../../helpers/test_database.dart';

void main() {
  setUpAll(initSqfliteFfi);

  group('F-10 UserProfile age calculation', () {
    test('calculates exact age before and on/after birthday', () {
      final profile = UserProfile(
        fullName: 'Siti Aminah',
        gender: 'P',
        birthDate: DateTime(1996, 8, 15),
      );
      expect(profile.ageAt(DateTime(2026, 8, 14)), 29);
      expect(profile.ageAt(DateTime(2026, 8, 15)), 30);
      expect(profile.ageAt(DateTime(2026, 12, 1)), 30);
    });
  });

  group('F-10 ProfileLocalDataSource persistence & cascade delete', () {
    late Directory tmpDir;
    late String dbPath;

    setUp(() async {
      tmpDir = await Directory.systemTemp.createTemp('dermascan_profile_');
      dbPath = '${tmpDir.path}/profile_test.db';
    });

    tearDown(() => tmpDir.delete(recursive: true));

    test('persists created profiles across database reopen', () async {
      final firstDb = AppDatabase(seeder: testSeeder(), pathOverride: dbPath);
      final storage = LocalImageStorage(baseDirProvider: () async => tmpDir);
      final firstDs = ProfileLocalDataSourceImpl(
        appDatabase: firstDb,
        imageStorage: storage,
        prefsDirProvider: () async => tmpDir,
      );

      final created = await firstDs.createProfile(
        UserProfileModel(
          fullName: 'Irwan Afandi',
          gender: 'L',
          birthDate: DateTime(2000, 1, 10),
        ),
      );
      await firstDs.setActiveProfileId(created.userId!);
      await firstDb.close();

      // Reopen database & datasource (simulates app restart)
      final secondDb = AppDatabase(seeder: testSeeder(), pathOverride: dbPath);
      final secondDs = ProfileLocalDataSourceImpl(
        appDatabase: secondDb,
        imageStorage: storage,
        prefsDirProvider: () async => tmpDir,
      );

      final profiles = await secondDs.getProfiles();
      expect(profiles.length, 1);
      expect(profiles.first.fullName, 'Irwan Afandi');
      expect(profiles.first.gender, 'L');
      expect(profiles.first.birthDate, DateTime(2000, 1, 10));
      expect(await secondDs.getActiveProfileId(), created.userId);

      await secondDb.close();
    });

    test('deleteProfile removes screening image files too', () async {
      final appDb = AppDatabase(seeder: testSeeder(), pathOverride: inMemoryDatabasePath);
      final db = await appDb.database;
      final storage = LocalImageStorage(baseDirProvider: () async => tmpDir);
      final ds = ProfileLocalDataSourceImpl(
        appDatabase: appDb,
        imageStorage: storage,
        prefsDirProvider: () async => tmpDir,
      );

      final user = await ds.createProfile(
        UserProfileModel(
          fullName: 'Hapus Aku',
          gender: 'P',
          birthDate: DateTime(1995, 3, 20),
        ),
      );
      final photo = File('${tmpDir.path}/scr_test.jpg');
      await photo.writeAsString('dummy-bytes');

      final ackId = await diseaseId(db, 'ACK');
      await insertScreening(
        db,
        userId: user.userId!,
        primaryDiseaseId: ackId,
        imagePath: photo.path,
      );

      expect(await photo.exists(), isTrue);
      await ds.deleteProfile(user.userId!);

      expect(await photo.exists(), isFalse);
      expect(await ds.getProfiles(), isEmpty);
      await appDb.close();
    });
  });

  group('F-10 ProfileCubit & DI', () {
    late Directory tmpDir;
    late GetIt locator;

    setUp(() async {
      tmpDir = await Directory.systemTemp.createTemp('dermascan_cubit_');
      locator = GetIt.asNewInstance();
      await registerCoreDependencies(
        locator,
        apiBaseUrl: 'http://10.0.2.2:8000',
        databasePath: inMemoryDatabasePath,
        seedLoader: loadSeedAsset,
        profilePrefsDirProvider: () async => tmpDir,
      );
    });

    tearDown(() async {
      await locator<AppDatabase>().close();
      await tmpDir.delete(recursive: true);
    });

    blocTest<ProfileCubit, ProfileState>(
      'emits [ProfileLoading, ProfileEmpty] when no profiles exist',
      build: () => locator<ProfileCubit>(),
      act: (cubit) => cubit.loadProfiles(),
      expect: () => [const ProfileLoading(), const ProfileEmpty()],
    );

    test('createProfile, switchProfile, updateProfile, deleteProfile flow', () async {
      final cubit = locator<ProfileCubit>();

      // Create first profile
      expect(
        await cubit.createUserProfile(
          fullName: 'Budi',
          gender: 'L',
          birthDate: DateTime(1990, 5, 17),
        ),
        isTrue,
      );
      expect(cubit.state, isA<ProfileLoaded>());
      final s1 = cubit.state as ProfileLoaded;
      expect(s1.profiles.length, 1);
      expect(s1.activeProfile.fullName, 'Budi');
      final budiId = s1.activeProfile.userId!;

      // Create second profile (auto-activates)
      expect(
        await cubit.createUserProfile(
          fullName: 'Ani',
          gender: 'P',
          birthDate: DateTime(1998, 2, 10),
        ),
        isTrue,
      );
      final s2 = cubit.state as ProfileLoaded;
      expect(s2.profiles.length, 2);
      expect(s2.activeProfile.fullName, 'Ani');
      final aniId = s2.activeProfile.userId!;

      // Switch back to Budi
      await cubit.switchProfile(budiId);
      final s3 = cubit.state as ProfileLoaded;
      expect(s3.activeProfile.userId, budiId);

      // Update Budi
      expect(
        await cubit.updateUserProfile(s3.activeProfile.copyWith(fullName: 'Budi Santoso')),
        isTrue,
      );
      final s4 = cubit.state as ProfileLoaded;
      expect(s4.activeProfile.fullName, 'Budi Santoso');

      // Delete Ani -> Budi stays
      expect(await cubit.deleteUserProfile(aniId), isTrue);
      final s5 = cubit.state as ProfileLoaded;
      expect(s5.profiles.length, 1);

      // Delete Budi -> ProfileEmpty
      expect(await cubit.deleteUserProfile(budiId), isTrue);
      expect(cubit.state, const ProfileEmpty());

      await cubit.close();
    });
  });

  group('Clean Architecture layer lint (G-04)', () {
    test('domain/ and presentation/ do not import sqflite or dio', () async {
      final profileRoot = Directory('lib/features/profile');
      final dartFiles = profileRoot
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.dart'));

      for (final file in dartFiles) {
        final normalized = file.path.replaceAll(r'\', '/');
        if (normalized.contains('/domain/') || normalized.contains('/presentation/')) {
          final content = await file.readAsString();
          expect(content.contains("package:sqflite"), isFalse, reason: normalized);
          expect(content.contains("package:dio"), isFalse, reason: normalized);
        }
      }
    });
  });
}
