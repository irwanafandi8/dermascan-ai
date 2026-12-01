import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/severity.dart';
import '../../domain/entities/history_entities.dart';
import '../cubit/history_cubit.dart';
import 'history_detail_page.dart';

/// Chronological ascending (ASC) timeline comparing photos & confidence scores
/// across checkups of the same `lesion_group_id`.
class LesionTimelinePage extends StatefulWidget {
  const LesionTimelinePage({
    super.key,
    required this.userId,
    required this.lesionGroupId,
  });

  final int userId;
  final String lesionGroupId;

  @override
  State<LesionTimelinePage> createState() => _LesionTimelinePageState();
}

class _LesionTimelinePageState extends State<LesionTimelinePage> {
  List<HistorySummary> _entries = const [];
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadTimeline();
  }

  Future<void> _loadTimeline() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    final res = await context.read<HistoryCubit>().loadTimeline(
          userId: widget.userId,
          lesionGroupId: widget.lesionGroupId,
        );
    if (!mounted) return;
    res.fold(
      (failure) => setState(() {
        _error = failure.message;
        _loading = false;
      }),
      (list) => setState(() {
        _entries = list;
        _loading = false;
      }),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Linimasa Pemantauan Lesi')),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null) {
      return Center(child: Text(_error!));
    }
    if (_entries.isEmpty) {
      return const Center(
        child: Text('Belum ada catatan pemeriksaan pada kelompok lesi ini.'),
      );
    }

    return ListView.separated(
      padding: const EdgeInsets.all(AppDimens.screenPadding),
      itemCount: _entries.length,
      separatorBuilder: (_, _) => const SizedBox(height: 12),
      itemBuilder: (context, index) {
        final item = _entries[index];
        final prev = index > 0 ? _entries[index - 1] : null;
        final delta = prev != null ? item.finalConfidence - prev.finalConfidence : null;
        final severity = SeverityLevel.fromCode(item.severityLevel);
        final dateText = DateFormat('dd MMM yyyy, HH:mm').format(item.createdAt);

        return Card(
          child: InkWell(
            borderRadius: BorderRadius.circular(AppDimens.radiusCard),
            onTap: () async {
              final deleted = await Navigator.of(context).push<bool>(
                MaterialPageRoute<bool>(
                  builder: (_) => HistoryDetailPage(screeningId: item.screeningId),
                ),
              );
              if (deleted == true && mounted) {
                _loadTimeline();
              }
            },
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Column(
                    children: [
                      CircleAvatar(
                        radius: 14,
                        backgroundColor: AppColors.primaryTeal,
                        child: Text(
                          '${index + 1}',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                      const SizedBox(height: 8),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(10),
                        child: SizedBox(
                          width: 68,
                          height: 68,
                          child: File(item.imagePath).existsSync()
                              ? Image.file(File(item.imagePath), fit: BoxFit.cover)
                              : Container(
                                  color: AppColors.primaryContainer,
                                  child: const Icon(
                                    Icons.image_outlined,
                                    color: AppColors.primaryTeal,
                                  ),
                                ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          dateText,
                          style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          '${item.diseaseName} (${item.diseaseCode})',
                          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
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
                                color: AppColors.primaryTeal,
                              ),
                            ),
                          ],
                        ),
                        if (delta != null) ...[
                          const SizedBox(height: 6),
                          Text(
                            'Perubahan skor: ${delta >= 0 ? '+' : ''}${delta.toStringAsFixed(2)}% dari pemeriksaan sebelumnya',
                            style: const TextStyle(
                              fontSize: 12,
                              color: AppColors.textMuted,
                            ),
                          ),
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
