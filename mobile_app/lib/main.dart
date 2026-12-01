import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import 'core/theme/app_theme.dart';
import 'features/history/presentation/cubit/history_cubit.dart';
import 'features/profile/presentation/cubit/profile_cubit.dart';
import 'features/profile/presentation/cubit/profile_state.dart';
import 'features/profile/presentation/pages/onboarding_page.dart';
import 'features/screening/presentation/bloc/screening_bloc.dart';
import 'features/screening/presentation/pages/main_shell_page.dart';
import 'injection_container.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await initDependencies();
  runApp(const DermaScanApp());
}

class DermaScanApp extends StatelessWidget {
  const DermaScanApp({
    super.key,
    this.profileCubit,
    this.screeningBloc,
    this.historyCubit,
  });

  final ProfileCubit? profileCubit;
  final ScreeningBloc? screeningBloc;
  final HistoryCubit? historyCubit;

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        if (profileCubit != null)
          BlocProvider<ProfileCubit>.value(value: profileCubit!)
        else
          BlocProvider<ProfileCubit>(
            create: (_) => sl<ProfileCubit>()..loadProfiles(),
          ),
        if (screeningBloc != null)
          BlocProvider<ScreeningBloc>.value(value: screeningBloc!)
        else
          BlocProvider<ScreeningBloc>(
            create: (_) => sl<ScreeningBloc>(),
          ),
        if (historyCubit != null)
          BlocProvider<HistoryCubit>.value(value: historyCubit!)
        else
          BlocProvider<HistoryCubit>(
            create: (_) => sl<HistoryCubit>(),
          ),
      ],
      child: MaterialApp(
        title: 'DermaScan AI',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        home: const _RootRouter(),
      ),
    );
  }
}

class _RootRouter extends StatelessWidget {
  const _RootRouter();

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProfileCubit, ProfileState>(
      builder: (context, state) {
        return switch (state) {
          ProfileInitial() || ProfileLoading() => const Scaffold(
              body: Center(child: CircularProgressIndicator()),
            ),
          ProfileEmpty() || ProfileError() => const OnboardingPage(),
          ProfileLoaded() => const MainShellPage(),
        };
      },
    );
  }
}
