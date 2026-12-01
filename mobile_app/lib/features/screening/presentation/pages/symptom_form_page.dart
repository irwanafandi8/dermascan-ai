import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../injection_container.dart';
import '../../../profile/presentation/cubit/profile_cubit.dart';
import '../../../profile/presentation/cubit/profile_state.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../../domain/entities/screening_result.dart';
import '../../domain/usecases/screening_usecases.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
import '../bloc/screening_state.dart';
import 'screening_loading_page.dart';

/// Screen 4: Clinical symptoms form (14 body locations, 6 toggles, lesion tracking, duration).
class SymptomFormPage extends StatefulWidget {
  const SymptomFormPage({
    super.key,
    this.onOpenHistoryTab,
    this.getLesionGroups,
  });

  final VoidCallback? onOpenHistoryTab;
  final GetLesionGroupsUseCase? getLesionGroups;

  @override
  State<SymptomFormPage> createState() => _SymptomFormPageState();
}

class _SymptomFormPageState extends State<SymptomFormPage> {
  final TextEditingController _durationController = TextEditingController();
  List<LesionGroupSummary> _lesionGroups = const [];
  bool _loadingGroups = false;

  @override
  void initState() {
    super.initState();
    final currentDraft = context.read<ScreeningBloc>().state.draft;
    if (currentDraft.durationDays != null) {
      _durationController.text = currentDraft.durationDays.toString();
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _syncActiveProfileAndLoadGroups();
    });
  }

  Future<void> _syncActiveProfileAndLoadGroups() async {
    final profileState = context.read<ProfileCubit>().state;
    if (profileState is! ProfileLoaded) return;

    final active = profileState.activeProfile;
    context.read<ScreeningBloc>().add(
          SymptomUpdatedEvent(
            userId: active.userId,
            age: active.age,
            gender: active.gender,
          ),
        );

    if (active.userId != null) {
      setState(() => _loadingGroups = true);
      final useCase = widget.getLesionGroups ??
          (sl.isRegistered<GetLesionGroupsUseCase>() ? sl<GetLesionGroupsUseCase>() : null);
      if (useCase != null) {
        final res = await useCase(active.userId!);
        if (mounted) {
          setState(() {
            _lesionGroups = res.valueOrNull ?? const [];
            _loadingGroups = false;
          });
        }
      } else if (mounted) {
        setState(() => _loadingGroups = false);
      }
    }
  }

  @override
  void dispose() {
    _durationController.dispose();
    super.dispose();
  }

  void _onSubmitPressed(ScreeningDraft draft) {
    final profileState = context.read<ProfileCubit>().state;
    final active = profileState is ProfileLoaded ? profileState.activeProfile : null;

    final merged = draft.copyWith(
      userId: active?.userId ?? draft.userId,
      age: active?.age ?? draft.age,
      gender: active?.gender ?? draft.gender,
    );
    final err = merged.validationError;
    if (err != null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(err)),
      );
      return;
    }

    context.read<ScreeningBloc>().add(
          SubmitScreeningEvent(
            userId: merged.userId,
            age: merged.age,
            gender: merged.gender,
          ),
        );

    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => ScreeningLoadingPage(onOpenHistoryTab: widget.onOpenHistoryTab),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Formulir Gejala Klinis')),
      body: BlocBuilder<ScreeningBloc, ScreeningState>(
        builder: (context, state) {
          final draft = state.draft;
          return Column(
            children: [
              Expanded(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(AppDimens.screenPadding),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      _PhotoSummaryCard(
                        imagePath: draft.imagePath,
                        onChangePhoto: () => Navigator.of(context).pop(),
                      ),
                      const SizedBox(height: 16),
                      _ActiveProfileInfoBanner(),
                      const SizedBox(height: 16),
                      _buildTrackingModeSection(context, draft),
                      const SizedBox(height: 20),
                      const Text(
                        'Lokasi Lesi pada Tubuh (Wajib)',
                        style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                      ),
                      const SizedBox(height: 8),
                      Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: [
                          for (final entry in BodyLocationInfo.labels.entries)
                            ChoiceChip(
                              label: Text(entry.value),
                              selected: draft.bodyLocation == entry.key,
                              onSelected: (_) {
                                context.read<ScreeningBloc>().add(
                                      SymptomUpdatedEvent(bodyLocation: entry.key),
                                    );
                              },
                            ),
                        ],
                      ),
                      const SizedBox(height: 20),
                      const Text(
                        'Gejala yang Dirasakan (Wajib Dijawab)',
                        style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                      ),
                      const SizedBox(height: 4),
                      const Text(
                        'Pilih Ya atau Tidak sesuai kondisi area kulit saat ini.',
                        style: TextStyle(color: AppColors.textMuted, fontSize: 12.5),
                      ),
                      const SizedBox(height: 10),
                      for (final key in SymptomKeys.all) ...[
                        _SymptomToggleTile(
                          symptomKey: key,
                          label: SymptomKeys.labels[key] ?? key,
                          value: draft.symptoms[key] ?? false,
                          onChanged: (val) {
                            context.read<ScreeningBloc>().add(
                                  SymptomUpdatedEvent(
                                    symptomKey: key,
                                    symptomValue: val,
                                  ),
                                );
                          },
                        ),
                        const SizedBox(height: 8),
                      ],
                      const SizedBox(height: 12),
                      const Text(
                        'Durasi Keluhan (Opsional)',
                        style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                      ),
                      const SizedBox(height: 8),
                      TextField(
                        controller: _durationController,
                        keyboardType: TextInputType.number,
                        inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                        decoration: const InputDecoration(
                          labelText: 'Sudah berapa hari muncul?',
                          hintText: 'Contoh: 14',
                          suffixText: 'hari',
                        ),
                        onChanged: (raw) {
                          final trimmed = raw.trim();
                          if (trimmed.isEmpty) {
                            context.read<ScreeningBloc>().add(
                                  const SymptomUpdatedEvent(clearDurationDays: true),
                                );
                          } else {
                            final parsed = int.tryParse(trimmed);
                            if (parsed != null) {
                              context.read<ScreeningBloc>().add(
                                    SymptomUpdatedEvent(durationDays: parsed),
                                  );
                            }
                          }
                        },
                      ),
                      const SizedBox(height: 20),
                    ],
                  ),
                ),
              ),
              Container(
                decoration: const BoxDecoration(
                  color: AppColors.cardWhite,
                  border: Border(top: BorderSide(color: AppColors.borderSubtle)),
                ),
                padding: const EdgeInsets.all(AppDimens.screenPadding),
                child: SafeArea(
                  top: false,
                  child: FilledButton.icon(
                    key: const Key('submit_screening_button'),
                    onPressed: () => _onSubmitPressed(draft),
                    icon: const Icon(Icons.analytics_outlined),
                    label: const Text('Analisis Sekarang'),
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  Widget _buildTrackingModeSection(BuildContext context, ScreeningDraft draft) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              'Mode Pemantauan Lesi',
              style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
            ),
            const SizedBox(height: 10),
            SegmentedButton<bool>(
              segments: const [
                ButtonSegment(value: false, label: Text('Skrining Baru')),
                ButtonSegment(value: true, label: Text('Pantau Lesi Lama')),
              ],
              selected: {draft.isFollowUpMode},
              onSelectionChanged: (sel) {
                final followUp = sel.first;
                context.read<ScreeningBloc>().add(
                      LesionGroupSelectedEvent(
                        isFollowUpMode: followUp,
                        lesionGroupId: followUp && _lesionGroups.isNotEmpty
                            ? _lesionGroups.first.lesionGroupId
                            : null,
                      ),
                    );
              },
            ),
            if (draft.isFollowUpMode) ...[
              const SizedBox(height: 12),
              if (_loadingGroups)
                const Center(child: LinearProgressIndicator())
              else if (_lesionGroups.isEmpty)
                const Text(
                  'Belum ada riwayat kelompok lesi sebelumnya. Gunakan mode "Skrining Baru" terlebih dahulu.',
                  style: TextStyle(color: AppColors.riskMedText, fontSize: 12.5),
                )
              else
                DropdownButtonFormField<String>(
                  initialValue: _lesionGroups.any((g) => g.lesionGroupId == draft.lesionGroupId)
                      ? draft.lesionGroupId
                      : _lesionGroups.first.lesionGroupId,
                  decoration: const InputDecoration(
                    labelText: 'Pilih Kelompok Lesi',
                  ),
                  items: [
                    for (final g in _lesionGroups)
                      DropdownMenuItem(
                        value: g.lesionGroupId,
                        child: Text(
                          '${BodyLocationInfo.labelFor(g.latestBodyLocation ?? '-')} • '
                          '${g.latestDiseaseName ?? 'Lesi'} (${g.screeningCount}x)',
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                  ],
                  onChanged: (val) {
                    context.read<ScreeningBloc>().add(
                          LesionGroupSelectedEvent(
                            isFollowUpMode: true,
                            lesionGroupId: val,
                          ),
                        );
                  },
                ),
            ],
          ],
        ),
      ),
    );
  }
}

class _PhotoSummaryCard extends StatelessWidget {
  const _PhotoSummaryCard({
    required this.imagePath,
    required this.onChangePhoto,
  });

  final String? imagePath;
  final VoidCallback onChangePhoto;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          children: [
            ClipRRect(
              borderRadius: BorderRadius.circular(10),
              child: SizedBox(
                width: 68,
                height: 68,
                child: imagePath != null && File(imagePath!).existsSync()
                    ? Image.file(File(imagePath!), fit: BoxFit.cover)
                    : Container(
                        color: AppColors.primaryContainer,
                        child: const Icon(Icons.image_outlined, color: AppColors.primaryTeal),
                      ),
              ),
            ),
            const SizedBox(width: 12),
            const Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Foto Lesi Terpilih',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                  ),
                  SizedBox(height: 4),
                  Text(
                    'Pastikan area kulit terlihat jelas dan fokus.',
                    style: TextStyle(color: AppColors.textMuted, fontSize: 12),
                  ),
                ],
              ),
            ),
            TextButton(
              onPressed: onChangePhoto,
              child: const Text('Ganti'),
            ),
          ],
        ),
      ),
    );
  }
}

class _ActiveProfileInfoBanner extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProfileCubit, ProfileState>(
      builder: (context, state) {
        if (state is! ProfileLoaded) return const SizedBox.shrink();
        final p = state.activeProfile;
        final genderLabel = p.gender == 'L' ? 'Laki-laki' : 'Perempuan';
        return Container(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
          decoration: BoxDecoration(
            color: AppColors.primaryContainer.withValues(alpha: 0.55),
            borderRadius: BorderRadius.circular(AppDimens.radiusButton),
          ),
          child: Row(
            children: [
              const Icon(Icons.person_pin_outlined, color: AppColors.primaryTeal, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Profil: ${p.fullName} ($genderLabel, ${p.age} tahun — terisi otomatis)',
                  style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _SymptomToggleTile extends StatelessWidget {
  const _SymptomToggleTile({
    required this.symptomKey,
    required this.label,
    required this.value,
    required this.onChanged,
  });

  final String symptomKey;
  final String label;
  final bool value;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        child: Row(
          children: [
            Expanded(
              child: Text(
                label,
                style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
              ),
            ),
            SegmentedButton<bool>(
              key: Key('symptom_toggle_$symptomKey'),
              segments: const [
                ButtonSegment(value: false, label: Text('Tidak')),
                ButtonSegment(value: true, label: Text('Ya')),
              ],
              selected: {value},
              onSelectionChanged: (sel) => onChanged(sel.first),
            ),
          ],
        ),
      ),
    );
  }
}
