import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/severity.dart';
import '../../../screening/domain/entities/clinical_symptoms_input.dart';
import '../../../screening/presentation/widgets/confidence_comparison_card.dart';
import '../../../screening/presentation/widgets/medical_disclaimer_banner.dart';
import '../../../screening/presentation/widgets/top_predictions_card.dart';
import '../../domain/entities/history_entities.dart';
import '../cubit/history_cubit.dart';
import 'lesion_timeline_page.dart';

/// Offline screening detail view: full photo, CNN/LGBM/Fusion scores, Top-3,
/// clinical symptoms, non-dismissible disclaimer, edit notes, and delete with confirmation.
class HistoryDetailPage extends StatefulWidget {
  const HistoryDetailPage({
    super.key,
    required this.screeningId,
    this.initialDetail,
  });

  final int screeningId;
  final HistoryDetail? initialDetail;

  @override
  State<HistoryDetailPage> createState() => _HistoryDetailPageState();
}

class _HistoryDetailPageState extends State<HistoryDetailPage> {
  final TextEditingController _notesController = TextEditingController();
  HistoryDetail? _detail;
  String? _error;
  bool _loading = true;
  bool _savingNotes = false;

  @override
  void initState() {
    super.initState();
    if (widget.initialDetail != null) {
      _detail = widget.initialDetail;
      _notesController.text = widget.initialDetail!.userNotes ?? '';
      _loading = false;
    } else {
      _loadDetail();
    }
  }

  Future<void> _loadDetail() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    final res = await context.read<HistoryCubit>().loadDetail(widget.screeningId);
    if (!mounted) return;
    res.fold(
      (failure) => setState(() {
        _error = failure.message;
        _loading = false;
      }),
      (detail) {
        _notesController.text = detail.userNotes ?? '';
        setState(() {
          _detail = detail;
          _loading = false;
        });
      },
    );
  }

  @override
  void dispose() {
    _notesController.dispose();
    super.dispose();
  }

  Future<void> _saveNotes() async {
    final d = _detail;
    if (d == null) return;
    setState(() => _savingNotes = true);
    final ok = await context.read<HistoryCubit>().updateNotes(
          screeningId: d.screeningId,
          userNotes: _notesController.text,
        );
    if (!mounted) return;
    setState(() {
      _savingNotes = false;
      if (ok) {
        final trimmed = _notesController.text.trim();
        _detail = d.copyWith(
          userNotes: trimmed.isEmpty ? null : trimmed,
          clearUserNotes: trimmed.isEmpty,
        );
      }
    });
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          ok ? 'Catatan skrining berhasil diperbarui.' : 'Gagal memperbarui catatan.',
        ),
      ),
    );
  }

  Future<void> _confirmAndDelete() async {
    final d = _detail;
    if (d == null) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dlgCtx) => AlertDialog(
        title: const Text('Hapus Riwayat Skrining?'),
        content: const Text(
          'Data skrining, gejala klinis, prediksi Top-3, serta file foto terkait akan dihapus permanen dari perangkat ini.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dlgCtx).pop(false),
            child: const Text('Batal'),
          ),
          FilledButton(
            key: const Key('confirm_delete_history_button'),
            onPressed: () => Navigator.of(dlgCtx).pop(true),
            style: FilledButton.styleFrom(backgroundColor: AppColors.riskHighText),
            child: const Text('Hapus'),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      final ok = await context.read<HistoryCubit>().deleteScreening(
            userId: d.userId,
            screeningId: d.screeningId,
          );
      if (ok && mounted) {
        Navigator.of(context).pop(true);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final d = _detail;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Detail Riwayat Skrining'),
        actions: [
          if (d != null)
            IconButton(
              key: const Key('delete_history_icon_button'),
              tooltip: 'Hapus Riwayat',
              onPressed: _confirmAndDelete,
              icon: const Icon(Icons.delete_outline_rounded, color: AppColors.riskHighText),
            ),
        ],
      ),
      body: _buildBody(d),
    );
  }

  Widget _buildBody(HistoryDetail? d) {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null || d == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(_error ?? 'Detail skrining tidak tersedia.'),
        ),
      );
    }

    final severity = SeverityLevel.fromCode(d.severityLevel);
    final dateText = DateFormat('dd MMM yyyy, HH:mm').format(d.createdAt);
    final s = d.symptoms;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppDimens.screenPadding),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // 1. Full Photo
          ClipRRect(
            borderRadius: BorderRadius.circular(AppDimens.radiusCard),
            child: SizedBox(
              height: 220,
              child: File(d.imagePath).existsSync()
                  ? Image.file(File(d.imagePath), fit: BoxFit.cover)
                  : Container(
                      color: AppColors.primaryContainer,
                      child: const Center(
                        child: Icon(
                          Icons.image_not_supported_outlined,
                          size: 48,
                          color: AppColors.primaryTeal,
                        ),
                      ),
                    ),
            ),
          ),
          const SizedBox(height: 14),

          // 2. Primary Summary Card
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      SeverityBadge(severity: severity),
                      const Spacer(),
                      Text(
                        dateText,
                        style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text(
                    '${d.diseaseName} (${d.diseaseCode})',
                    style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17.5),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Skor Gabungan: ${d.finalConfidence.toStringAsFixed(2)}%',
                    style: const TextStyle(
                      fontWeight: FontWeight.w800,
                      fontSize: 18,
                      color: AppColors.primaryTeal,
                    ),
                  ),
                  if (d.lesionGroupId != null && d.lesionGroupId!.isNotEmpty) ...[
                    const SizedBox(height: 10),
                    OutlinedButton.icon(
                      onPressed: () {
                        Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => LesionTimelinePage(
                              userId: d.userId,
                              lesionGroupId: d.lesionGroupId!,
                            ),
                          ),
                        );
                      },
                      icon: const Icon(Icons.timeline_rounded, size: 18),
                      label: const Text('Lihat Linimasa Kelompok Lesi Ini'),
                    ),
                  ],
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),

          // 3. Mandatory Non-Dismissible Disclaimer Banner (G-06)
          MedicalDisclaimerBanner(disclaimerText: d.medicalDisclaimer),
          const SizedBox(height: 14),

          // 4. CNN vs LightGBM Confidence Comparison
          ConfidenceComparisonCard(
            cnnConfidence: d.cnnConfidence,
            lgbmConfidence: d.lgbmConfidence,
          ),
          const SizedBox(height: 14),

          // 5. Top-3 Predictions
          if (d.topPredictions.isNotEmpty) ...[
            TopPredictionsCard(predictions: d.topPredictions),
            const SizedBox(height: 14),
          ],

          // 6. Clinical Symptoms Summary
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Ringkasan Gejala Klinis Tercatat',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                  ),
                  const SizedBox(height: 10),
                  _InfoRow(
                    label: 'Usia / Gender saat skrining',
                    value: '${s.age} tahun • ${s.gender == 'L' ? 'Laki-laki' : 'Perempuan'}',
                  ),
                  _InfoRow(
                    label: 'Lokasi tubuh',
                    value: BodyLocationInfo.labelFor(s.bodyLocation),
                  ),
                  if (s.durationDays != null)
                    _InfoRow(label: 'Durasi keluhan', value: '${s.durationDays} hari'),
                  const Divider(height: 18),
                  Wrap(
                    spacing: 8,
                    runSpacing: 6,
                    children: [
                      _SymptomChip(label: 'Gatal', active: s.isItching),
                      _SymptomChip(label: 'Nyeri', active: s.isPainful),
                      _SymptomChip(label: 'Membesar', active: s.isGrowing),
                      _SymptomChip(label: 'Berdarah', active: s.isBleeding),
                      _SymptomChip(label: 'Berubah', active: s.isChanged),
                      _SymptomChip(label: 'Menonjol', active: s.isElevated),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),

          // 7. Description & Recommendation
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Deskripsi & Saran Awal',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                  ),
                  const SizedBox(height: 8),
                  Text(d.description, style: const TextStyle(height: 1.45)),
                  const Divider(height: 20),
                  Text(
                    d.initialRecommendation,
                    style: const TextStyle(fontWeight: FontWeight.w600, height: 1.45),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),

          // 8. Edit & Save User Notes
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Text(
                    'Catatan Pribadi',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                  ),
                  const SizedBox(height: 8),
                  TextField(
                    key: const Key('history_detail_notes_field'),
                    controller: _notesController,
                    maxLines: 3,
                    decoration: const InputDecoration(
                      hintText: 'Tambahkan catatan perkembangan lesi...',
                    ),
                  ),
                  const SizedBox(height: 10),
                  Align(
                    alignment: Alignment.centerRight,
                    child: FilledButton.icon(
                      key: const Key('history_detail_save_notes_button'),
                      onPressed: _savingNotes ? null : _saveNotes,
                      icon: const Icon(Icons.save_outlined, size: 18),
                      label: Text(_savingNotes ? 'Menyimpan...' : 'Simpan Catatan'),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  const _InfoRow({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(color: AppColors.textMuted, fontSize: 13)),
          Text(value, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
        ],
      ),
    );
  }
}

class _SymptomChip extends StatelessWidget {
  const _SymptomChip({required this.label, required this.active});

  final String label;
  final bool active;

  @override
  Widget build(BuildContext context) {
    return Chip(
      label: Text(
        '$label: ${active ? 'Ya' : 'Tidak'}',
        style: TextStyle(
          fontSize: 12,
          fontWeight: FontWeight.w600,
          color: active ? AppColors.primaryTeal : AppColors.textMuted,
        ),
      ),
      backgroundColor: active
          ? AppColors.primaryContainer.withValues(alpha: 0.7)
          : AppColors.scaffoldBg,
    );
  }
}
