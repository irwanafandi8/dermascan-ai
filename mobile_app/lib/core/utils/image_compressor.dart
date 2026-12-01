import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_image_compress/flutter_image_compress.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';

/// Compresses captured/picked lesion photos before upload (DESIGN.md section 3, FR-02):
/// longest side <= 1280 px, JPEG quality starting at 85, stepping down if still > 5 MB.
class ImageCompressor {
  const ImageCompressor._();

  static const int maxBytes = 5 * 1024 * 1024;
  static const int maxDimension = 1280;
  static const List<int> _qualitySteps = [85, 70, 55, 40];

  static Future<String> compressForUpload(String sourcePath) async {
    final sourceFile = File(sourcePath);
    if (!await sourceFile.exists()) {
      return sourcePath;
    }

    try {
      final tempDir = await getTemporaryDirectory();
      final stamp = DateTime.now().millisecondsSinceEpoch;

      for (final quality in _qualitySteps) {
        final targetPath = p.join(tempDir.path, 'dermascan_cmp_${stamp}_q$quality.jpg');
        final compressed = await FlutterImageCompress.compressAndGetFile(
          sourcePath,
          targetPath,
          minWidth: maxDimension,
          minHeight: maxDimension,
          quality: quality,
          format: CompressFormat.jpeg,
        );
        if (compressed == null) {
          return sourcePath;
        }
        final outFile = File(compressed.path);
        if (await outFile.length() <= maxBytes) {
          return outFile.path;
        }
      }
      return sourcePath;
    } on MissingPluginException {
      // Fallback for desktop / unit test environments without native plugin channel.
      return sourcePath;
    } on UnsupportedError {
      return sourcePath;
    } catch (_) {
      return sourcePath;
    }
  }
}
