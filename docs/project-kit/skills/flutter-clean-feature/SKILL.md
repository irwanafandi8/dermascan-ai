# Skill: flutter-clean-feature

Membangun fitur Flutter di `mobile_app/lib/features/<feature>/` dengan Clean Architecture + flutter_bloc.

## Urutan
1. **Domain** (Dart murni): `entities/` (immutable, Equatable), `repositories/` (abstrak, mengembalikan `Result<T>`), `usecases/` (satu aksi bisnis per kelas, `call()`). **Dilarang** impor Flutter widgets, `dio`, `sqflite`.
2. **Data:** `models/` (extends entity; `fromJson/toJson/fromMap/toMap`), `datasources/` (remote Dio / local AppDatabase), `repositories/*_impl.dart` memetakan `Exception` -> `Failure`.
3. **Presentation:** BLoC untuk screening; Cubit untuk profile/history. `BlocListener` untuk navigasi/snackbar/dialog, `BlocBuilder` untuk rebuild. StatefulWidget hanya untuk kontrol lokal (CameraController, flash, TextEditingController).
4. **DI:** daftarkan semua di `injection_container.dart` (`registerLazySingleton` repo/datasource/usecase, `registerFactory` bloc/cubit).
5. **Verifikasi:** `cd mobile_app && flutter analyze && flutter test`.

## Pola Model Parsing Respons (contoh)
```dart
factory AnalyzeResponseModel.fromJson(Map<String, dynamic> j) => AnalyzeResponseModel(
  inferenceTimeMs: j['inference_time_ms'] as int,
  primary: PrimaryPredictionModel.fromJson(j['primary_prediction']),
  top: (j['top_predictions'] as List).map((e) => PredictionModel.fromJson(e)).toList(),
  disclaimer: j['medical_disclaimer'] as String,
);
// angka: (j['final_confidence'] as num).toDouble()  // jangan cast langsung ke double
```

## Pola State yang Menjaga Draf
```dart
class ScreeningFailureState extends ScreeningState {
  final ScreeningDraft draft; final Failure failure; // draf dibawa untuk Coba Lagi
}
```
## Checklist Cepat
- [ ] Tidak ada `import 'package:dio'`/`sqflite` di `domain/` & `presentation/` (`grep -R`).
- [ ] Semua teks UI Indonesia; semua halaman hasil/detail memuat disclaimer.
- [ ] Error jaringan -> pesan ramah + Coba Lagi, draf tetap.
- [ ] Widget test/bloc_test untuk logika baru.
