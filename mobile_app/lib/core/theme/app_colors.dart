import 'package:flutter/material.dart';

/// Design tokens for the "Clinical Minimalist" system (DESIGN.md section 4).
class AppColors {
  const AppColors._();

  static const Color primaryTeal = Color(0xFF0D9488);
  static const Color primaryContainer = Color(0xFFCCFBF1);
  static const Color scaffoldBg = Color(0xFFF8FAFC);
  static const Color cardWhite = Color(0xFFFFFFFF);
  static const Color textDark = Color(0xFF0F172A);
  static const Color textMuted = Color(0xFF475569);
  static const Color borderSubtle = Color(0xFFE2E8F0);

  static const Color riskLowText = Color(0xFF15803D);
  static const Color riskLowBg = Color(0xFFDCFCE7);
  static const Color riskMedText = Color(0xFFB45309);
  static const Color riskMedBg = Color(0xFFFEF3C7);
  static const Color riskHighText = Color(0xFFB91C1C);
  static const Color riskHighBg = Color(0xFFFEE2E2);
}

/// Layout tokens (DESIGN.md section 4).
class AppDimens {
  const AppDimens._();

  static const double radiusCard = 16;
  static const double radiusButton = 12;
  static const double radiusChip = 10;
  static const double screenPadding = 16;
  static const double ctaHeight = 52;
}
