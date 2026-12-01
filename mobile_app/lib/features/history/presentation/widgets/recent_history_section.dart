import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../cubit/history_cubit.dart';
import '../cubit/history_state.dart';
import '../pages/history_detail_page.dart';
import '../pages/history_page.dart';

/// Displays up to 3 latest screenings on `HomePage` sourced from offline `HistoryCubit`.
class RecentHistorySection extends StatelessWidget {
  const RecentHistorySection({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<HistoryCubit, HistoryState>(
      builder: (context, state) {
        if (state is HistoryLoading) {
          return const Padding(
            padding: EdgeInsets.symmetric(vertical: 16),
            child: Center(child: CircularProgressIndicator()),
          );
        }
        if (state is! HistoryLoaded || state.items.isEmpty) {
          return Card(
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
          );
        }

        final recent = state.items.take(3).toList();
        return Column(
          children: [
            for (var i = 0; i < recent.length; i++) ...[
              if (i > 0) const SizedBox(height: 8),
              HistorySummaryCard(
                item: recent[i],
                onTap: () {
                  Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder: (_) => HistoryDetailPage(
                        screeningId: recent[i].screeningId,
                      ),
                    ),
                  );
                },
              ),
            ],
          ],
        );
      },
    );
  }
}
