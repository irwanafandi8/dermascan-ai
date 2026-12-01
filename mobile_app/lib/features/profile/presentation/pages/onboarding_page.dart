import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/theme/app_colors.dart';
import '../cubit/profile_cubit.dart';
import '../cubit/profile_state.dart';

/// Onboarding & initial profile setup shown when `users` table is empty (DESIGN.md section 6.1).
class OnboardingPage extends StatefulWidget {
  const OnboardingPage({super.key, this.onProfileCreated});

  final VoidCallback? onProfileCreated;

  @override
  State<OnboardingPage> createState() => _OnboardingPageState();
}

class _OnboardingPageState extends State<OnboardingPage> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();
  String _gender = 'L';
  DateTime? _birthDate;
  bool _submitting = false;

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  Future<void> _pickBirthDate() async {
    final now = DateTime.now();
    final initial = _birthDate ?? DateTime(now.year - 25, now.month, now.day);
    final picked = await showDatePicker(
      context: context,
      initialDate: initial,
      firstDate: DateTime(now.year - 120),
      lastDate: now,
      helpText: 'Pilih Tanggal Lahir',
    );
    if (picked != null) {
      setState(() => _birthDate = picked);
    }
  }

  Future<void> _submit() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    if (_birthDate == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Tanggal lahir wajib dipilih.')),
      );
      return;
    }

    setState(() => _submitting = true);
    final ok = await context.read<ProfileCubit>().createUserProfile(
          fullName: _nameController.text,
          gender: _gender,
          birthDate: _birthDate!,
        );
    if (!mounted) return;
    setState(() => _submitting = false);

    if (ok) {
      widget.onProfileCreated?.call();
    }
  }

  @override
  Widget build(BuildContext context) {
    final dateText = _birthDate == null
        ? 'Pilih tanggal lahir'
        : DateFormat('dd MMM yyyy').format(_birthDate!);

    return Scaffold(
      body: SafeArea(
        child: BlocListener<ProfileCubit, ProfileState>(
          listener: (context, state) {
            if (state is ProfileError) {
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text(state.message)),
              );
            }
          },
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(AppDimens.screenPadding),
            child: Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          color: AppColors.primaryContainer,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: const Icon(
                          Icons.health_and_safety_outlined,
                          color: AppColors.primaryTeal,
                          size: 28,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Selamat Datang di DermaScan AI',
                              style: Theme.of(context)
                                  .textTheme
                                  .titleLarge
                                  ?.copyWith(fontWeight: FontWeight.w700),
                            ),
                            const SizedBox(height: 2),
                            const Text(
                              'Skrining awal kesehatan kulit berbasis AI',
                              style: TextStyle(color: AppColors.textMuted),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  const Card(
                    child: Padding(
                      padding: EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Cara Kerja & Privasi Lokal',
                            style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                          ),
                          SizedBox(height: 8),
                          Text(
                            '• Foto lesi kulit dan gejala klinis dianalisis oleh AI secara stateless (foto tidak disimpan di server).',
                            style: TextStyle(color: AppColors.textMuted, height: 1.4),
                          ),
                          SizedBox(height: 4),
                          Text(
                            '• Profil dan riwayat skrining tersimpan aman hanya di perangkat Anda (offline-first).',
                            style: TextStyle(color: AppColors.textMuted, height: 1.4),
                          ),
                          SizedBox(height: 8),
                          Text(
                            'Catatan: Hasil aplikasi merupakan skrining awal berbasis AI, bukan diagnosis dokter.',
                            style: TextStyle(
                              color: AppColors.riskMedText,
                              fontWeight: FontWeight.w600,
                              fontSize: 12.5,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  const Text(
                    'Buat Profil Awal',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _nameController,
                    textInputAction: TextInputAction.next,
                    decoration: const InputDecoration(
                      labelText: 'Nama Lengkap',
                      hintText: 'Contoh: Budi Santoso',
                    ),
                    validator: (v) =>
                        (v == null || v.trim().isEmpty) ? 'Nama lengkap wajib diisi' : null,
                  ),
                  const SizedBox(height: 14),
                  const Text(
                    'Jenis Kelamin',
                    style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
                  ),
                  const SizedBox(height: 8),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'L', label: Text('Laki-laki')),
                      ButtonSegment(value: 'P', label: Text('Perempuan')),
                    ],
                    selected: {_gender},
                    onSelectionChanged: (sel) => setState(() => _gender = sel.first),
                  ),
                  const SizedBox(height: 14),
                  const Text(
                    'Tanggal Lahir',
                    style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
                  ),
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed: _pickBirthDate,
                    icon: const Icon(Icons.calendar_today_outlined, size: 18),
                    label: Text(dateText),
                  ),
                  const SizedBox(height: 24),
                  FilledButton(
                    onPressed: _submitting ? null : _submit,
                    child: _submitting
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                          )
                        : const Text('Simpan & Mulai'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
