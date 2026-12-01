# Skill: sqlite-local-3nf

Implementasi penyimpanan lokal sesuai `DATABASE.md` (rujuk untuk DDL, jangan menyalin dari ingatan).

## Aturan
1. `onConfigure: (db) => db.execute('PRAGMA foreign_keys = ON')`.
2. `onCreate`: jalankan setiap statement DDL **terpisah** (`db.execute` per statement) + 3 indeks, lalu `DiseaseSeeder.seedIfEmpty(db)`.
3. Simpan skrining **atomik**; hapus file salinan jika gagal:
```dart
Future<int> saveScreening(SaveParams p) async {
  final db = await _appDb.database;
  final savedPath = await _storage.copyToPrivate(p.cachePath);   // screening_images/scr_<ms>.jpg
  try {
    return await db.transaction((txn) async {
      Future<int> diseaseId(String code) async {
        final r = await txn.query('diseases', columns: ['disease_id'], where: 'disease_code = ?', whereArgs: [code]);
        if (r.isEmpty) throw CacheException('Unknown disease $code');
        return r.first['disease_id'] as int;
      }
      final sid = await txn.insert('screenings', {
        'user_id': p.userId, 'primary_disease_id': await diseaseId(p.primary.code),
        'lesion_group_id': p.lesionGroupId, 'image_path': savedPath,
        'cnn_confidence': p.primary.cnn, 'lgbm_confidence': p.primary.lgbm,
        'final_confidence': p.primary.fusion, 'user_notes': p.notes,
      });
      await txn.insert('clinical_symptoms', {'screening_id': sid, ...p.symptomsMap});
      for (final t in p.top3) {
        await txn.insert('screening_predictions', {
          'screening_id': sid, 'disease_id': await diseaseId(t.code),
          'cnn_prob': t.cnn, 'lgbm_prob': t.lgbm, 'fusion_prob': t.fusion, 'rank_order': t.rank,
        });
      }
      return sid;
    });
  } catch (_) { await _storage.delete(savedPath); rethrow; }
}
```
4. Hapus riwayat: baca `image_path` -> `DELETE FROM screenings WHERE screening_id = ?` -> hapus file (aman bila tidak ada).
5. Query riwayat selalu `JOIN diseases`; linimasa `ORDER BY created_at ASC`.
6. Test dengan `sqflite_common_ffi` (`databaseFactory = databaseFactoryFfi`, DB in-memory).
