import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/severity.dart';
import '../../../screening/domain/entities/clinical_symptoms_input.dart';
import '../../domain/entities/history_entities.dart';
import '../cubit/history_cubit.dart';
import '../cubit/history_state.dart';
import 'history_detail_page.dart';
import 'lesion_timeline_page.dart';

/// Screen 7: 100% offline History view with "Semua" and "Kelompok Lesi" tabs.
class HistoryPage extends StatelessWidget {
  const HistoryPage({
    super.key,
    required this.onStartScreening,
  });

  final VoidCallback onStartScreening;

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Riwayat Skrining'),
          bottom: const TabBar(
            tabs: [
              Tab(text: 'Semua'),
              Tab(text: 'Kelompok Lesi'),
            ],
          ),
        ),
        body: BlocBuilder<HistoryCubit, HistoryState>(
          builder: (context, state) {
            return switch (state) {
              HistoryInitial() || HistoryLoading() => const Center(
                  child: CircularProgressIndicator(),
                ),
              HistoryError(:final message) => Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(message, textAlign: TextAlign.center),
                  ),
                ),
              HistoryLoaded(:final userId, :final items, :final lesionGroups) => TabBarView(
                  children: [
                    _AllHistoryTab(
                      items: items,
                      onStartScreening: onStartScreening,
                    ),
                    _LesionGroupsTab(
                      userId: userId,
                      groups: lesionGroups,
                      onStartScreening: onStartScreening,
                    ),
                  ],
                ),
            };
          },
        ),
      ),
    );
  }
}

class _AllHistoryTab extends StatelessWidget {
  const _AllHistoryTab({
    required this.items,
    required this.onStartScreening,
  });

  final List<HistorySummary> items;
  final VoidCallback onStartScreening;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return _EmptyHistoryView(onStartScreening: onStartScreening);
    }

    return ListView.separated(
      padding: const EdgeInsets.all(AppDimens.screenPadding),
      itemCount: items.length,
      separatorBuilder: (_, _) => const SizedBox(height: 10),
      itemBuilder: (context, index) {
        final item = items[index];
        return HistorySummaryCard(
          item: item,
          onTap: () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => HistoryDetailPage(screeningId: item.screeningId),
              ),
            );
          },
        );
      },
    );
  }
}

class _LesionGroupsTab extends StatelessWidget {
  const _LesionGroupsTab({
    required this.userId,
    required this.groups,
    required this.onStartScreening,
  });

  final int userId;
  final List<HistoryLesionGroup> groups;
  final VoidCallback onStartScreening;

  @override
  Widget build(BuildContext context) {
    if (groups.isEmpty) {
      return _EmptyHistoryView(onStartScreening: onStartScreening);
    }

    return ListView.separated(
      padding: const EdgeInsets.all(AppDimens.screenPadding),
      itemCount: groups.length,
      separatorBuilder: (_, _) => const SizedBox(height: 10),
      itemBuilder: (context, index) {
        final g = groups[index];
        final severity = g.latestSeverityLevel != null
            ? SeverityLevel.fromCode(g.latestSeverityLevel!)
            : null;
        final location = g.latestBodyLocation != null
            ? BodyLocationInfo.labelFor(g.latestBodyLocation!)
            : 'Lokasi tidak tercatat';
        final lastDate = DateFormat('dd MMM yyyy').format(g.lastAt);

        return Card(
          child: InkWell(
            borderRadius: BorderRadius.circular(AppDimens.radiusCard),
            onTap: () {
              Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => LesionTimelinePage(
                    userId: userId,
                    lesionGroupId: g.lesionGroupId,
                  ),
                ),
              );
            },
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(10),
                    child: SizedBox(
                      width: 60,
                      height: 60,
                      child: g.latestImagePath != null && File(g.latestImagePath!).existsSync()
                          ? Image.file(File(g.latestImagePath!), fit: BoxFit.cover)
                          : Container(
                              color: AppColors.primaryContainer,
                              child: const Icon(
                                Icons.timeline_rounded,
                                color: AppColors.primaryTeal,
                              ),
                            ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          '$location • ${g.screeningCount} pemeriksaan',
                          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          'Terakhir: ${g.latestDiseaseName ?? '-'} ($lastDate)',
                          style: const TextStyle(color: AppColors.textMuted, fontSize: 12.5),
                          overflow: TextOverflow.ellipsis,
                        ),
                        if (severity != null) ...[
                          const SizedBox(height: 6),
                          SeverityBadge(severity: severity),
                        ],
                      ],
                    ),
                  ),
                  const Icon(Icons.chevron_right_rounded, color: AppColors.textMuted),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class HistorySummaryCard extends StatelessWidget {
  const HistorySummaryCard({
    super.key,
    required this.item,
    required this.onTap,
  });

  final HistorySummary item;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final severity = SeverityLevel.fromCode(item.severityLevel);
    final dateText = DateFormat('dd MMM yyyy, HH:mm').format(item.createdAt);

    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(AppDimens.radiusCard),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(10),
                child: SizedBox(
                  width: 60,
                  height: 60,
                  child: File(item.imagePath).existsSync()
                      ? Image.file(File(item.imagePath), fit: BoxFit.cover)
                      : Container(
                          color: AppColors.primaryContainer,
                          child: const Icon(Icons.image_outlined, color: AppColors.primaryTeal),
                        ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${item.diseaseName} (${item.diseaseCode})',
                      style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 3),
                    Text(
                      dateText,
                      style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
                    ),
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        SeverityBadge(severity: severity),
                        const SizedBox(width: 8),
                        Text(
                          '${item.finalConfidence.toStringAsFixed(2)}%',
                          style: const TextStyle(
                            fontWeight: FontWeight.w700,
                            fontSize: 13,
                            color: AppColors.primaryTeal,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right_rounded, color: AppColors.textMuted),
            ],
          ),
        ),
      ),
    );
  }
}

class _EmptyHistoryView extends StatelessWidget {
  const _EmptyHistoryView({required this.onStartScreening});

  final VoidCallback onStartScreening;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Card(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(
                  Icons.history_toggle_off_rounded,
                  size: 48,
                  color: AppColors.textMuted,
                ),
                const SizedBox(height: 12),
                const Text(
                  'Belum Ada Riwayat Skrining',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                ),
                const SizedBox(height: 6),
                const Text(
                  'Seluruh riwayat skrining tersimpan aman secara lokal dan dapat dibuka kapan saja tanpa koneksi internet.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: AppColors.textMuted, height: 1.4),
                ),
                const SizedBox(height: 16),
                FilledButton.icon(
                  onPressed: onStartScreening,
                  icon: const Icon(Icons.add_a_photo_outlined),
                  label: const Text('Mulai Skrining Pertama'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
