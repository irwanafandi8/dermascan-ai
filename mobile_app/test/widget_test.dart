import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:get_it/get_it.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/features/history/presentation/cubit/history_cubit.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_cubit.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_state.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_bloc.dart';
import 'package:mobile_app/injection_container.dart';
import 'package:mobile_app/main.dart';
import 'package:sqflite/sqflite.dart';

import 'helpers/test_database.dart';

void main() {
  setUpAll(initSqfliteFfi);

  testWidgets(
    'DermaScanApp routes to OnboardingPage when empty, then MainShellPage when profile exists',
    (tester) async {
      late Directory tmpDir;
      late GetIt locator;
      late ProfileCubit profileCubit;
      late ScreeningBloc screeningBloc;
      late HistoryCubit historyCubit;

      await tester.runAsync(() async {
        tmpDir = await Directory.systemTemp.createTemp('dermascan_app_');
        locator = GetIt.asNewInstance();
        await registerCoreDependencies(
          locator,
          apiBaseUrl: 'http://10.0.2.2:8000',
          databasePath: inMemoryDatabasePath,
          seedLoader: loadSeedAsset,
          profilePrefsDirProvider: () async => tmpDir,
          imageStorageBaseDirProvider: () async => tmpDir,
        );
        profileCubit = locator<ProfileCubit>();
        screeningBloc = locator<ScreeningBloc>();
        historyCubit = locator<HistoryCubit>();
        await profileCubit.loadProfiles();
      });

      await tester.pumpWidget(
        DermaScanApp(
          profileCubit: profileCubit,
          screeningBloc: screeningBloc,
          historyCubit: historyCubit,
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('Selamat Datang di DermaScan AI'), findsOneWidget);
      expect(find.text('Simpan & Mulai'), findsOneWidget);

      await tester.runAsync(() async {
        await profileCubit.createUserProfile(
          fullName: 'Tiara Sifani',
          gender: 'P',
          birthDate: DateTime(2002, 4, 12),
        );
        final activeId = (profileCubit.state as ProfileLoaded).activeProfile.userId!;
        await historyCubit.loadHistory(activeId);
      });
      await tester.pumpAndSettle();

      expect(find.text('Halo, Tiara Sifani'), findsOneWidget);
      expect(find.text('Mulai Skrining Kulit'), findsOneWidget);
      expect(find.text('Beranda'), findsOneWidget);
      expect(find.text('Pindai'), findsOneWidget);
      expect(find.text('Riwayat'), findsOneWidget);

      await tester.runAsync(() async {
        await profileCubit.close();
        await screeningBloc.close();
        await historyCubit.close();
        await locator<AppDatabase>().close();
        await tmpDir.delete(recursive: true);
      });
    },
  );
}
