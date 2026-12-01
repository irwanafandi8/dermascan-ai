import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:sqflite/sqflite.dart';

import '../constants/db_constants.dart';
import '../error/exceptions.dart';

/// Seeds the 6 canonical disease classes from `assets/seed/diseases_seed.json`
/// (DATABASE.md section 4). Idempotent: does nothing when `diseases` is not empty.
class DiseaseSeeder {
  DiseaseSeeder({Future<String> Function()? loadJson})
      : _loadJson = loadJson ?? (() => rootBundle.loadString(assetPath));

  static const String assetPath = 'assets/seed/diseases_seed.json';

  static const List<String> classOrder = ['ACK', 'BCC', 'MEL', 'NEV', 'SCC', 'SEK'];
  static const Set<String> _severities = {'RENDAH', 'SEDANG', 'TINGGI'};

  final Future<String> Function() _loadJson;

  /// Inserts the 6 diseases if the table is empty. Returns the number of rows inserted.
  Future<int> seedIfEmpty(DatabaseExecutor db) async {
    final count = Sqflite.firstIntValue(
          await db.rawQuery('SELECT COUNT(*) FROM ${DbTables.diseases}'),
        ) ??
        0;
    if (count > 0) return 0;

    final rows = await _readSeedRows();
    final batch = db.batch();
    for (final row in rows) {
      batch.insert(DbTables.diseases, row, conflictAlgorithm: ConflictAlgorithm.abort);
    }
    await batch.commit(noResult: true);
    return rows.length;
  }

  Future<List<Map<String, Object?>>> _readSeedRows() async {
    final Object? decoded;
    try {
      decoded = jsonDecode(await _loadJson());
    } on FormatException catch (e) {
      throw CacheException('Seed penyakit tidak valid: ${e.message}');
    }
    if (decoded is! Map<String, dynamic>) {
      throw const CacheException('Format seed penyakit tidak valid.');
    }

    final diseases = (decoded['diseases'] as List?)?.cast<Map<String, dynamic>>() ?? const [];
    final byCode = {for (final d in diseases) d['disease_code'] as String: d};

    if (byCode.length != classOrder.length || !classOrder.every(byCode.containsKey)) {
      throw CacheException('Seed harus memuat tepat 6 kelas: ${classOrder.join(', ')}.');
    }

    return [
      for (final code in classOrder) _toRow(byCode[code]!),
    ];
  }

  Map<String, Object?> _toRow(Map<String, dynamic> json) {
    final severity = json[DiseasesColumns.severityLevel] as String;
    if (!_severities.contains(severity)) {
      throw CacheException('severity_level tidak dikenal: $severity');
    }
    return {
      DiseasesColumns.diseaseCode: json[DiseasesColumns.diseaseCode],
      DiseasesColumns.diseaseName: json[DiseasesColumns.diseaseName],
      DiseasesColumns.severityLevel: severity,
      DiseasesColumns.description: json[DiseasesColumns.description],
      DiseasesColumns.initialRecommendation: json[DiseasesColumns.initialRecommendation],
      DiseasesColumns.medicalDisclaimer: json[DiseasesColumns.medicalDisclaimer],
    };
  }
}
