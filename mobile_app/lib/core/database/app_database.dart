import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import '../constants/db_constants.dart';
import '../error/exceptions.dart';
import 'disease_seeder.dart';

/// Local SQLite database: 5 tables in 3NF + 3 indexes (DATABASE.md sections 3-4).
///
/// Foreign keys are enabled in `onConfigure` (G-05); every DDL statement runs separately.
class AppDatabase {
  AppDatabase({required this.seeder, this.pathOverride});

  /// Full database path. When `null`, `<databasesPath>/dermascan.db` is used.
  /// Tests pass a temp file path or [inMemoryDatabasePath].
  final String? pathOverride;
  final DiseaseSeeder seeder;

  Database? _db;
  Future<Database>? _opening;

  /// Lazily opened singleton connection.
  Future<Database> get database => _db != null ? Future.value(_db) : (_opening ??= _open());

  static const List<String> createStatements = [
    '''
CREATE TABLE users (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  gender TEXT NOT NULL CHECK (gender IN ('L','P')),
  birth_date TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
  updated_at TEXT
)''',
    '''
CREATE TABLE diseases (
  disease_id INTEGER PRIMARY KEY AUTOINCREMENT,
  disease_code TEXT NOT NULL UNIQUE,
  disease_name TEXT NOT NULL,
  severity_level TEXT NOT NULL CHECK (severity_level IN ('RENDAH','SEDANG','TINGGI')),
  description TEXT NOT NULL,
  initial_recommendation TEXT NOT NULL,
  medical_disclaimer TEXT NOT NULL
)''',
    '''
CREATE TABLE screenings (
  screening_id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  primary_disease_id INTEGER NOT NULL,
  lesion_group_id TEXT,
  image_path TEXT NOT NULL,
  cnn_confidence REAL NOT NULL CHECK (cnn_confidence BETWEEN 0.0 AND 100.0),
  lgbm_confidence REAL NOT NULL CHECK (lgbm_confidence BETWEEN 0.0 AND 100.0),
  final_confidence REAL NOT NULL CHECK (final_confidence BETWEEN 0.0 AND 100.0),
  user_notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
  FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
  FOREIGN KEY (primary_disease_id) REFERENCES diseases (disease_id) ON DELETE RESTRICT
)''',
    '''
CREATE TABLE clinical_symptoms (
  symptom_id INTEGER PRIMARY KEY AUTOINCREMENT,
  screening_id INTEGER NOT NULL UNIQUE,
  age_at_screening INTEGER NOT NULL CHECK (age_at_screening >= 0),
  gender TEXT NOT NULL CHECK (gender IN ('L','P')),
  body_location TEXT NOT NULL,
  is_itching INTEGER NOT NULL CHECK (is_itching IN (0,1)),
  is_painful INTEGER NOT NULL CHECK (is_painful IN (0,1)),
  is_growing INTEGER NOT NULL CHECK (is_growing IN (0,1)),
  is_bleeding INTEGER NOT NULL CHECK (is_bleeding IN (0,1)),
  is_changed INTEGER NOT NULL DEFAULT 0 CHECK (is_changed IN (0,1)),
  is_elevated INTEGER NOT NULL DEFAULT 0 CHECK (is_elevated IN (0,1)),
  duration_days INTEGER CHECK (duration_days >= 0),
  FOREIGN KEY (screening_id) REFERENCES screenings (screening_id) ON DELETE CASCADE
)''',
    '''
CREATE TABLE screening_predictions (
  prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
  screening_id INTEGER NOT NULL,
  disease_id INTEGER NOT NULL,
  cnn_prob REAL NOT NULL CHECK (cnn_prob BETWEEN 0.0 AND 100.0),
  lgbm_prob REAL NOT NULL CHECK (lgbm_prob BETWEEN 0.0 AND 100.0),
  fusion_prob REAL NOT NULL CHECK (fusion_prob BETWEEN 0.0 AND 100.0),
  rank_order INTEGER NOT NULL CHECK (rank_order >= 1),
  FOREIGN KEY (screening_id) REFERENCES screenings (screening_id) ON DELETE CASCADE,
  FOREIGN KEY (disease_id) REFERENCES diseases (disease_id) ON DELETE RESTRICT
)''',
    'CREATE INDEX idx_screenings_user_date ON screenings (user_id, created_at DESC)',
    'CREATE INDEX idx_screenings_lesion_group ON screenings (lesion_group_id)',
    'CREATE INDEX idx_predictions_screening_rank ON screening_predictions (screening_id, rank_order)',
  ];

  Future<Database> _open() async {
    try {
      final path = pathOverride ?? p.join(await getDatabasesPath(), DbConstants.fileName);
      final db = await openDatabase(
        path,
        version: DbConstants.version,
        singleInstance: false,
        onConfigure: _onConfigure,
        onCreate: _onCreate,
      );
      // Safety net (DATABASE.md section 4): idempotent, also runs on every app start.
      await seeder.seedIfEmpty(db);
      _db = db;
      return db;
    } on AppException {
      _opening = null;
      rethrow;
    } catch (e) {
      _opening = null;
      throw CacheException('Gagal membuka database lokal: $e');
    }
  }

  static Future<void> _onConfigure(Database db) async {
    await db.execute('PRAGMA foreign_keys = ON');
  }

  Future<void> _onCreate(Database db, int version) async {
    for (final statement in createStatements) {
      await db.execute(statement);
    }
    await seeder.seedIfEmpty(db);
  }

  Future<void> close() async {
    final db = _db;
    _db = null;
    _opening = null;
    await db?.close();
  }
}
