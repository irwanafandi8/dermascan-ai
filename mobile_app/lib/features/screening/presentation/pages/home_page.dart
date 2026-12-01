import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../profile/presentation/cubit/profile_cubit.dart';
import '../../../profile/presentation/cubit/profile_state.dart';
import '../../../profile/presentation/widgets/profile_switcher.dart';

/// Screen 2: Home screen with active Profile Switcher, Hero CTA, 3 photo tips,
/// and recent screening summary / empty state (DESIGN.md section 6.2).
class HomePage extends StatelessWidget {
  const HomePage({
    super.key,
    required this.onStartScreening,
    required this.onOpenHistory,
    this.recentHistorySection,
  });

  final VoidCallback onStartScreening;
  final VoidCallback onOpenHistory;
  final Widget? recentHistorySection;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: BlocBuilder<ProfileCubit, ProfileState>(
          builder: (context, state) {
            final name = state is ProfileLoaded ? state.activeProfile.fullName : 'Pengguna';
            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'DermaScan AI',
                  style: TextStyle(fontSize: 12.5, color: AppColors.textMuted),
                ),
                Text(
                  'Halo, $name',
                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17),
                  overflow: TextOverflow.ellipsis,
                ),
              ],
            );
          },
        ),
        actions: const [
          Padding(
            padding: EdgeInsets.only(right: 12),
            child: ProfileSwitcher(),
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(AppDimens.screenPadding),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Hero CTA Card
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: AppColors.primaryContainer.withValues(alpha: 0.7),
                borderRadius: BorderRadius.circular(AppDimens.radiusCard),
                border: Border.all(color: AppColors.primaryTeal.withValues(alpha: 0.25)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          color: AppColors.cardWhite,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: const Icon(
                          Icons.center_focus_strong_rounded,
                          color: AppColors.primaryTeal,
                          size: 28,
                        ),
                      ),
                      const SizedBox(width: 12),
                      const Expanded(
                        child: Text(
                          'Skrining Awal Lesi Kulit Multimodal',
                          style: TextStyle(
                            fontWeight: FontWeight.w800,
                            fontSize: 16.5,
                            color: AppColors.textDark,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  const Text(
                    'Gabungkan analisis visual foto lesi kulit dan gejala klinis untuk mendapatkan panduan triase awal sebelum berkonsultasi ke dokter.',
                    style: TextStyle(color: AppColors.textDark, height: 1.4, fontSize: 13),
                  ),
                  const SizedBox(height: 16),
                  FilledButton.icon(
                    key: const Key('hero_start_screening_button'),
                    onPressed: onStartScreening,
                    icon: const Icon(Icons.camera_alt_outlined),
                    label: const Text('Mulai Skrining Kulit'),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),

            // 3 Photo Tips
            const Text(
              '3 Tips Pengambilan Foto yang Baik',
              style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15.5),
            ),
            const SizedBox(height: 10),
            const _PhotoTipTile(
              icon: Icons.wb_sunny_outlined,
              title: '1. Pencahayaan Terang & Merata',
              subtitle: 'Ambil di ruangan terang atau dekat cahaya alami tanpa bayangan tajam.',
            ),
            const SizedBox(height: 8),
            const _PhotoTipTile(
              icon: Icons.straighten_rounded,
              title: '2. Jarak Ideal Sekitar 15 cm',
              subtitle: 'Posisikan lesi tepat di tengah bingkai fokus agar tekstur terlihat jelas.',
            ),
            const SizedBox(height: 8),
            const _PhotoTipTile(
              icon: Icons.hdr_strong_outlined,
              title: '3. Fokus Tajam & Tanpa Filter',
              subtitle: 'Pastikan gambar tidak buram dan hindari pemakaian efek kamera.',
            ),
            const SizedBox(height: 20),

            // Recent History Section
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'Riwayat Skrining Terbaru',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15.5),
                ),
                TextButton(
                  onPressed: onOpenHistory,
                  child: const Text('Lihat Semua'),
                ),
              ],
            ),
            const SizedBox(height: 6),
            recentHistorySection ??
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(20),
                    child: Column(
                      children: [
                        const Icon(
                          Icons.history_toggle_off_rounded,
                          size: 38,
                          color: AppColors.textMuted,
                        ),
                        const SizedBox(height: 8),
                        const Text(
                          'Belum Ada Riwayat Skrining',
                          style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'Hasil skrining yang Anda lakukan akan tersimpan otomatis secara lokal di perangkat ini.',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: AppColors.textMuted, fontSize: 12.5, height: 1.4),
                        ),
                      ],
                    ),
                  ),
                ),
          ],
        ),
      ),
    );
  }
}

class _PhotoTipTile extends StatelessWidget {
  const _PhotoTipTile({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: AppColors.primaryContainer,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Icon(icon, color: AppColors.primaryTeal, size: 20),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    subtitle,
                    style: const TextStyle(color: AppColors.textMuted, fontSize: 12.5, height: 1.35),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
