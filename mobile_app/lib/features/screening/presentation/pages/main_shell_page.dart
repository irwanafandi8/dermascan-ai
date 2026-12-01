import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../profile/presentation/cubit/profile_cubit.dart';
import '../../../profile/presentation/cubit/profile_state.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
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
        recentHistorySection: widget.recentHistorySection,
      ),
      const SizedBox.shrink(),
      widget.historyPage ?? _HistoryPlaceholderPage(onStartScreening: _launchScanFlow),
    ];

    return Scaffold(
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
    );
  }
}

class _HistoryPlaceholderPage extends StatelessWidget {
  const _HistoryPlaceholderPage({required this.onStartScreening});

  final VoidCallback onStartScreening;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Riwayat Skrining')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(
                    Icons.folder_special_outlined,
                    size: 48,
                    color: AppColors.primaryTeal,
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'Riwayat Tersimpan Lokal',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 6),
                  const Text(
                    'Daftar riwayat lengkap, detail gejala, dan linimasa pemantauan lesi akan tampil di sini.',
                    textAlign: TextAlign.center,
                    style: TextStyle(color: AppColors.textMuted, height: 1.4),
                  ),
                  const SizedBox(height: 16),
                  FilledButton.icon(
                    onPressed: onStartScreening,
                    icon: const Icon(Icons.add_a_photo_outlined),
                    label: const Text('Mulai Skrining Baru'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
