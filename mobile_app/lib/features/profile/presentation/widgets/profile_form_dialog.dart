import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../domain/entities/user_profile.dart';
import '../cubit/profile_cubit.dart';

/// Dialog for creating or editing a local user profile.
class ProfileFormDialog extends StatefulWidget {
  const ProfileFormDialog({super.key, this.existing});

  final UserProfile? existing;

  static Future<void> show(BuildContext context, {UserProfile? existing}) {
    final cubit = context.read<ProfileCubit>();
    return showDialog<void>(
      context: context,
      builder: (_) => BlocProvider.value(
        value: cubit,
        child: ProfileFormDialog(existing: existing),
      ),
    );
  }

  @override
  State<ProfileFormDialog> createState() => _ProfileFormDialogState();
}

class _ProfileFormDialogState extends State<ProfileFormDialog> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _nameController;
  late String _gender;
  DateTime? _birthDate;
  bool _saving = false;

  bool get _isEditing => widget.existing != null;

  @override
  void initState() {
    super.initState();
    _nameController = TextEditingController(text: widget.existing?.fullName ?? '');
    _gender = widget.existing?.gender ?? 'L';
    _birthDate = widget.existing?.birthDate;
  }

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final picked = await showDatePicker(
      context: context,
      initialDate: _birthDate ?? DateTime(now.year - 25, now.month, now.day),
      firstDate: DateTime(now.year - 120),
      lastDate: now,
      helpText: 'Pilih Tanggal Lahir',
    );
    if (picked != null) {
      setState(() => _birthDate = picked);
    }
  }

  Future<void> _save() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    if (_birthDate == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Tanggal lahir wajib dipilih.')),
      );
      return;
    }

    setState(() => _saving = true);
    final cubit = context.read<ProfileCubit>();
    final bool ok;
    if (_isEditing) {
      ok = await cubit.updateUserProfile(
        widget.existing!.copyWith(
          fullName: _nameController.text,
          gender: _gender,
          birthDate: _birthDate,
        ),
      );
    } else {
      ok = await cubit.createUserProfile(
        fullName: _nameController.text,
        gender: _gender,
        birthDate: _birthDate!,
      );
    }

    if (!mounted) return;
    setState(() => _saving = false);
    if (ok) {
      Navigator.of(context).pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final dateText = _birthDate == null
        ? 'Pilih tanggal lahir'
        : DateFormat('dd MMM yyyy').format(_birthDate!);

    return AlertDialog(
      title: Text(_isEditing ? 'Ubah Profil' : 'Tambah Profil Baru'),
      content: SingleChildScrollView(
        child: Form(
          key: _formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextFormField(
                controller: _nameController,
                decoration: const InputDecoration(labelText: 'Nama Lengkap'),
                validator: (v) =>
                    (v == null || v.trim().isEmpty) ? 'Nama wajib diisi' : null,
              ),
              const SizedBox(height: 12),
              SegmentedButton<String>(
                segments: const [
                  ButtonSegment(value: 'L', label: Text('Laki-laki')),
                  ButtonSegment(value: 'P', label: Text('Perempuan')),
                ],
                selected: {_gender},
                onSelectionChanged: (sel) => setState(() => _gender = sel.first),
              ),
              const SizedBox(height: 12),
              OutlinedButton.icon(
                onPressed: _pickDate,
                icon: const Icon(Icons.calendar_today_outlined, size: 18),
                label: Text(dateText),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: _saving ? null : () => Navigator.of(context).pop(),
          child: const Text('Batal'),
        ),
        FilledButton(
          onPressed: _saving ? null : _save,
          child: const Text('Simpan'),
        ),
      ],
    );
  }
}
