import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../history/presentation/cubit/history_cubit.dart';
import '../../../history/presentation/cubit/history_state.dart';
import '../../../history/presentation/pages/history_page.dart';
import '../../../history/presentation/widgets/recent_history_section.dart';
import '../../../profile/presentation/cubit/profile_cubit.dart';
import '../../../profile/presentation/cubit/profile_state.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
import '../bloc/screening_state.dart';
import 'home_page.dart';
import 'scan_photo_page.dart';

/// Main 3-tab shell: Beranda (0), prominent center Pindai action (1), Riwayat (2).
class MainShellPage extends StatefulWidget {
  const MainShellPage({
    super.key,
    this.historyPage,
    this.recentHistorySection,
  });

  final Widget? historyPage;
  final Widget? recentHistorySection;

  @override
  State<MainShellPage> createState() => _MainShellPageState();
}

class _MainShellPageState extends State<MainShellPage> {
  int _selectedIndex = 0;
  int? _lastLoadedUserId;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      _reloadHistoryForActiveProfile();
    });
  }

  void _reloadHistoryForActiveProfile({bool force = false}) {
    final profileState = context.read<ProfileCubit>().state;
    if (profileState is! ProfileLoaded) return;
    final userId = profileState.activeProfile.userId;
    if (userId == null) return;
    final historyState = context.read<HistoryCubit>().state;
    final alreadyLoadedForUser =
        historyState is HistoryLoaded && historyState.userId == userId;
    if (force || (_lastLoadedUserId != userId && !alreadyLoadedForUser)) {
      _lastLoadedUserId = userId;
      context.read<HistoryCubit>().loadHistory(userId);
    } else {
      _lastLoadedUserId = userId;
    }
  }

  void _launchScanFlow() {
    final profileState = context.read<ProfileCubit>().state;
    final active = profileState is ProfileLoaded ? profileState.activeProfile : null;

    context.read<ScreeningBloc>().add(
          ResetScreeningEvent(
            userId: active?.userId,
            age: active?.age,
            gender: active?.gender,
          ),
        );

    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => ScanPhotoPage(
          onOpenHistoryTab: () {
            if (mounted) {
              setState(() => _selectedIndex = 2);
              _reloadHistoryForActiveProfile(force: true);
            }
          },
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final pages = <Widget>[
      HomePage(
        onStartScreening: _launchScanFlow,
        onOpenHistory: () => setState(() => _selectedIndex = 2),
        recentHistorySection: widget.recentHistorySection ?? const RecentHistorySection(),
      ),
      const SizedBox.shrink(),
      widget.historyPage ?? HistoryPage(onStartScreening: _launchScanFlow),
    ];

    return MultiBlocListener(
      listeners: [
        BlocListener<ProfileCubit, ProfileState>(
          listener: (context, state) {
            if (state is ProfileLoaded) {
              _reloadHistoryForActiveProfile();
            }
          },
        ),
        BlocListener<ScreeningBloc, ScreeningState>(
          listener: (context, state) {
            if (state is ScreeningSuccessState) {
              _reloadHistoryForActiveProfile(force: true);
            }
          },
        ),
      ],
      child: Scaffold(
        body: IndexedStack(
          index: _selectedIndex == 1 ? 0 : _selectedIndex,
          children: pages,
        ),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _selectedIndex,
          onDestinationSelected: (idx) {
            if (idx == 1) {
              _launchScanFlow();
              return;
            }
            setState(() => _selectedIndex = idx);
          },
          destinations: [
            const NavigationDestination(
              icon: Icon(Icons.home_outlined),
              selectedIcon: Icon(Icons.home_rounded, color: AppColors.primaryTeal),
              label: 'Beranda',
            ),
            NavigationDestination(
              icon: Container(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                decoration: BoxDecoration(
                  color: AppColors.primaryTeal,
                  borderRadius: BorderRadius.circular(20),
                ),
                child: const Icon(Icons.camera_alt_rounded, color: Colors.white),
              ),
              label: 'Pindai',
            ),
            const NavigationDestination(
              icon: Icon(Icons.history_outlined),
              selectedIcon: Icon(Icons.history_rounded, color: AppColors.primaryTeal),
              label: 'Riwayat',
            ),
          ],
        ),
      ),
    );
  }
}
