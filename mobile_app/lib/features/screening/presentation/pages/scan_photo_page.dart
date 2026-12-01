import 'dart:io';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:image_picker/image_picker.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/utils/image_compressor.dart';
import '../bloc/screening_bloc.dart';
import '../bloc/screening_event.dart';
import 'symptom_form_page.dart';

/// Screen 3: Camera capture + focus guide + flash + gallery + preview + compression (FR-02).
class ScanPhotoPage extends StatefulWidget {
  const ScanPhotoPage({
    super.key,
    this.onOpenHistoryTab,
    this.enableLiveCamera = true,
  });

  final VoidCallback? onOpenHistoryTab;
  final bool enableLiveCamera;

  @override
  State<ScanPhotoPage> createState() => _ScanPhotoPageState();
}

class _ScanPhotoPageState extends State<ScanPhotoPage> {
  CameraController? _cameraController;
  final ImagePicker _picker = ImagePicker();

  bool _initializingCamera = true;
  bool _flashOn = false;
  bool _compressing = false;
  String? _cameraErrorMessage;
  String? _previewPath;

  @override
  void initState() {
    super.initState();
    if (widget.enableLiveCamera) {
      _initCamera();
    } else {
      _initializingCamera = false;
      _cameraErrorMessage = 'Kamera dinonaktifkan. Silakan pilih foto dari Galeri.';
    }
  }

  Future<void> _initCamera() async {
    setState(() {
      _initializingCamera = true;
      _cameraErrorMessage = null;
    });

    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) {
        if (!mounted) return;
        setState(() {
          _initializingCamera = false;
          _cameraErrorMessage =
              'Kamera tidak ditemukan pada perangkat ini. Silakan pilih foto dari Galeri.';
        });
        return;
      }

      final selected = cameras.firstWhere(
        (c) => c.lensDirection == CameraLensDirection.back,
        orElse: () => cameras.first,
      );
      final controller = CameraController(
        selected,
        ResolutionPreset.high,
        enableAudio: false,
      );
      await controller.initialize();
      await controller.setFlashMode(FlashMode.off);

      if (!mounted) {
        await controller.dispose();
        return;
      }
      setState(() {
        _cameraController = controller;
        _initializingCamera = false;
      });
    } on CameraException catch (e) {
      if (!mounted) return;
      final isDenied = e.code.toLowerCase().contains('access') ||
          e.code.toLowerCase().contains('permission');
      setState(() {
        _initializingCamera = false;
        _cameraErrorMessage = isDenied
            ? 'Izin kamera ditolak. Aktifkan izin kamera di Pengaturan sistem atau pilih foto lesi dari Galeri.'
            : 'Kamera tidak dapat diakses (${e.code}). Silakan gunakan opsi Galeri.';
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _initializingCamera = false;
        _cameraErrorMessage =
            'Kamera belum dapat digunakan saat ini. Silakan pilih foto dari Galeri.';
      });
    }
  }

  @override
  void dispose() {
    _cameraController?.dispose();
    super.dispose();
  }

  Future<void> _toggleFlash() async {
    final controller = _cameraController;
    if (controller == null || !controller.value.isInitialized) return;
    final next = !_flashOn;
    try {
      await controller.setFlashMode(next ? FlashMode.torch : FlashMode.off);
      if (mounted) setState(() => _flashOn = next);
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Lampu flash tidak tersedia pada kamera ini.')),
      );
    }
  }

  Future<void> _captureFromCamera() async {
    final controller = _cameraController;
    if (controller == null || !controller.value.isInitialized || controller.value.isTakingPicture) {
      return;
    }
    try {
      final file = await controller.takePicture();
      if (_flashOn) {
        try {
          await controller.setFlashMode(FlashMode.off);
        } catch (_) {}
      }
      if (!mounted) return;
      setState(() {
        _flashOn = false;
        _previewPath = file.path;
      });
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Gagal mengambil foto. Silakan coba lagi.')),
      );
    }
  }

  Future<void> _pickFromGallery() async {
    try {
      final picked = await _picker.pickImage(source: ImageSource.gallery);
      if (picked == null || !mounted) return;
      setState(() => _previewPath = picked.path);
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Gagal membuka Galeri foto.')),
      );
    }
  }

  Future<void> _confirmPhoto() async {
    final rawPath = _previewPath;
    if (rawPath == null) return;

    setState(() => _compressing = true);
    final compressedPath = await ImageCompressor.compressForUpload(rawPath);
    if (!mounted) return;
    setState(() => _compressing = false);

    context.read<ScreeningBloc>().add(ImageSelectedEvent(compressedPath));

    await Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => SymptomFormPage(onOpenHistoryTab: widget.onOpenHistoryTab),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        backgroundColor: Colors.black,
        foregroundColor: Colors.white,
        title: Text(_previewPath == null ? 'Pindai Foto Kulit' : 'Pratinjau Foto'),
        actions: [
          if (_previewPath == null && _cameraController?.value.isInitialized == true)
            IconButton(
              tooltip: _flashOn ? 'Matikan Flash' : 'Nyalakan Flash',
              onPressed: _toggleFlash,
              icon: Icon(_flashOn ? Icons.flash_on_rounded : Icons.flash_off_rounded),
            ),
        ],
      ),
      body: SafeArea(
        child: _previewPath != null ? _buildPreviewBody() : _buildCameraBody(),
      ),
    );
  }

  Widget _buildCameraBody() {
    if (_initializingCamera) {
      return const Center(
        child: CircularProgressIndicator(color: Colors.white),
      );
    }

    if (_cameraErrorMessage != null || _cameraController == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(
                    Icons.no_photography_outlined,
                    size: 48,
                    color: AppColors.primaryTeal,
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'Kamera Tidak Tersedia',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    _cameraErrorMessage ?? 'Silakan pilih foto lesi kulit dari Galeri.',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: AppColors.textMuted, height: 1.4),
                  ),
                  const SizedBox(height: 18),
                  FilledButton.icon(
                    onPressed: _pickFromGallery,
                    icon: const Icon(Icons.photo_library_outlined),
                    label: const Text('Pilih Foto dari Galeri'),
                  ),
                  const SizedBox(height: 8),
                  TextButton(
                    onPressed: _initCamera,
                    child: const Text('Coba Muat Ulang Kamera'),
                  ),
                ],
              ),
            ),
          ),
        ),
      );
    }

    return Column(
      children: [
        Expanded(
          child: Stack(
            fit: StackFit.expand,
            children: [
              ClipRect(
                child: FittedBox(
                  fit: BoxFit.cover,
                  child: SizedBox(
                    width: _cameraController!.value.previewSize?.height ?? 720,
                    height: _cameraController!.value.previewSize?.width ?? 1280,
                    child: CameraPreview(_cameraController!),
                  ),
                ),
              ),
              // Rounded square focus guide overlay
              Center(
                child: Container(
                  width: 240,
                  height: 240,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(24),
                    border: Border.all(color: Colors.white, width: 2.5),
                  ),
                ),
              ),
              Positioned(
                bottom: 20,
                left: 24,
                right: 24,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                  decoration: BoxDecoration(
                    color: Colors.black.withValues(alpha: 0.65),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Text(
                    'Posisikan area kulit di dalam kotak fokus (jarak ~15 cm, cahaya terang)',
                    textAlign: TextAlign.center,
                    style: TextStyle(color: Colors.white, fontSize: 12.5),
                  ),
                ),
              ),
            ],
          ),
        ),
        Container(
          color: Colors.black,
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 20),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: [
              IconButton.filledTonal(
                tooltip: 'Pilih dari Galeri',
                onPressed: _pickFromGallery,
                iconSize: 28,
                icon: const Icon(Icons.photo_library_outlined),
              ),
              GestureDetector(
                onTap: _captureFromCamera,
                child: Container(
                  width: 72,
                  height: 72,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    border: Border.all(color: Colors.white, width: 4),
                  ),
                  padding: const EdgeInsets.all(5),
                  child: const DecoratedBox(
                    decoration: BoxDecoration(
                      color: AppColors.primaryTeal,
                      shape: BoxShape.circle,
                    ),
                  ),
                ),
              ),
              IconButton.filledTonal(
                tooltip: _flashOn ? 'Matikan Flash' : 'Nyalakan Flash',
                onPressed: _toggleFlash,
                iconSize: 28,
                icon: Icon(_flashOn ? Icons.flash_on_rounded : Icons.flash_off_rounded),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildPreviewBody() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Expanded(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(AppDimens.radiusCard),
              child: Image.file(
                File(_previewPath!),
                fit: BoxFit.contain,
                errorBuilder: (_, _, _) => const Center(
                  child: Text(
                    'Pratinjau gambar tidak dapat ditampilkan.',
                    style: TextStyle(color: Colors.white),
                  ),
                ),
              ),
            ),
          ),
        ),
        Container(
          color: AppColors.cardWhite,
          padding: const EdgeInsets.all(AppDimens.screenPadding),
          child: Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: _compressing ? null : () => setState(() => _previewPath = null),
                  icon: const Icon(Icons.replay_rounded),
                  label: const Text('Ambil Ulang'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: FilledButton.icon(
                  onPressed: _compressing ? null : _confirmPhoto,
                  icon: _compressing
                      ? const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                        )
                      : const Icon(Icons.check_rounded),
                  label: Text(_compressing ? 'Memproses...' : 'Gunakan Foto Ini'),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
