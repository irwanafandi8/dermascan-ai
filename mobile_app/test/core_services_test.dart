import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:get_it/get_it.dart';
import 'package:mobile_app/core/database/app_database.dart';
import 'package:mobile_app/core/error/exceptions.dart';
import 'package:mobile_app/core/network/dio_client.dart';
import 'package:mobile_app/core/storage/local_image_storage.dart';
import 'package:mobile_app/injection_container.dart';
import 'package:sqflite/sqflite.dart';

import 'helpers/test_database.dart';

void main() {
  setUpAll(initSqfliteFfi);

  group('LocalImageStorage', () {
    late Directory tmp;
    late LocalImageStorage storage;

    setUp(() async {
      tmp = await Directory.systemTemp.createTemp('dermascan_img_');
      storage = LocalImageStorage(baseDirProvider: () async => tmp, nowMs: () => 1700000000000);
    });

    tearDown(() => tmp.delete(recursive: true));

    Future<File> sourceFile(String content) async {
      final file = File('${tmp.path}/source.jpg');
      await file.writeAsString(content);
      return file;
    }

    test('copies into screening_images/scr_<epochMs>.jpg', () async {
      final src = await sourceFile('photo-bytes');
      final saved = await storage.copyToPrivate(src.path);

      expect(saved.replaceAll(r'\', '/'), endsWith('/screening_images/scr_1700000000000.jpg'));
      expect(await File(saved).readAsString(), 'photo-bytes');
      expect(await src.exists(), isTrue, reason: 'source must stay untouched');
    });

    test('never overwrites an existing file on timestamp collision', () async {
      final src = await sourceFile('a');
      final first = await storage.copyToPrivate(src.path);
      final second = await storage.copyToPrivate(src.path);
      expect(second, isNot(first));
      expect(second.replaceAll(r'\', '/'), endsWith('scr_1700000000001.jpg'));
    });

    test('throws CacheException when the source is missing', () async {
      await expectLater(
        storage.copyToPrivate('${tmp.path}/missing.jpg'),
        throwsA(isA<CacheException>()),
      );
    });

    test('delete is safe: true when removed, false when file is absent', () async {
      final saved = await storage.copyToPrivate((await sourceFile('a')).path);
      expect(await storage.delete(saved), isTrue);
      expect(await File(saved).exists(), isFalse);
      expect(await storage.delete(saved), isFalse);
      expect(await storage.delete('${tmp.path}/never-existed.jpg'), isFalse);
    });

    test('deleteAll counts only files that were really removed', () async {
      final a = await storage.copyToPrivate((await sourceFile('a')).path);
      final b = await storage.copyToPrivate((await sourceFile('b')).path);
      expect(await storage.deleteAll([a, b, '${tmp.path}/ghost.jpg']), 2);
    });
  });

  group('injection_container', () {
    test('registers core dependencies and opens a seeded database', () async {
      final locator = GetIt.asNewInstance();
      await registerCoreDependencies(
        locator,
        apiBaseUrl: 'http://10.0.2.2:8000',
        databasePath: inMemoryDatabasePath,
        seedLoader: loadSeedAsset,
      );

      final db = await locator<AppDatabase>().database;
      expect(await countRows(db, 'diseases'), 6);
      expect(locator<DioClient>().dio.options.baseUrl, 'http://10.0.2.2:8000/api/v1');
      expect(locator<LocalImageStorage>(), isNotNull);

      await locator<AppDatabase>().close();
    });
  });
}
