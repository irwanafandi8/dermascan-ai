import 'package:equatable/equatable.dart';

/// Canonical 14 body locations and Indonesian UI labels
/// matching `docs/project-kit/fixtures/body_location_labels.json` and `API.md`.
class BodyLocationInfo {
  const BodyLocationInfo._();

  static const Map<String, String> labels = {
    'FACE': 'Wajah',
    'ARM': 'Lengan Atas',
    'FOREARM': 'Lengan Bawah',
    'CHEST': 'Dada',
    'BACK': 'Punggung',
    'ABDOMEN': 'Perut',
    'NECK': 'Leher',
    'SCALP': 'Kulit Kepala',
    'EAR': 'Telinga',
    'NOSE': 'Hidung',
    'LIP': 'Bibir',
    'HAND': 'Tangan',
    'THIGH': 'Paha',
    'FOOT': 'Kaki',
  };

  static List<String> get codes => List<String>.unmodifiable(labels.keys);

  static bool isValid(String? code) => code != null && labels.containsKey(code);

  static String labelFor(String code) => labels[code] ?? code;
}

/// Canonical symptom keys matching `API.md` and `DATABASE.md`.
class SymptomKeys {
  const SymptomKeys._();

  static const String isItching = 'is_itching';
  static const String isPainful = 'is_painful';
  static const String isGrowing = 'is_growing';
  static const String isBleeding = 'is_bleeding';
  static const String isChanged = 'is_changed';
  static const String isElevated = 'is_elevated';

  static const List<String> all = [
    isItching,
    isPainful,
    isGrowing,
    isBleeding,
    isChanged,
    isElevated,
  ];

  static const Map<String, String> labels = {
    isItching: 'Gatal',
    isPainful: 'Nyeri',
    isGrowing: 'Membesar',
    isBleeding: 'Berdarah',
    isChanged: 'Berubah (bentuk/warna)',
    isElevated: 'Menonjol',
  };
}

/// Validated clinical symptoms payload submitted to the API and stored locally.
class ClinicalSymptomsInput extends Equatable {
  const ClinicalSymptomsInput({
    required this.age,
    required this.gender,
    required this.bodyLocation,
    required this.isItching,
    required this.isPainful,
    required this.isGrowing,
    required this.isBleeding,
    required this.isChanged,
    required this.isElevated,
    this.durationDays,
  });

  final int age;
  final String gender;
  final String bodyLocation;
  final bool isItching;
  final bool isPainful;
  final bool isGrowing;
  final bool isBleeding;
  final bool isChanged;
  final bool isElevated;
  final int? durationDays;

  @override
  List<Object?> get props => [
        age,
        gender,
        bodyLocation,
        isItching,
        isPainful,
        isGrowing,
        isBleeding,
        isChanged,
        isElevated,
        durationDays,
      ];
}

/// Mutable-via-copy draft preserved across Draft, Loading, and Failure states (FR-07).
class ScreeningDraft extends Equatable {
  const ScreeningDraft({
    this.userId,
    this.age,
    this.gender,
    this.imagePath,
    this.lesionGroupId,
    this.isFollowUpMode = false,
    this.bodyLocation,
    this.symptoms = const {
      SymptomKeys.isItching: false,
      SymptomKeys.isPainful: false,
      SymptomKeys.isGrowing: false,
      SymptomKeys.isBleeding: false,
      SymptomKeys.isChanged: false,
      SymptomKeys.isElevated: false,
    },
    this.durationDays,
    this.userNotes,
  });

  final int? userId;
  final int? age;
  final String? gender;
  final String? imagePath;
  final String? lesionGroupId;
  final bool isFollowUpMode;
  final String? bodyLocation;
  final Map<String, bool?> symptoms;
  final int? durationDays;
  final String? userNotes;

  /// Returns an Indonesian validation error message, or `null` when valid.
  String? get validationError {
    if (imagePath == null || imagePath!.trim().isEmpty) {
      return 'Foto lesi kulit wajib diambil atau dipilih terlebih dahulu.';
    }
    if (userId == null) {
      return 'Profil pengguna aktif belum dipilih.';
    }
    if (age == null || age! < 0 || age! > 120) {
      return 'Usia harus berada pada rentang 0 hingga 120 tahun.';
    }
    if (gender != 'L' && gender != 'P') {
      return 'Jenis kelamin profil tidak valid.';
    }
    if (!BodyLocationInfo.isValid(bodyLocation)) {
      return 'Lokasi lesi pada tubuh wajib dipilih.';
    }
    for (final key in SymptomKeys.all) {
      if (symptoms[key] == null) {
        return 'Seluruh pertanyaan gejala wajib dijawab.';
      }
    }
    if (durationDays != null && durationDays! < 0) {
      return 'Durasi keluhan tidak boleh bernilai negatif.';
    }
    if (isFollowUpMode && (lesionGroupId == null || lesionGroupId!.trim().isEmpty)) {
      return 'Pilih kelompok lesi lama yang ingin dipantau.';
    }
    return null;
  }

  bool get isValid => validationError == null;

  ClinicalSymptomsInput toSymptomsInput() {
    final err = validationError;
    if (err != null) {
      throw StateError('Cannot build ClinicalSymptomsInput from invalid draft: $err');
    }
    return ClinicalSymptomsInput(
      age: age!,
      gender: gender!,
      bodyLocation: bodyLocation!,
      isItching: symptoms[SymptomKeys.isItching] ?? false,
      isPainful: symptoms[SymptomKeys.isPainful] ?? false,
      isGrowing: symptoms[SymptomKeys.isGrowing] ?? false,
      isBleeding: symptoms[SymptomKeys.isBleeding] ?? false,
      isChanged: symptoms[SymptomKeys.isChanged] ?? false,
      isElevated: symptoms[SymptomKeys.isElevated] ?? false,
      durationDays: durationDays,
    );
  }

  ScreeningDraft copyWith({
    int? userId,
    int? age,
    String? gender,
    String? imagePath,
    String? lesionGroupId,
    bool clearLesionGroupId = false,
    bool? isFollowUpMode,
    String? bodyLocation,
    Map<String, bool?>? symptoms,
    int? durationDays,
    bool clearDurationDays = false,
    String? userNotes,
    bool clearUserNotes = false,
  }) {
    return ScreeningDraft(
      userId: userId ?? this.userId,
      age: age ?? this.age,
      gender: gender ?? this.gender,
      imagePath: imagePath ?? this.imagePath,
      lesionGroupId: clearLesionGroupId ? null : (lesionGroupId ?? this.lesionGroupId),
      isFollowUpMode: isFollowUpMode ?? this.isFollowUpMode,
      bodyLocation: bodyLocation ?? this.bodyLocation,
      symptoms: symptoms ?? Map<String, bool?>.unmodifiable(this.symptoms),
      durationDays: clearDurationDays ? null : (durationDays ?? this.durationDays),
      userNotes: clearUserNotes ? null : (userNotes ?? this.userNotes),
    );
  }

  @override
  List<Object?> get props => [
        userId,
        age,
        gender,
        imagePath,
        lesionGroupId,
        isFollowUpMode,
        bodyLocation,
        symptoms,
        durationDays,
        userNotes,
      ];
}
