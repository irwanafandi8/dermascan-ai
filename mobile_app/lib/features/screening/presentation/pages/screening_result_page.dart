import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/severity.dart';
import '../../domain/entities/screening_result.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
import '../bloc/screening_state.dart';
import '../widgets/confidence_comparison_card.dart';
import '../widgets/medical_disclaimer_banner.dart';
import '../widgets/top_predictions_card.dart';

/// Screen 6: Multimodal screening result, CNN vs LightGBM bars, Top-3, advice,
/// non-dismissible medical disclaimer, and personal notes (FR-05, G-06).
class ScreeningResultPage extends StatefulWidget {
  const ScreeningResultPage({
    super.key,
    this.initialResult,
    this.onOpenHistoryTab,
  });

  final ScreeningResult? initialResult;
  final VoidCallback? onOpenHistoryTab;

  @override
  State<ScreeningResultPage> createState() => _ScreeningResultPageState();
}

class _ScreeningResultPageState extends State<ScreeningResultPage> {
  late final TextEditingController _notesController;

  @override
  void initState() {
    super.initState();
    final blocState = context.read<ScreeningBloc>().state;
    final currentNotes = blocState is ScreeningSuccessState
        ? blocState.result.userNotes
        : widget.initialResult?.userNotes;
    _notesController = TextEditingController(text: currentNotes ?? '');
  }

  @override
  void dispose() {
    _notesController.dispose();
    super.dispose();
  }

  void _saveNotes() {
    context.read<ScreeningBloc>().add(
          ScreeningResultNotesUpdatedEvent(_notesController.text),
        );
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Catatan skrining berhasil disimpan.')),
    );
  }

  void _finishToHome() {
    context.read<ScreeningBloc>().add(const ResetScreeningEvent());
    Navigator.of(context).popUntil((route) => route.isFirst);
  }

  void _finishAndOpenHistory() {
    context.read<ScreeningBloc>().add(const ResetScreeningEvent());
    Navigator.of(context).popUntil((route) => route.isFirst);
    widget.onOpenHistoryTab?.call();
  }

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ScreeningBloc, ScreeningState>(
      builder: (context, state) {
        final result = state is ScreeningSuccessState ? state.result : widget.initialResult;
        if (result == null) {
          return Scaffold(
            appBar: AppBar(title: const Text('Hasil Skrining')),
            body: const Center(child: Text('Data hasil skrining tidak ditemukan.')),
          );
        }

        final primary = result.primaryPrediction;
        final severity = SeverityLevel.fromCode(primary.severityLevel);

        return Scaffold(
          appBar: AppBar(
            automaticallyImplyLeading: false,
            title: const Text('Hasil Skrining Awal'),
          ),
          body: SingleChildScrollView(
            padding: const EdgeInsets.all(AppDimens.screenPadding),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // 1. Primary prediction summary card
                Card(
                  key: const Key('primary_result_card'),
                  child: Padding(
                    padding: const EdgeInsets.all(18),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            SeverityBadge(severity: severity),
                            const Spacer(),
                            Text(
                              '${result.inferenceTimeMs} ms',
                              style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
                            ),
                          ],
                        ),
                        const SizedBox(height: 14),
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.center,
                          children: [
                            ClipRRect(
                              borderRadius: BorderRadius.circular(12),
                              child: SizedBox(
                                width: 72,
                                height: 72,
                                child: File(result.savedImagePath).existsSync()
                                    ? Image.file(File(result.savedImagePath), fit: BoxFit.cover)
                                    : Container(
                                        color: AppColors.primaryContainer,
                                        child: const Icon(
                                          Icons.image_outlined,
                                          color: AppColors.primaryTeal,
                                        ),
                                      ),
                              ),
                            ),
                            const SizedBox(width: 14),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  const Text(
                                    'Kemungkinan Utama',
                                    style: TextStyle(color: AppColors.textMuted, fontSize: 12.5),
                                  ),
                                  const SizedBox(height: 2),
                                  Text(
                                    '${primary.diseaseName} (${primary.diseaseCode})',
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 17,
                                    ),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(
                                    'Skor Gabungan: ${primary.finalConfidence.toStringAsFixed(2)}%',
                                    key: const Key('final_confidence_text'),
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w800,
                                      fontSize: 18,
                                      color: AppColors.primaryTeal,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 14),

                // 2. Non-dismissible Medical Disclaimer Banner (always visible, G-06)
                MedicalDisclaimerBanner(disclaimerText: result.medicalDisclaimer),
                const SizedBox(height: 14),

                // 3. CNN vs LightGBM Confidence Comparison
                ConfidenceComparisonCard(
                  cnnConfidence: primary.cnnConfidence,
                  lgbmConfidence: primary.lgbmConfidence,
                  fusionWeights: result.fusionWeights,
                ),
                const SizedBox(height: 14),

                // 4. Top-3 Differential List
                TopPredictionsCard(predictions: result.topPredictions),
                const SizedBox(height: 14),

                // 5. Description & Initial Recommendation Card
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Penjelasan & Saran Tindakan Awal',
                          style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          primary.description,
                          style: const TextStyle(height: 1.45),
                        ),
                        const Divider(height: 22),
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Icon(
                              Icons.medical_services_outlined,
                              color: AppColors.primaryTeal,
                              size: 20,
                            ),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                primary.initialRecommendation,
                                style: const TextStyle(
                                  fontWeight: FontWeight.w600,
                                  height: 1.45,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 14),

                // 6. Personal Notes (user_notes)
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        const Text(
                          'Catatan Pribadi (Opsional)',
                          style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                        ),
                        const SizedBox(height: 8),
                        TextField(
                          key: const Key('user_notes_field'),
                          controller: _notesController,
                          maxLines: 2,
                          decoration: const InputDecoration(
                            hintText: 'Contoh: Muncul setelah terpapar matahari di pantai...',
                          ),
                        ),
                        const SizedBox(height: 10),
                        Align(
                          alignment: Alignment.centerRight,
                          child: OutlinedButton.icon(
                            key: const Key('save_notes_button'),
                            onPressed: _saveNotes,
                            icon: const Icon(Icons.save_outlined, size: 18),
                            label: const Text('Simpan Catatan'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 20),

                // 7. Bottom CTAs
                if (widget.onOpenHistoryTab != null) ...[
                  OutlinedButton.icon(
                    onPressed: _finishAndOpenHistory,
                    icon: const Icon(Icons.history_rounded),
                    label: const Text('Lihat Riwayat Skrining'),
                  ),
                  const SizedBox(height: 10),
                ],
                FilledButton(
                  key: const Key('finish_screening_button'),
                  onPressed: _finishToHome,
                  child: const Text('Selesai & Kembali ke Beranda'),
                ),
                const SizedBox(height: 12),
              ],
            ),
          ),
        );
      },
    );
  }
}
