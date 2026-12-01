import 'package:flutter/material.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/severity.dart';
import '../../domain/entities/screening_result.dart';

/// Displays the ranked Top-3 differential predictions from Late Fusion.
class TopPredictionsCard extends StatelessWidget {
  const TopPredictionsCard({
    super.key,
    required this.predictions,
  });

  final List<TopPrediction> predictions;

  @override
  Widget build(BuildContext context) {
    return Card(
      key: const Key('top_predictions_card'),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              '3 Kemungkinan Teratas (Top-3)',
              style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
            ),
            const SizedBox(height: 12),
            for (var i = 0; i < predictions.length; i++) ...[
              if (i > 0) const Divider(height: 18),
              _PredictionRow(prediction: predictions[i]),
            ],
          ],
        ),
      ),
    );
  }
}

class _PredictionRow extends StatelessWidget {
  const _PredictionRow({required this.prediction});

  final TopPrediction prediction;

  @override
  Widget build(BuildContext context) {
    final severity = SeverityLevel.fromCode(prediction.severityLevel);
    return Row(
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        CircleAvatar(
          radius: 14,
          backgroundColor: AppColors.primaryContainer,
          child: Text(
            '${prediction.rankOrder}',
            style: const TextStyle(
              color: AppColors.primaryTeal,
              fontWeight: FontWeight.w700,
              fontSize: 12.5,
            ),
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '${prediction.diseaseName} (${prediction.diseaseCode})',
                style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
              ),
              const SizedBox(height: 4),
              Row(
                children: [
                  SeverityBadge(severity: severity),
                  const SizedBox(width: 8),
                  Flexible(
                    child: Text(
                      'Visual ${prediction.cnnProb.toStringAsFixed(1)}% • Gejala ${prediction.lgbmProb.toStringAsFixed(1)}%',
                      style: const TextStyle(color: AppColors.textMuted, fontSize: 11.5),
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(width: 8),
        Text(
          '${prediction.fusionProb.toStringAsFixed(2)}%',
          style: const TextStyle(
            fontWeight: FontWeight.w700,
            fontSize: 14.5,
            color: AppColors.textDark,
          ),
        ),
      ],
    );
  }
}
