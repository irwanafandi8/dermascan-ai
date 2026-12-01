import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/theme/app_colors.dart';
import '../../domain/entities/user_profile.dart';
import '../cubit/profile_cubit.dart';
import '../cubit/profile_state.dart';
import 'profile_form_dialog.dart';

/// Compact active-profile pill + modal sheet for switching, adding, editing, or deleting profiles.
class ProfileSwitcher extends StatelessWidget {
  const ProfileSwitcher({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProfileCubit, ProfileState>(
      builder: (context, state) {
        if (state is! ProfileLoaded) {
          return const SizedBox.shrink();
        }
        final active = state.activeProfile;
        return ActionChip(
          avatar: const Icon(Icons.person_outline, size: 18, color: AppColors.primaryTeal),
          label: Text(
            active.fullName,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
          onPressed: () => _openSwitcherSheet(context, state),
        );
      },
    );
  }

  void _openSwitcherSheet(BuildContext context, ProfileLoaded loaded) {
    final cubit = context.read<ProfileCubit>();
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheetCtx) {
        return BlocProvider.value(
          value: cubit,
          child: SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Text(
                    'Pilih Profil Pengguna',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 8),
                  for (final profile in loaded.profiles)
                    _ProfileTile(
                      profile: profile,
                      isActive: profile.userId == loaded.activeProfile.userId,
                      canDelete: loaded.profiles.length > 1,
                      onSelect: () {
                        if (profile.userId != null) {
                          cubit.switchProfile(profile.userId!);
                        }
                        Navigator.of(sheetCtx).pop();
                      },
                      onEdit: () {
                        Navigator.of(sheetCtx).pop();
                        ProfileFormDialog.show(context, existing: profile);
                      },
                      onDelete: () async {
                        if (profile.userId == null) return;
                        final confirmed = await showDialog<bool>(
                          context: sheetCtx,
                          builder: (dlgCtx) => AlertDialog(
                            title: const Text('Hapus Profil?'),
                            content: Text(
                              'Profil "${profile.fullName}" beserta seluruh riwayat skriningnya akan dihapus permanen dari perangkat.',
                            ),
                            actions: [
                              TextButton(
                                onPressed: () => Navigator.of(dlgCtx).pop(false),
                                child: const Text('Batal'),
                              ),
                              FilledButton(
                                onPressed: () => Navigator.of(dlgCtx).pop(true),
                                style: FilledButton.styleFrom(
                                  backgroundColor: AppColors.riskHighText,
                                ),
                                child: const Text('Hapus'),
                              ),
                            ],
                          ),
                        );
                        if (confirmed == true && sheetCtx.mounted) {
                          await cubit.deleteUserProfile(profile.userId!);
                          if (sheetCtx.mounted) Navigator.of(sheetCtx).pop();
                        }
                      },
                    ),
                  const SizedBox(height: 12),
                  OutlinedButton.icon(
                    onPressed: () {
                      Navigator.of(sheetCtx).pop();
                      ProfileFormDialog.show(context);
                    },
                    icon: const Icon(Icons.person_add_outlined),
                    label: const Text('Tambah Profil Baru'),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _ProfileTile extends StatelessWidget {
  const _ProfileTile({
    required this.profile,
    required this.isActive,
    required this.canDelete,
    required this.onSelect,
    required this.onEdit,
    required this.onDelete,
  });

  final UserProfile profile;
  final bool isActive;
  final bool canDelete;
  final VoidCallback onSelect;
  final VoidCallback onEdit;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    final genderLabel = profile.gender == 'L' ? 'Laki-laki' : 'Perempuan';
    return ListTile(
      contentPadding: EdgeInsets.zero,
      leading: Icon(
        isActive ? Icons.radio_button_checked : Icons.radio_button_unchecked,
        color: isActive ? AppColors.primaryTeal : AppColors.textMuted,
      ),
      title: Text(
        profile.fullName,
        style: TextStyle(fontWeight: isActive ? FontWeight.w700 : FontWeight.w500),
      ),
      subtitle: Text('$genderLabel • ${profile.age} tahun'),
      onTap: onSelect,
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          IconButton(
            tooltip: 'Ubah Profil',
            icon: const Icon(Icons.edit_outlined, size: 20),
            onPressed: onEdit,
          ),
          if (canDelete)
            IconButton(
              tooltip: 'Hapus Profil',
              icon: const Icon(Icons.delete_outline, size: 20, color: AppColors.riskHighText),
              onPressed: onDelete,
            ),
        ],
      ),
    );
  }
}
