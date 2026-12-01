import 'dart:io';

import 'package:get_it/get_it.dart';

import 'core/database/app_database.dart';
import 'core/database/disease_seeder.dart';
import 'core/network/dio_client.dart';
import 'core/storage/local_image_storage.dart';
import 'features/history/data/datasources/history_local_data_source.dart';
import 'features/history/data/repositories/history_repository_impl.dart';
import 'features/history/domain/repositories/history_repository.dart';
import 'features/history/domain/usecases/history_usecases.dart';
import 'features/history/presentation/cubit/history_cubit.dart';
import 'features/profile/data/datasources/profile_local_data_source.dart';
import 'features/profile/data/repositories/profile_repository_impl.dart';
import 'features/profile/domain/repositories/profile_repository.dart';
import 'features/profile/domain/usecases/profile_usecases.dart';
import 'features/profile/presentation/cubit/profile_cubit.dart';
import 'features/screening/data/datasources/screening_local_data_source.dart';
import 'features/screening/data/datasources/screening_remote_data_source.dart';
import 'features/screening/data/repositories/screening_repository_impl.dart';
import 'features/screening/domain/repositories/screening_repository.dart';
import 'features/screening/domain/usecases/screening_usecases.dart';
import 'features/screening/presentation/bloc/screening_bloc.dart';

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
  Future<Directory> Function()? imageStorageBaseDirProvider,
}) async {
  locator
    ..registerLazySingleton<DiseaseSeeder>(() => DiseaseSeeder(loadJson: seedLoader))
    ..registerLazySingleton<AppDatabase>(
      () => AppDatabase(seeder: locator<DiseaseSeeder>(), pathOverride: databasePath),
    )
    ..registerLazySingleton<LocalImageStorage>(
      () => LocalImageStorage(baseDirProvider: imageStorageBaseDirProvider),
    )
    ..registerLazySingleton<DioClient>(() => DioClient(baseUrl: apiBaseUrl));

  // Open eagerly so seeding / schema problems surface at startup, not at first use.
  await locator<AppDatabase>().database;

  _registerProfileFeature(locator, prefsDirProvider: profilePrefsDirProvider);
  _registerScreeningFeature(locator);
  _registerHistoryFeature(locator);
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

void _registerScreeningFeature(GetIt locator) {
  locator
    ..registerLazySingleton<ScreeningRemoteDataSource>(
      () => ScreeningRemoteDataSourceImpl(locator<DioClient>()),
    )
    ..registerLazySingleton<ScreeningLocalDataSource>(
      () => ScreeningLocalDataSourceImpl(
        appDatabase: locator<AppDatabase>(),
        imageStorage: locator<LocalImageStorage>(),
      ),
    )
    ..registerLazySingleton<ScreeningRepository>(
      () => ScreeningRepositoryImpl(
        remoteDataSource: locator<ScreeningRemoteDataSource>(),
        localDataSource: locator<ScreeningLocalDataSource>(),
      ),
    )
    ..registerLazySingleton(
      () => AnalyzeAndSaveScreeningUseCase(locator<ScreeningRepository>()),
    )
    ..registerLazySingleton(
      () => GetLesionGroupsUseCase(locator<ScreeningRepository>()),
    )
    ..registerLazySingleton(
      () => UpdateScreeningNotesUseCase(locator<ScreeningRepository>()),
    )
    ..registerFactory<ScreeningBloc>(
      () => ScreeningBloc(
        analyzeAndSaveScreening: locator<AnalyzeAndSaveScreeningUseCase>(),
        updateScreeningNotes: locator<UpdateScreeningNotesUseCase>(),
      ),
    );
}

void _registerHistoryFeature(GetIt locator) {
  locator
    ..registerLazySingleton<HistoryLocalDataSource>(
      () => HistoryLocalDataSourceImpl(
        appDatabase: locator<AppDatabase>(),
        imageStorage: locator<LocalImageStorage>(),
      ),
    )
    ..registerLazySingleton<HistoryRepository>(
      () => HistoryRepositoryImpl(locator<HistoryLocalDataSource>()),
    )
    ..registerLazySingleton(() => GetHistoryListUseCase(locator<HistoryRepository>()))
    ..registerLazySingleton(
      () => GetHistoryLesionGroupsUseCase(locator<HistoryRepository>()),
    )
    ..registerLazySingleton(() => GetLesionTimelineUseCase(locator<HistoryRepository>()))
    ..registerLazySingleton(() => GetHistoryDetailUseCase(locator<HistoryRepository>()))
    ..registerLazySingleton(() => UpdateHistoryNotesUseCase(locator<HistoryRepository>()))
    ..registerLazySingleton(
      () => DeleteHistoryScreeningUseCase(locator<HistoryRepository>()),
    )
    ..registerFactory<HistoryCubit>(
      () => HistoryCubit(
        getHistoryList: locator<GetHistoryListUseCase>(),
        getLesionGroups: locator<GetHistoryLesionGroupsUseCase>(),
        getLesionTimeline: locator<GetLesionTimelineUseCase>(),
        getHistoryDetail: locator<GetHistoryDetailUseCase>(),
        updateHistoryNotes: locator<UpdateHistoryNotesUseCase>(),
        deleteHistoryScreening: locator<DeleteHistoryScreeningUseCase>(),
      ),
    );
}
