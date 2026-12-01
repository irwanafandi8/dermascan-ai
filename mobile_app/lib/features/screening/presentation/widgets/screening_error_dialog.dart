import 'package:flutter/material.dart';

import '../../../../core/theme/app_colors.dart';

/// Shows a friendly recovery dialog when screening submission fails (FR-07).
Future<void> showScreeningErrorDialog({
  required BuildContext context,
  required String message,
  required VoidCallback onRetry,
  required VoidCallback onBackToForm,
}) {
  return showDialog<void>(
    context: context,
    barrierDismissible: false,
    builder: (dialogCtx) {
      return AlertDialog(
        key: const Key('screening_error_dialog'),
        icon: const Icon(
          Icons.wifi_off_rounded,
          color: AppColors.riskHighText,
          size: 36,
        ),
        title: const Text('Analisis Belum Berhasil'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              message,
              textAlign: TextAlign.center,
              style: const TextStyle(height: 1.4),
            ),
            const SizedBox(height: 10),
            const Text(
              'Foto dan isian gejala Anda tetap tersimpan aman.',
              textAlign: TextAlign.center,
              style: TextStyle(color: AppColors.textMuted, fontSize: 12.5),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.of(dialogCtx).pop();
              onBackToForm();
            },
            child: const Text('Kembali ke Formulir'),
          ),
          FilledButton.icon(
            key: const Key('retry_screening_button'),
            onPressed: () {
              Navigator.of(dialogCtx).pop();
              onRetry();
            },
            icon: const Icon(Icons.refresh_rounded, size: 18),
            label: const Text('Coba Lagi'),
          ),
        ],
      );
    },
  );
}
