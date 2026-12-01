import 'package:get_it/get_it.dart';

import 'core/database/app_database.dart';
import 'core/database/disease_seeder.dart';
import 'core/network/dio_client.dart';
import 'core/storage/local_image_storage.dart';

final sl = GetIt.instance;

/// Registers core dependencies on the global locator. Feature registrations
/// (profile, screening, history) are added in T4.2 - T4.5.
Future<void> initDependencies() => registerCoreDependencies(sl);

/// Registers core dependencies on [locator] (injectable for tests).
Future<void> registerCoreDependencies(
  GetIt locator, {
  String? apiBaseUrl,
  String? databasePath,
  Future<String> Function()? seedLoader,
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
}
