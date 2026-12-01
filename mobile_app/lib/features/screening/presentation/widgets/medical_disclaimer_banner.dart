import 'package:flutter/material.dart';

import '../../../../core/theme/app_colors.dart';

/// Non-dismissible medical disclaimer banner required on Result & Detail screens (G-06).
class MedicalDisclaimerBanner extends StatelessWidget {
  const MedicalDisclaimerBanner({
    super.key,
    required this.disclaimerText,
  });

  static const String defaultDisclaimer =
      'Hasil ini merupakan skrining awal berbasis AI, bukan diagnosis dokter.';

  final String disclaimerText;

  @override
  Widget build(BuildContext context) {
    final text = disclaimerText.trim().isEmpty ? defaultDisclaimer : disclaimerText;
    return Container(
      key: const Key('medical_disclaimer_banner'),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.riskMedBg,
        borderRadius: BorderRadius.circular(AppDimens.radiusButton),
        border: Border.all(color: AppColors.riskMedText.withValues(alpha: 0.35)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(
            Icons.info_outline_rounded,
            color: AppColors.riskMedText,
            size: 22,
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Pernyataan Medis Penting',
                  style: TextStyle(
                    color: AppColors.riskMedText,
                    fontWeight: FontWeight.w700,
                    fontSize: 13,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  text,
                  style: const TextStyle(
                    color: AppColors.textDark,
                    fontSize: 12.5,
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
