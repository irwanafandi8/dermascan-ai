import 'dart:io';

import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';

import '../constants/db_constants.dart';
import '../error/exceptions.dart';

/// Copies screening photos into the app-private directory
/// `<ApplicationDocuments>/screening_images/scr_<epochMs>.jpg` (DESIGN.md section 3).
class LocalImageStorage {
  LocalImageStorage({
    Future<Directory> Function()? baseDirProvider,
    int Function()? nowMs,
  })  : _baseDirProvider = baseDirProvider ?? getApplicationDocumentsDirectory,
        _nowMs = nowMs ?? (() => DateTime.now().millisecondsSinceEpoch);

  final Future<Directory> Function() _baseDirProvider;
  final int Function() _nowMs;

  Future<Directory> _imageDir() async {
    final base = await _baseDirProvider();
    return Directory(p.join(base.path, DbConstants.imageDirName)).create(recursive: true);
  }

  /// Copies [sourcePath] into the private directory and returns the new absolute path.
  /// Never overwrites an existing file (timestamp collisions get the next free millisecond).
  Future<String> copyToPrivate(String sourcePath) async {
    final source = File(sourcePath);
    if (!await source.exists()) {
      throw CacheException('Foto sumber tidak ditemukan: $sourcePath');
    }
    try {
      final dir = await _imageDir();
      var stamp = _nowMs();
      var target = File(p.join(dir.path, 'scr_$stamp.jpg'));
      while (await target.exists()) {
        stamp++;
        target = File(p.join(dir.path, 'scr_$stamp.jpg'));
      }
      await source.copy(target.path);
      return target.path;
    } on FileSystemException catch (e) {
      throw CacheException('Gagal menyimpan foto: ${e.message}');
    }
  }

  /// Deletes [path] if it exists. Returns `true` when a file was removed; never throws,
  /// so cleanup after a failed transaction or a history delete cannot crash the flow.
  Future<bool> delete(String path) async {
    try {
      final file = File(path);
      if (!await file.exists()) return false;
      await file.delete();
      return true;
    } on FileSystemException {
      return false;
    }
  }

  /// Deletes every path in [paths] (profile deletion). Returns how many files were removed.
  Future<int> deleteAll(Iterable<String> paths) async {
    var removed = 0;
    for (final path in paths) {
      if (await delete(path)) removed++;
    }
    return removed;
  }
}
