# DESIGN - Arsitektur, State Management, UI/UX

## 1. Struktur Monorepo
```
dermascan-ai/
  docs/project-kit/
  ai_pipeline/   (lihat ML_SPEC.md)
  backend_api/   artifacts/ app/(main.py core/ schemas/ services/ routers/) tests/ requirements-api.txt
  mobile_app/    assets/seed/diseases_seed.json
                 lib/ main.dart injection_container.dart
                      core/ constants/ database/ network/ storage/ theme/ error/ utils/
                      features/ profile|screening|history/ (data/ domain/ presentation/)
```

## 2. Clean Architecture & State
- Aliran: `presentation -> domain <- data`. `domain` Dart murni (entities, repositories abstrak, usecases). `data`: models, datasources (Dio/sqflite), repository impl. DI: `get_it` di `injection_container.dart`.
- Error handling: datasource melempar `Exception` bertipe (`NetworkException`, `ServerException(code,message)`, `CacheException`); repository memetakan ke `Failure` (`NetworkFailure`, `ServerFailure`, `CacheFailure`, `ValidationFailure`). Pesan UI Indonesia dipetakan di presentation.
- Hasil repository: `Either`-like sederhana. Pakai `Result<T>` buatan sendiri atau paket `dartz`; **pilih satu** dan konsisten (rekomendasi: tanpa paket tambahan, sealed class `Result`).

| Komponen | Jenis | Tugas |
|---|---|---|
| ScreeningBloc | BLoC | Draf foto+gejala, validasi, upload multipart, simpan 3 tabel, retry tanpa hapus draf |
| HistoryCubit | Cubit | Muat riwayat offline, filter lesion_group_id, edit catatan, hapus |
| ProfileCubit | Cubit | CRUD users, profil aktif (simpan id aktif di SQLite/`shared_preferences`), auto-fill usia & gender |

Events: `ImageSelectedEvent, LesionGroupSelectedEvent, SymptomUpdatedEvent, SubmitScreeningEvent, RetryScreeningEvent, ResetScreeningEvent`. States: `ScreeningDraftState, ScreeningLoadingState, ScreeningSuccessState, ScreeningFailureState`.
`ScreeningDraftState` menyimpan: `imagePath?, lesionGroupId?, bodyLocation?, symptoms (6 nullable bool), durationDays?, isValid`. `ScreeningFailureState` **membawa draf lama** agar Coba Lagi tidak kehilangan data.
Non-BLoC (StatefulWidget): `CameraController`, flash, indeks tab, `TextEditingController`.

## 3. Konfigurasi Wajib
- `ApiConstants.baseUrl` dari `String.fromEnvironment('API_BASE_URL', defaultValue: 'http://10.0.2.2:8000')`; HP fisik: `flutter run --dart-define=API_BASE_URL=http://<IP_LAPTOP>:8000`. Prefix `/api/v1`.
- Dio: `connectTimeout 10s`, `sendTimeout 30s`, `receiveTimeout 30s`; `DioException` -> `NetworkException` (timeout/koneksi) atau `ServerException` (parse JSON error standar).
- **Android:** `AndroidManifest.xml`: `<uses-permission android:name="android.permission.CAMERA"/>`, `<uses-permission android:name="android.permission.INTERNET"/>`, dan pada `<application>` set `android:usesCleartextTraffic="true"` (HTTP lokal; tanpa ini request ke IP laptop diblokir). `minSdkVersion >= 21` (kamera plugin biasanya 21+).
- Kompresi: setelah ambil/pilih foto, sisi terpanjang <= 1280 px, JPEG q85 (`flutter_image_compress`); pastikan < 5 MB, jika masih besar turunkan kualitas bertahap.
- Penyimpanan foto: salin ke `getApplicationDocumentsDirectory()/screening_images/scr_<epochMs>.jpg`.

## 4. Design System "Clinical Minimalist" (Material 3)
| Token | Hex |
|---|---|
| primaryTeal | #0D9488 |
| primaryContainer | #CCFBF1 |
| scaffoldBg | #F8FAFC |
| cardWhite | #FFFFFF |
| textDark / textMuted | #0F172A / #475569 |
| borderSubtle | #E2E8F0 |
| riskLow text/bg | #15803D / #DCFCE7 |
| riskMed text/bg | #B45309 / #FEF3C7 |
| riskHigh text/bg | #B91C1C / #FEE2E2 |
Font: Plus Jakarta Sans/Inter (fallback bawaan; jangan tambah dependensi font jika memperlambat). Radius: Card 16, Button 12, Chip 10; padding layar 16; tinggi CTA 52. Navigasi: BottomNav 3 tab (Beranda, **Pindai** menonjol di tengah, Riwayat) + tombol Profil di kanan atas Beranda. Badge risiko selalu **teks + warna** (bukan warna saja).

## 5. Label UI (Bahasa Indonesia)
- Lokasi tubuh: lihat `fixtures/body_location_labels.json` (kirim ke API kode enum Inggris).
- Gejala: `is_itching` Gatal, `is_painful` Nyeri, `is_growing` Membesar, `is_bleeding` Berdarah, `is_changed` Berubah (bentuk/warna), `is_elevated` Menonjol.
- Gender: L = Laki-laki, P = Perempuan.

## 6. Spesifikasi 7 Layar
1. **Onboarding & Profil Awal** (muncul jika `users` kosong): cara kerja AI, jaminan privasi lokal, form profil (nama, gender, tgl lahir), tombol *Simpan & Mulai* -> seed diseases.
2. **Beranda:** sapaan + Profile Switcher, hero CTA "Mulai Skrining Kulit", 3 tips foto (terang, jarak ~15 cm, fokus), 3 riwayat terbaru (empty state bila kosong).
3. **Pindai Foto:** live camera + focus guide overlay, tombol Galeri/Shutter/Flash, pratinjau (*Ambil Ulang* / *Gunakan Foto Ini*). Tangani izin kamera ditolak (pesan + tombol buka pengaturan) dan kamera tidak tersedia (fallback galeri).
4. **Formulir Gejala:** thumbnail, toggle *Skrining Baru* / *Pantau Lesi Lama* (dropdown lesion_group_id yang ada), usia & gender auto-fill, chip 14 lokasi (wajib 1), 6 toggle Ya/Tidak (semua wajib dijawab; default tidak dipilih sampai disentuh, atau default Tidak dengan indikator jelas - **pilih: default Tidak**), durasi hari opsional (angka >= 0), tombol sticky *Analisis Sekarang*.
5. **Loading Analisis:** foto + animasi pindai (P2: cukup progress indicator), teks progres bertahap; error -> dialog ramah + *Coba Lagi* (draf tetap).
6. **Hasil & Saran:** badge severity, nama penyakit, `final_confidence` besar, bar CNN (Visual) vs LightGBM (Gejala), Top-3, kartu deskripsi + saran, **banner disclaimer (tidak dapat ditutup)**, input `user_notes`, tombol Selesai/Lihat Riwayat.
7. **Riwayat/Detail/Linimasa:** tab *Semua* / *Kelompok Lesi*, kartu riwayat (foto mini, badge, tanggal), detail (foto, gejala, Top-3, edit catatan, hapus + konfirmasi), timeline kronologis per `lesion_group_id`.
Pembuatan `lesion_group_id`: saat mode *Skrining Baru* -> UUID v4 baru (paket `uuid` atau generator sederhana berbasis timestamp+random); mode *Pantau Lesi Lama* -> pakai id yang dipilih. Setiap skrining **selalu** mendapat `lesion_group_id`.

## 7. Sequence Diagram End-to-End
```mermaid
sequenceDiagram
    actor U as Pengguna
    participant UI as Flutter UI + ScreeningBloc
    participant DB as SQLite (sqflite)
    participant API as FastAPI (stateless)
    U->>UI: Mulai Skrining
    UI->>DB: baca profil aktif & lesion_group_id
    U->>UI: ambil foto + isi gejala
    UI->>UI: validasi client-side
    UI-->>U: ScreeningLoadingState
    UI->>API: POST /api/v1/screenings/analyze (multipart)
    par Inferensi paralel in-memory
        API->>API: CNN MobileNetV2
    and
        API->>API: LightGBM + encoder
    end
    API->>API: Late Fusion + Top-3
    alt HTTP 200
        API-->>UI: JSON hasil
        UI->>DB: salin foto privat + INSERT 3 tabel (transaksi)
        UI-->>U: ScreeningSuccessState -> Hasil
    else Error/Timeout
        API-->>UI: error
        UI-->>U: ScreeningFailureState (draf tetap + Coba Lagi)
    end
```
