import 'package:flutter/material.dart';

import 'app_colors.dart';

/// Risk triage level (PRD section 7): TINGGI = MEL/BCC/SCC, SEDANG = ACK, RENDAH = SEK/NEV.
enum SeverityLevel {
  rendah('RENDAH', 'Risiko Rendah', AppColors.riskLowText, AppColors.riskLowBg, Icons.check_circle_outline),
  sedang('SEDANG', 'Risiko Sedang', AppColors.riskMedText, AppColors.riskMedBg, Icons.info_outline),
  tinggi('TINGGI', 'Risiko Tinggi', AppColors.riskHighText, AppColors.riskHighBg, Icons.warning_amber_rounded);

  const SeverityLevel(this.code, this.label, this.textColor, this.backgroundColor, this.icon);

  /// Value used by the API and the database (`severity_level`).
  final String code;

  /// Indonesian label shown in the UI.
  final String label;
  final Color textColor;
  final Color backgroundColor;
  final IconData icon;

  /// Parses an API/DB severity code. Throws [ArgumentError] on unknown values.
  static SeverityLevel fromCode(String code) {
    for (final level in SeverityLevel.values) {
      if (level.code == code) return level;
    }
    throw ArgumentError.value(code, 'code', 'Unknown severity level');
  }
}

/// Severity badge: always text + colour (never colour alone, DESIGN.md section 4).
class SeverityBadge extends StatelessWidget {
  const SeverityBadge({super.key, required this.severity});

  final SeverityLevel severity;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: severity.label,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
        decoration: BoxDecoration(
          color: severity.backgroundColor,
          borderRadius: BorderRadius.circular(AppDimens.radiusChip),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(severity.icon, size: 16, color: severity.textColor),
            const SizedBox(width: 4),
            Text(
              severity.label,
              style: TextStyle(
                color: severity.textColor,
                fontWeight: FontWeight.w700,
                fontSize: 12,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
