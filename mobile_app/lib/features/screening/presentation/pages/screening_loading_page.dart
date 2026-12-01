import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
import '../bloc/screening_state.dart';
import '../widgets/screening_error_dialog.dart';
import 'screening_result_page.dart';

/// Screen 5: Stepped analysis loading view + non-destructive error recovery (FR-04, FR-07).
class ScreeningLoadingPage extends StatefulWidget {
  const ScreeningLoadingPage({
    super.key,
    this.onOpenHistoryTab,
    this.showDialogOnError = true,
  });

  final VoidCallback? onOpenHistoryTab;
  final bool showDialogOnError;

  @override
  State<ScreeningLoadingPage> createState() => _ScreeningLoadingPageState();
}

class _ScreeningLoadingPageState extends State<ScreeningLoadingPage> {
  static const List<String> _steps = [
    'Memvalidasi kualitas citra & kelengkapan gejala...',
    'Menganalisis pola visual (CNN) & gejala klinis (LightGBM)...',
    'Menggabungkan skor multimodal Late Fusion...',
  ];

  Timer? _stepTimer;
  int _stepIndex = 0;

  @override
  void initState() {
    super.initState();
    _stepTimer = Timer.periodic(const Duration(milliseconds: 900), (_) {
      if (!mounted) return;
      setState(() => _stepIndex = (_stepIndex + 1) % _steps.length);
    });
  }

  @override
  void dispose() {
    _stepTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: context.watch<ScreeningBloc>().state is! ScreeningLoadingState,
      child: Scaffold(
        appBar: AppBar(
          automaticallyImplyLeading: false,
          title: const Text('Menganalisis Skrining'),
        ),
        body: BlocConsumer<ScreeningBloc, ScreeningState>(
          listener: (context, state) {
            if (state is ScreeningSuccessState) {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute<void>(
                  builder: (_) => ScreeningResultPage(
                    onOpenHistoryTab: widget.onOpenHistoryTab,
                  ),
                ),
              );
            } else if (state is ScreeningFailureState && widget.showDialogOnError) {
              showScreeningErrorDialog(
                context: context,
                message: state.failure.message,
                onRetry: () => context.read<ScreeningBloc>().add(const RetryScreeningEvent()),
                onBackToForm: () {
                  if (Navigator.of(context).canPop()) {
                    Navigator.of(context).pop();
                  }
                },
              );
            }
          },
          builder: (context, state) {
            final imagePath = state.draft.imagePath;
            if (state is ScreeningFailureState) {
              return Center(
                child: Padding(
                  padding: const EdgeInsets.all(24),
                  child: Card(
                    key: const Key('screening_failure_card'),
                    child: Padding(
                      padding: const EdgeInsets.all(20),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(
                            Icons.error_outline_rounded,
                            size: 48,
                            color: AppColors.riskHighText,
                          ),
                          const SizedBox(height: 12),
                          const Text(
                            'Analisis Belum Berhasil',
                            style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            state.failure.message,
                            textAlign: TextAlign.center,
                            style: const TextStyle(color: AppColors.textMuted, height: 1.4),
                          ),
                          const SizedBox(height: 8),
                          const Text(
                            'Foto dan seluruh isian gejala Anda tetap tersimpan.',
                            textAlign: TextAlign.center,
                            style: TextStyle(fontSize: 12.5, color: AppColors.textMuted),
                          ),
                          const SizedBox(height: 18),
                          FilledButton.icon(
                            key: const Key('inline_retry_screening_button'),
                            onPressed: () => context
                                .read<ScreeningBloc>()
                                .add(const RetryScreeningEvent()),
                            icon: const Icon(Icons.refresh_rounded),
                            label: const Text('Coba Lagi'),
                          ),
                          const SizedBox(height: 8),
                          TextButton(
                            onPressed: () {
                              if (Navigator.of(context).canPop()) {
                                Navigator.of(context).pop();
                              }
                            },
                            child: const Text('Kembali ke Formulir'),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              );
            }

            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    ClipRRect(
                      borderRadius: BorderRadius.circular(20),
                      child: SizedBox(
                        width: 160,
                        height: 160,
                        child: imagePath != null && File(imagePath).existsSync()
                            ? Image.file(File(imagePath), fit: BoxFit.cover)
                            : Container(
                                color: AppColors.primaryContainer,
                                child: const Icon(
                                  Icons.biotech_outlined,
                                  size: 64,
                                  color: AppColors.primaryTeal,
                                ),
                              ),
                      ),
                    ),
                    const SizedBox(height: 24),
                    const CircularProgressIndicator(color: AppColors.primaryTeal),
                    const SizedBox(height: 18),
                    Text(
                      _steps[_stepIndex],
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                        fontWeight: FontWeight.w600,
                        fontSize: 14.5,
                      ),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Mohon tunggu beberapa detik...',
                      style: TextStyle(color: AppColors.textMuted, fontSize: 12.5),
                    ),
                  ],
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}
