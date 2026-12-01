import 'dart:io';

import 'package:get_it/get_it.dart';

import 'core/database/app_database.dart';
import 'core/database/disease_seeder.dart';
import 'core/network/dio_client.dart';
import 'core/storage/local_image_storage.dart';
import 'features/profile/data/datasources/profile_local_data_source.dart';
import 'features/profile/data/repositories/profile_repository_impl.dart';
import 'features/profile/domain/repositories/profile_repository.dart';
import 'features/profile/domain/usecases/profile_usecases.dart';
import 'features/profile/presentation/cubit/profile_cubit.dart';

final sl = GetIt.instance;

/// Registers core and feature dependencies on the global locator.
Future<void> initDependencies() => registerCoreDependencies(sl);

/// Registers core + feature dependencies on [locator] (injectable for tests).
Future<void> registerCoreDependencies(
  GetIt locator, {
  String? apiBaseUrl,
  String? databasePath,
  Future<String> Function()? seedLoader,
  Future<Directory> Function()? profilePrefsDirProvider,
}) async {
  locator
    ..registerLazySingleton<DiseaseSeeder>(() => DiseaseSeeder(loadJson: seedLoader))
    ..registerLazySingleton<AppDatabase>(
      () => AppDatabase(seeder: locator<DiseaseSeeder>(), pathOverride: databasePath),
    )
    ..registerLazySingleton<LocalImageStorage>(LocalImageStorage.new)
    ..registerLazySingleton<DioClient>(() => DioClient(baseUrl: apiBaseUrl));

  // Open eagerly so seeding / schema problems surface at startup, not at first use.
  await locator<AppDatabase>().database;

  _registerProfileFeature(locator, prefsDirProvider: profilePrefsDirProvider);
}

void _registerProfileFeature(
  GetIt locator, {
  Future<Directory> Function()? prefsDirProvider,
}) {
  locator
    ..registerLazySingleton<ProfileLocalDataSource>(
      () => ProfileLocalDataSourceImpl(
        appDatabase: locator<AppDatabase>(),
        imageStorage: locator<LocalImageStorage>(),
        prefsDirProvider: prefsDirProvider,
      ),
    )
    ..registerLazySingleton<ProfileRepository>(
      () => ProfileRepositoryImpl(locator<ProfileLocalDataSource>()),
    )
    ..registerLazySingleton(() => GetProfilesUseCase(locator<ProfileRepository>()))
    ..registerLazySingleton(() => CreateProfileUseCase(locator<ProfileRepository>()))
    ..registerLazySingleton(() => UpdateProfileUseCase(locator<ProfileRepository>()))
    ..registerLazySingleton(() => DeleteProfileUseCase(locator<ProfileRepository>()))
    ..registerLazySingleton(() => GetActiveProfileIdUseCase(locator<ProfileRepository>()))
    ..registerLazySingleton(() => SetActiveProfileIdUseCase(locator<ProfileRepository>()))
    ..registerFactory<ProfileCubit>(
      () => ProfileCubit(
        getProfiles: locator<GetProfilesUseCase>(),
        createProfile: locator<CreateProfileUseCase>(),
        updateProfile: locator<UpdateProfileUseCase>(),
        deleteProfile: locator<DeleteProfileUseCase>(),
        getActiveProfileId: locator<GetActiveProfileIdUseCase>(),
        setActiveProfileId: locator<SetActiveProfileIdUseCase>(),
      ),
    );
}
