import 'package:flutter/material.dart';

import '../../../../core/theme/app_colors.dart';
import '../../domain/entities/screening_result.dart';

/// Displays side-by-side confidence progress bars for CNN (Visual) vs LightGBM (Gejala).
class ConfidenceComparisonCard extends StatelessWidget {
  const ConfidenceComparisonCard({
    super.key,
    required this.cnnConfidence,
    required this.lgbmConfidence,
    this.fusionWeights,
  });

  final double cnnConfidence;
  final double lgbmConfidence;
  final FusionWeights? fusionWeights;

  @override
  Widget build(BuildContext context) {
    final cnnWeightPct = fusionWeights != null
        ? ' (bobot ${(fusionWeights!.cnn * 100).round()}%)'
        : '';
    final lgbmWeightPct = fusionWeights != null
        ? ' (bobot ${(fusionWeights!.lgbm * 100).round()}%)'
        : '';

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Kontribusi Model Multimodal',
              style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
            ),
            const SizedBox(height: 4),
            const Text(
              'Skor keyakinan masing-masing model terhadap prediksi utama:',
              style: TextStyle(color: AppColors.textMuted, fontSize: 12.5),
            ),
            const SizedBox(height: 14),
            _ScoreBarRow(
              barKey: const Key('cnn_confidence_bar'),
              label: 'Analisis Visual Citra (CNN)$cnnWeightPct',
              percent: cnnConfidence,
              color: AppColors.primaryTeal,
            ),
            const SizedBox(height: 12),
            _ScoreBarRow(
              barKey: const Key('lgbm_confidence_bar'),
              label: 'Analisis Gejala Klinis (LightGBM)$lgbmWeightPct',
              percent: lgbmConfidence,
              color: const Color(0xFF0284C7),
            ),
          ],
        ),
      ),
    );
  }
}

class _ScoreBarRow extends StatelessWidget {
  const _ScoreBarRow({
    required this.barKey,
    required this.label,
    required this.percent,
    required this.color,
  });

  final Key barKey;
  final String label;
  final double percent;
  final Color color;

  @override
  Widget build(BuildContext context) {
    final clamped = (percent.clamp(0.0, 100.0)) / 100.0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Expanded(
              child: Text(
                label,
                style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
              ),
            ),
            Text(
              '${percent.toStringAsFixed(2)}%',
              style: TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w700,
                color: color,
              ),
            ),
          ],
        ),
        const SizedBox(height: 6),
        ClipRRect(
          borderRadius: BorderRadius.circular(6),
          child: LinearProgressIndicator(
            key: barKey,
            value: clamped,
            minHeight: 8,
            backgroundColor: AppColors.borderSubtle,
            valueColor: AlwaysStoppedAnimation<Color>(color),
          ),
        ),
      ],
    );
  }
}
