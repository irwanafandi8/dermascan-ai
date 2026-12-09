# LAPORAN TUGAS AKHIR MATA KULIAH PEMROGRAMAN MOBILE 2

**Judul Proyek:**
**Pengembangan Aplikasi Mobile Skrining Awal Penyakit Kulit (DermaScan AI) Berbasis Klasifikasi Citra (CNN) dan Data Gejala Klinis (LightGBM) Menggunakan Flutter**

| Keterangan | Detail |
|---|---|
| **Mata Kuliah** | Pemrograman Mobile 2 |
| **Dosen Pengampu** | Ahmad Rifa'i, S.Kom., M.Kom. |
| **Kelompok / Kelas** | Kelompok 9 — Kelas D4RPL.C |
| **Anggota Tim** | 1. Irwan Afandi (2305066)<br>2. Nurmala Rahmawati (2305077)<br>3. Tiara Sifani (2305084) |
| **Program Studi** | D4 Rekayasa Perangkat Lunak |
| **Jurusan** | Teknik Informatika |
| **Institusi** | Politeknik Negeri Indramayu |
| **Tahun** | 2026 |

---

## BAB I

## PENDAHULUAN

### 1.1 Latar Belakang

Penyakit kulit merupakan salah satu masalah kesehatan yang memiliki prevalensi tinggi di masyarakat luas, mulai dari lesi jinak yang tidak berbahaya hingga keganasan kulit seperti *Basal Cell Carcinoma* (BCC), *Squamous Cell Carcinoma* (SCC), dan *Melanoma* (MEL). Deteksi dini pada kelainan kulit sangat menentukan tingkat keberhasilan penanganan medis, khususnya untuk lesi kanker kulit yang dapat berkembang cepat apabila terlambat ditangani. Namun, keterbatasan akses terhadap dokter spesialis kulit (Sp.KK/Sp.DVE), biaya konsultasi, serta rendahnya kesadaran masyarakat untuk memantau perubahan lesi secara berkala sering kali menyebabkan keterlambatan pemeriksaan awal.

Perkembangan teknologi perangkat bergerak (*mobile computing*) dan kecerdasan buatan (*artificial intelligence*) membuka peluang menghadirkan alat bantu skrining awal langsung di genggaman pengguna melalui ponsel pintar (*smartphone*). Penelitian terdahulu membuktikan bahwa *Convolutional Neural Network* (CNN) mampu mencapai performa klasifikasi kanker kulit yang kompetitif dengan dermatolog pada citra klinis (Esteva et al., 2017; Rizqya et al., 2025). Berbagai studi nasional juga mengonfirmasi efektivitas arsitektur ringan berbasis MobileNet untuk klasifikasi kelainan kulit pada citra medis maupun wajah (Anjani et al., 2026; Herimanto et al., 2024; Sari & Irawan, 2026), serta keunggulan CNN dibandingkan metode klasik seperti SVM pada sistem klasifikasi penyakit kulit berbasis web (Kushartanto et al., 2024). Akan tetapi, klasifikasi berbasis citra tunggal pada kamera ponsel tetap rentan terhadap variasi pencahayaan, sudut pengambilan gambar, jarak fokus, serta kemiripan visual antarjenis penyakit kulit (misalnya antara lesi prakanker *Actinic Keratosis* dan karsinoma sel skuamosa).

Dalam praktik klinis dermatologi, penilaian awal dokter tidak hanya didasarkan pada tampilan visual lesi, melainkan juga mempertimbangkan data gejala klinis pasien seperti usia, jenis kelamin, lokasi tubuh, rasa gatal, nyeri, pembesaran ukuran, perdarahan, perubahan bentuk/warna, serta elevasi permukaan kulit (Pacheco et al., 2020; Pacheco & Krohling, 2020). Oleh karena itu, penggabungan informasi visual citra menggunakan CNN (*MobileNetV2* dengan *two-stage transfer learning* dari dataset HAM10000 ke PAD-UFES-20) dan informasi gejala klinis tabular menggunakan *LightGBM* melalui strategi *Multimodal Late Fusion* berpotensi meningkatkan ketepatan triase awal dibandingkan model unimodal.

Dari sisi rekayasa perangkat lunak *mobile*, penerapan sistem skrining kesehatan menuntut arsitektur aplikasi yang terstruktur, mudah dipelihara, responsif, aman terhadap privasi pengguna, serta tetap dapat diakses tanpa koneksi internet (*offline-first*) untuk melihat riwayat kesehatan. Penggunaan *framework* Flutter dengan penerapan *Clean Architecture* tiga lapis (*domain*, *data*, *presentation*), manajemen *state* reaktif berbasis BLoC/Cubit (`flutter_bloc`), penyimpanan lokal terstruktur menggunakan SQLite dalam bentuk Normal Ketiga (3NF) via `sqflite`, serta komunikasi jaringan *stateless* melalui `dio` ke server FastAPI menjadi solusi teknis yang tepat untuk menjembatani kebutuhan medis dan kualitas perangkat lunak.

Berdasarkan latar belakang tersebut, dikembangkan aplikasi **DermaScan AI**, yaitu aplikasi *mobile* Android berbasis Flutter untuk skrining awal enam kategori penyakit kulit (*ACK, BCC, MEL, NEV, SCC, SEK*) yang menggabungkan klasifikasi citra (CNN) dan data gejala klinis (LightGBM), menyimpan seluruh profil serta riwayat skrining secara lokal (*offline-first*), dan menyediakan mekanisme pemulihan kegagalan jaringan yang ramah pengguna. Aplikasi ini dirancang secara tegas sebagai **alat bantu skrining awal (triase)**, bukan sebagai alat diagnosis medis resmi pengganti dokter.

### 1.2 Rumusan Masalah

Berdasarkan uraian latar belakang di atas, rumusan masalah pada pengembangan aplikasi ini adalah sebagai berikut:
1. Bagaimana merancang dan mengimplementasikan aplikasi *mobile* Flutter untuk skrining awal penyakit kulit menggunakan *Clean Architecture* tiga lapis (*domain*, *data*, *presentation*) dan manajemen *state* `flutter_bloc` (`ProfileCubit`, `ScreeningBloc`, `HistoryCubit`) yang teruji dan bebas pelanggaran dependensi antar-lapisan?
2. Bagaimana mengintegrasikan fitur akuisisi foto lesi kulit melalui kamera dan galeri (disertai kompresi otomatis < 5 MB), formulir gejala klinis, serta komunikasi *multipart/form-data* menggunakan `dio` ke *backend* FastAPI *stateless* secara aman beserta pemulihan kegagalan jaringan (*retry* tanpa menghapus draf)?
3. Bagaimana merancang dan menerapkan basis data lokal SQLite 5 tabel berbentuk 3NF (`sqflite`) secara *offline-first* sehingga profil pengguna, daftar riwayat, detail skrining, catatan pribadi, penghapusan atomik, dan linimasa pemantauan lesi (`lesion_group_id`) tetap berjalan penuh tanpa koneksi internet?
4. Bagaimana performa model *Multimodal Late Fusion* (CNN MobileNetV2 + LightGBM) serta hasil verifikasi fungsional dan non-fungsional aplikasi melalui pengujian otomatis (`flutter test`, `pytest`) dan pengujian *Black-Box* pada perangkat Android fisik?

### 1.3 Batasan Masalah

Agar pengembangan tetap terarah dan objektif secara ilmiah, penelitian ini memiliki batasan sebagai berikut:
1. **Ruang Lingkup Platform dan Kelas Penyakit:** Aplikasi dibangun untuk platform Android (`.apk`) dan mencakup tepat 6 kelas penyakit kulit kanonis sesuai dataset PAD-UFES-20, yaitu *Actinic Keratosis* (`ACK`), *Basal Cell Carcinoma* (`BCC`), *Melanoma* (`MEL`), *Melanocytic Nevus* (`NEV`), *Squamous Cell Carcinoma* (`SCC`), dan *Seborrheic Keratosis* (`SEK`). Aplikasi belum mencakup kelas **kulit sehat/normal** (*healthy skin*).
2. **Bukan Alat Diagnosis Medis:** Seluruh keluaran aplikasi merupakan hasil skrining awal berbasis kecerdasan buatan untuk membantu kesadaran dan triase awal, bukan diagnosis klinis resmi dan tidak menggantikan pemeriksaan dokter spesialis kulit.
3. **Keterbatasan Data dan Domain Gap:** Model visual dilatih dengan *two-stage transfer learning* dari citra dermatoskopi HAM10000 (Tschandl et al., 2018) ke citra *smartphone* PAD-UFES-20 (Pacheco et al., 2020) yang memiliki *domain gap* serta ukuran sampel sangat kecil pada kelas `MEL` (total 52 citra; split uji `n = 7`). Populasi data berasal dari pasien klinik di Brasil sehingga generalisasi pada variasi warna kulit pengguna Indonesia belum divalidasi secara klinis.
4. **Arsitektur Privasi dan Jaringan:** Tidak terdapat fitur autentikasi *cloud*, penyimpanan foto di server, konsultasi langsung dengan dokter, atau dukungan iOS. Seluruh pemrosesan citra di server FastAPI bersifat *stateless* (di RAM tanpa menulis file ke disk), sedangkan riwayat dan foto tersimpan secara lokal di direktori privat perangkat Android.

### 1.4 Tujuan Penelitian

Tujuan dari pengembangan proyek DermaScan AI adalah:
1. Merancang dan membangun aplikasi *mobile* Android DermaScan AI menggunakan Flutter dengan *Clean Architecture* tiga lapis, *dependency injection* (`get_it`), dan manajemen *state* `flutter_bloc`.
2. Mengintegrasikan akuisisi foto (kamera dengan kotak fokus/flash dan galeri), formulir gejala klinis, serta layanan inferensi *Multimodal Late Fusion* (CNN MobileNetV2 + LightGBM) melalui endpoint *stateless* FastAPI (`POST /api/v1/screenings/analyze`) dengan mekanisme pemulihan error jaringan.
3. Menerapkan penyimpanan lokal *offline-first* berbasis SQLite 5 tabel 3NF (`sqflite`) dengan integritas referensial (`PRAGMA foreign_keys = ON`), transaksi atomik, dan manajemen file foto privat.
4. Mengevaluasi kualitas aplikasi dan model AI yang diintegrasikan melalui pengujian otomatis (*unit/widget/BLoC test* dan *API pytest*) serta pengujian *Black-Box* langsung pada perangkat Android fisik.

### 1.5 Manfaat Penelitian

1. **Bagi Masyarakat Umum:** Memberikan sarana skrining awal lesi kulit yang cepat, mudah digunakan, menjaga privasi lokal, serta menyajikan panduan triase risiko (*Risiko Rendah, Sedang, Tinggi*) sebelum berkonsultasi ke dokter.
2. **Bagi Pasien Pemantauan Mandiri:** Memfasilitasi pencatatan kronologis perkembangan lesi kulit yang sama secara *offline* melalui fitur kelompok lesi (`lesion_group_id`) dan catatan pribadi.
3. **Bagi Pengembangan Ilmu Rekayasa Perangkat Lunak Mobile:** Menjadi referensi implementasi nyata *Clean Architecture*, `flutter_bloc`, SQLite 3NF *offline-first*, dan integrasi *multimodal AI* pada aplikasi Flutter.
4. **Bagi Penelitian Lanjutan:** Menyediakan dokumentasi evaluasi model secara transparan beserta catatan keterbatasan dataset dan integrasi sistem yang dapat dijadikan dasar perbaikan pada iterasi berikutnya.

---

## BAB II

## LANDASAN TEORI

### 2.1 Aplikasi Mobile dan Framework Flutter

Flutter adalah *UI toolkit* sumber terbuka yang dikembangkan oleh Google untuk membangun aplikasi terkompilasi secara *native* untuk *mobile*, web, dan desktop dari satu basis kode menggunakan bahasa pemrograman Dart. Keunggulan utama Flutter meliputi mekanisme *rendering* grafis mandiri melalui mesin Impeller/Skia yang menjamin konsistensi antarmuka lintas perangkat Android, arsitektur berbasis *widget* deklaratif, serta ekosistem paket yang matang untuk akses perangkat keras seperti `camera`, `image_picker`, `flutter_image_compress`, dan `sqflite`.

### 2.2 Clean Architecture dan State Management BLoC/Cubit

*Clean Architecture* memisahkan perangkat lunak ke dalam lapisan-lapisan konsentris berdasarkan *Dependency Rule*, yakni kode pada lapisan dalam tidak boleh bergantung pada detail implementasi di lapisan luar (Martin, 2017). Pada pengembangan Flutter, pola ini umumnya diwujudkan ke dalam tiga lapisan utama per fitur:
1. **Domain Layer:** Berisi entitas bisnis murni (*entities*), kontrak abstrak repositori (*repository interfaces*), dan kasus penggunaan (*use cases*) tanpa ketergantungan pada pustaka eksternal seperti `dio` maupun `sqflite`.
2. **Data Layer:** Berisi implementasi repositori, model serialisasi (*data models*), *remote data source* (HTTP client), dan *local data source* (SQLite dan penyimpanan file).
3. **Presentation Layer:** Berisi komponen antarmuka (*pages* dan *widgets*) serta pengelola *state* (*BLoC/Cubit*) yang hanya berkomunikasi dengan *Domain Layer*.

Untuk mengelola alur *state* secara terprediksi dan mudah diuji, digunakan pustaka `flutter_bloc` yang memisahkan logika presentasi dari tampilan UI. **BLoC** (*Business Logic Component*) memetakan *Event* menjadi aliran *State* (cocok untuk alur kompleks seperti proses skrining dan *retry* jaringan), sedangkan **Cubit** mengekspos metode langsung untuk memancarkan *State* baru (cocok untuk manajemen profil dan daftar riwayat). Pembandingan nilai *state* dilakukan secara efisien menggunakan paket `equatable`, sementara injeksi dependensi antar-lapisan dikelola menggunakan *service locator* `get_it`.

### 2.3 Basis Data Lokal SQLite (3NF) dan Prinsip Offline-First

SQLite merupakan mesin basis data relasional *embedded* yang ringan, mendukung transaksi ACID (*Atomicity, Consistency, Isolation, Durability*), dan tidak memerlukan server basis data terpisah. Pada Flutter, akses SQLite dilakukan melalui plugin `sqflite`. Perancangan skema dalam **Bentuk Normal Ketiga (3NF)** bertujuan menghilangkan redundansi data dan anomali pembaruan dengan memastikan setiap atribut non-kunci bergantung sepenuhnya hanya pada kunci utama (*primary key*) tanpa ketergantungan transitif.

Dalam arsitektur *offline-first*, perangkat lokal menjadi sumber kebenaran utama (*source of truth*) bagi data pengguna seperti profil dan riwayat skrining. Koneksi jaringan hanya dibutuhkan saat melakukan inferensi AI ke server, sementara seluruh operasi baca, tambah catatan, linimasa, dan hapus riwayat tetap beroperasi penuh ketika perangkat berada dalam mode pesawat (*airplane mode*).

### 2.4 REST API Stateless dengan FastAPI dan Protokol Multipart

*Representational State Transfer* (REST) dengan sifat *stateless* mengharuskan setiap permintaan HTTP dari klien memuat seluruh informasi yang dibutuhkan server tanpa menyimpan sesi atau berkas pengguna di server. FastAPI merupakan *framework* web Python asinkron berkinerja tinggi berbasis standar OpenAPI dan validasi skema Pydantic. Untuk pengiriman kombinasi berkas biner (foto lesi kulit) dan data teks terstruktur (gejala klinis), protokol `multipart/form-data` digunakan oleh klien `dio` di Flutter dan diproses secara *in-memory* (`io.BytesIO`) oleh FastAPI sehingga tidak meninggalkan jejak foto pada penyimpanan server.

### 2.5 Klasifikasi Citra Medis (CNN MobileNetV2 dan Transfer Learning)

*Convolutional Neural Network* (CNN) merupakan arsitektur *deep learning* yang mampu mengekstraksi fitur spasial hierarkis (tepi, tekstur, pola warna, hingga bentuk lesi) secara otomatis dari citra digital. **MobileNetV2** dirancang khusus agar efisien secara komputasi melalui blok *inverted residuals* dan *depthwise separable convolutions*, sehingga memiliki ukuran model yang ringkas serta latensi inferensi rendah pada perangkat keras CPU standar (Sandler et al., 2018).

Ketika dataset target berukuran relatif kecil seperti PAD-UFES-20 (2.298 citra), pelatihan CNN dari awal berisiko mengalami *overfitting*. Pendekatan **Two-Stage Transfer Learning** mengatasi hal tersebut dengan melatih *backbone* terlebih dahulu pada dataset dermatologi berskala lebih besar (HAM10000, 10.015 citra) sebelum melakukan *fine-tuning* pada dataset target PAD-UFES-20.

### 2.6 Klasifikasi Data Tabular Gejala Klinis (LightGBM) dan Multimodal Late Fusion

**LightGBM** (*Light Gradient Boosting Machine*) adalah algoritma *gradient boosted decision trees* (GBDT) yang memanfaatkan teknik *Gradient-based One-Side Sampling* (GOSS) dan *Exclusive Feature Bundling* (EFB) untuk menghasilkan pelatihan cepat serta akurasi tinggi pada data tabular heterogen (Ke et al., 2017).

Untuk menggabungkan modalitas citra dan data klinis tabular, diterapkan pendekatan **Multimodal Late Fusion** berupa kombinasi probabilitas tertimbang (*weighted probability averaging*) pada vektor keluaran *softmax* masing-masing model:

$$P_{\text{fusion}}(c) = w_{\text{cnn}} \cdot P_{\text{cnn}}(c) + w_{\text{lgbm}} \cdot P_{\text{lgbm}}(c), \quad w_{\text{cnn}} + w_{\text{lgbm}} = 1$$

Pendekatan *late fusion* dipilih karena modular, mudah dikalibrasi pada data validasi, serta memungkinkan transparansi skor kontribusi masing-masing modalitas (skor visual CNN dan skor gejala LightGBM) di antarmuka aplikasi.

### 2.7 Dataset HAM10000 dan PAD-UFES-20

Penelitian ini memanfaatkan dua dataset publik dermatologi yang saling melengkapi:
1. **HAM10000 (*Human Against Machine with 10000 training images*):** Berisi 10.015 citra dermatoskopi dalam 7 kategori lesi kulit berpigmen (`akiec`, `bcc`, `bkl`, `df`, `mel`, `nv`, `vasc`) yang dikumpulkan dari populasi Austria dan Australia (Tschandl et al., 2018).
2. **PAD-UFES-20:** Berisi 2.298 citra klinis yang diambil menggunakan kamera *smartphone* beserta 26 kolom metadata klinis dalam 6 kelas diagnosis (`ACK`, `BCC`, `MEL`, `NEV`, `SCC`, `SEK`) dari pasien klinik di Brasil (Pacheco et al., 2020).

### 2.8 Pengujian Perangkat Lunak (Automated Testing dan Black-Box Testing)

Jaminan mutu perangkat lunak dilakukan melalui dua pendekatan komplementer:
1. **Pengujian Otomatis (*Automated Testing*):** Mencakup *unit test* untuk logika bisnis dan basis data lokal (`sqflite_common_ffi`), *BLoC/Cubit test* (`bloc_test`, `mocktail`) untuk memverifikasi transisi *state*, *widget test* untuk validasi antarmuka, serta *API integration test* (`pytest`) pada *backend*.
2. **Pengujian *Black-Box*:** Pengujian fungsional dari sudut pandang pengguna akhir tanpa memeriksa struktur kode internal, dilakukan langsung pada perangkat Android fisik untuk memvalidasi seluruh kebutuhan fungsional (FR) dan non-fungsional (NFR) dalam kondisi jaringan nyata.

---

## BAB III

## METODE DAN PERANCANGAN SISTEM

### 3.1 Arsitektur Sistem Keseluruhan dan Alur End-to-End

DermaScan AI dirancang dalam arsitektur *monorepo* tiga modul yang saling terpisah namun terikat oleh kontrak data yang sama:
1. **`ai_pipeline/` (Offline Training & Export):** Bertanggung jawab atas validasi dataset, pemisahan *anti-leakage*, pelatihan LightGBM dan CNN MobileNetV2 (Stage 1 & Stage 2), kalibrasi *Late Fusion*, dan ekspor 6 artefak final terverifikasi SHA-256 ke *backend*.
2. **`backend_api/` (Stateless FastAPI Inference Server):** Memuat 6 artefak model satu kali saat *lifespan startup* (disertai 1 kali *warm-up*), menerima `POST /api/v1/screenings/analyze`, menjalankan inferensi CNN dan LightGBM secara paralel di RAM (`asyncio.to_thread` + `asyncio.gather`), lalu mengembalikan JSON Top-3 probabilitas (skala 0–100%) beserta rekomendasi dan *disclaimer* medis tanpa menulis satu pun berkas foto ke disk.
3. **`mobile_app/` (Offline-First Flutter Android App):** Menangani profil lokal, pengambilan foto kamera/galeri, kompresi gambar, formulir gejala klinis, pengiriman HTTP `multipart/form-data`, penyimpanan atomik SQLite 3NF, serta akses riwayat, detail, catatan, dan linimasa 100% *offline*.

Alur *end-to-end* sistem DermaScan AI (mulai dari aksi manual pengguna hingga penyimpanan lokal dan pemulihan *error* jaringan) ditunjukkan pada Gambar 3.1 berikut:

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
flowchart TD
    S(["Mulai"]) --> PREP{{"Inisialisasi App, DI get_it & SQLite 3NF"}}
    PREP --> D_PROF{"Profil pengguna<br/>sudah ada?"}
    D_PROF -->|Tidak| M_ONB[\"Input Profil Awal di Onboarding"/]
    M_ONB --> DB_USR[("Simpan ke Tabel users")]
    DB_USR --> M_SCAN
    D_PROF -->|Ya| M_SCAN[\"Ambil/Pilih Foto Lesi & Isi Form 9 Gejala"/]
    M_SCAN --> D_VAL{"Foto & field wajib<br/>lengkap?"}
    D_VAL -->|Tidak| M_SCAN
    D_VAL -->|Ya| P_COMP["Kompresi Foto (< 5 MB, max 1280px, JPEG q85)"]
    P_COMP --> IO_REQ[/"Kirim Multipart POST /api/v1/screenings/analyze"/]
    IO_REQ --> D_NET{"Server FastAPI<br/>terjangkau?"}
    D_NET -->|Tidak| M_RETRY[\"Dialog Ramah: Draf Tetap Aman -> Klik Coba Lagi"/]
    M_RETRY --> IO_REQ
    D_NET -->|Ya| SUB_API[["Inferensi Paralel FastAPI (RAM Only)<br/>MobileNetV2 + LightGBM -> Late Fusion"]]
    SUB_API --> IO_RES[/"Terima JSON Top-3 (Skor 0-100%, Latensi ms)"/]
    IO_RES --> DB_SAVE[("Salin Foto Privat & Transaksi Atomik 3 Tabel SQLite")]
    DB_SAVE --> IO_OUT[/"Tampilkan Hasil Skrining Awal, Top-3 & Disclaimer"/]
    IO_OUT --> E(["Selesai"])
```

*Gambar 3.1 Flowchart Alur Sistem End-to-End Aplikasi Mobile DermaScan AI (Simbol ISO/ANSI)*

### 3.2 Analisis Kebutuhan Fungsional dan Non-Fungsional

Kebutuhan sistem yang menjadi acuan implementasi dan pengujian dirangkum pada Tabel 3.1 dan Tabel 3.2.

**Tabel 3.1 Kebutuhan Fungsional (Functional Requirements)**

| ID | Fitur | Kriteria Penerimaan Utama |
|---|---|---|
| FR-01 | Profil lokal & *onboarding* | Pembuatan profil (`full_name`, `gender` L/P, `birth_date`), multi-profil (*Profile Switcher*), usia & gender terisi otomatis di formulir, serta *seeding* 6 penyakit sejak instalasi. |
| FR-02 | Pindai foto (Kamera & Galeri) | Pengambilan foto via kamera (dengan kotak fokus ~15 cm & *flash*) atau galeri, pratinjau (*Ambil Ulang* / *Gunakan Foto Ini*), dan kompresi otomatis < 5 MB. |
| FR-03 | Formulir gejala klinis | Pemilihan mode *Skrining Baru* atau *Pantau Lesi Lama*, 14 lokasi tubuh, 6 gejala biner (`Ya`/`Tidak`), durasi keluhan opsional, serta validasi *client-side*. |
| FR-04 | Analisis multimodal via *multipart* | Pengiriman foto + 9 fitur gejala ke `POST /api/v1/screenings/analyze` dengan indikator *loading*. |
| FR-05 | Halaman hasil skrining | Menampilkan badge risiko (*RENDAH/SEDANG/TINGGI*), skor gabungan, kontribusi CNN vs LightGBM, Top-3 kemungkinan, saran awal, input catatan pribadi, dan *disclaimer* medis wajib. |
| FR-06 | Riwayat, Detail, Linimasa, Hapus (*offline*) | Daftar riwayat, detail lengkap, linimasa kronologis per `lesion_group_id`, edit catatan, serta hapus atomik (3 tabel + file foto) yang seluruhnya berjalan pada Mode Pesawat. |
| FR-07 | Pemulihan *error* jaringan | Jika server mati/koneksi terputus, tampil dialog ramah dengan tombol *Coba Lagi* tanpa menghapus foto maupun isian draf formulir. |

**Tabel 3.2 Kebutuhan Non-Fungsional (Non-Functional Requirements)**

| ID | Kategori | Target Terukur |
|---|---|---|
| NFR-01 | Performa | Waktu respons inferensi <= 5 detik pada CPU standar dan jaringan lokal. |
| NFR-02 | *Offline-first* | 100% fitur profil, riwayat, detail, catatan, dan linimasa berjalan pada Mode Pesawat. |
| NFR-03 | Privasi | 0 berkas foto ditulis ke disk server; foto lokal tersimpan hanya pada direktori privat aplikasi. |
| NFR-04 | *Maintainability* | `flutter analyze` 0 error, `pytest` dan `flutter test` lulus 100%, serta 0 pelanggaran dependensi layer. |
| NFR-05 | Validitas AI | Split *anti-leakage* (`lesion_id`/`patient_id`), penghapusan `biopsed`, pelaporan Confusion Matrix & Recall kelas kanker (`MEL/BCC/SCC`), serta keterbukaan keterbatasan data. |
| NFR-06 | *Usability* | Maksimal 4 layar utama dan waktu penyelesaian < 60 detik dari Beranda hingga Hasil Skrining. |

### 3.3 Perancangan Clean Architecture 3 Layer Flutter dan State Management

Struktur direktori `mobile_app/lib/` diorganisasikan berdasarkan `core/` (infrastruktur bersama) dan 3 fitur independen (`features/profile/`, `features/screening/`, `features/history/`):
- **`core/`:** Memuat `AppTheme` (desain *Clinical Minimalist*), `AppDatabase` & `DiseaseSeeder`, `LocalImageStorage`, `DioClient` (dengan dukungan `--dart-define=API_BASE_URL`), `Failure` & `AppException`, serta konfigurasi *dependency injection* pada `injection_container.dart` (`get_it`).
- **Fitur `profile` (`ProfileCubit`):** Mengelola siklus hidup profil pengguna lokal (*Onboarding* saat tabel `users` kosong, *Profile Switcher*, tambah/ubah/hapus profil, dan perhitungan usia otomatis dari `birth_date`).
- **Fitur `screening` (`ScreeningBloc`):** Mengelola *state* draf foto dan gejala, kompresi gambar (`flutter_image_compress`), pengiriman HTTP `multipart/form-data`, penyimpanan atomik hasil ke SQLite, serta penyimpanan draf sementara ketika terjadi kegagalan jaringan sehingga *event* `RetryScreeningRequested` dapat langsung mengirim ulang tanpa menginput ulang.
- **Fitur `history` (`HistoryCubit`):** Beroperasi 100% lokal dari SQLite untuk memuat daftar riwayat terbaru (`ORDER BY created_at DESC`), detail skrining lengkap (JOIN 3 tabel), daftar kelompok lesi, linimasa kronologis (`ORDER BY created_at ASC`), pembaruan `user_notes`, dan penghapusan riwayat beserta pembersihan berkas foto privat.

Seluruh dependensi mematuhi aturan ketat: **0 impor `dio` maupun `sqflite`** pada lapisan `domain/` dan `presentation/`.

### 3.4 Perancangan Basis Data Lokal SQLite 5 Tabel 3NF

Basis data lokal (`dermascan_local.db`, versi 1) mengaktifkan `PRAGMA foreign_keys = ON` pada *callback* `onConfigure` di `AppDatabase`, memiliki 5 tabel 3NF dan 3 indeks performa:

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
erDiagram
    USERS ||--o{ SCREENINGS : melakukan
    DISEASES ||--o{ SCREENINGS : prediksi_utama
    SCREENINGS ||--|| CLINICAL_SYMPTOMS : memiliki
    SCREENINGS ||--|{ SCREENING_PREDICTIONS : menghasilkan
    DISEASES ||--o{ SCREENING_PREDICTIONS : dirujuk_oleh
```

*Gambar 3.2 Entity Relationship Diagram (ERD) Basis Data Lokal SQLite 5 Tabel 3NF*

Ringkasan 5 tabel 3NF yang diimplementasikan:
1. **`users`:** Menyimpan identitas profil lokal (`user_id`, `full_name`, `gender` dengan `CHECK IN ('L','P')`, `birth_date`, `created_at`, `updated_at`).
2. **`diseases`:** Master katalog 6 penyakit kanonis (`disease_id`, `disease_code` UNIQUE, `disease_name`, `severity_level`, `description`, `initial_recommendation`, `medical_disclaimer`), diisi otomatis melalui `DiseaseSeeder` dari `assets/seed/diseases_seed.json`.
3. **`screenings`:** Menyimpan setiap sesi skrining (`screening_id`, FK `user_id` `ON DELETE CASCADE`, FK `primary_disease_id` `ON DELETE RESTRICT`, `lesion_group_id`, `image_path`, `cnn_confidence`, `lgbm_confidence`, `final_confidence` dalam skala 0–100, `user_notes`, `created_at`).
4. **`clinical_symptoms`:** Relasi 1-ke-1 dengan `screenings` (`screening_id` UNIQUE `ON DELETE CASCADE`), menyimpan 9 fitur gejala klinis saat skrining (`age_at_screening`, `gender`, `body_location`, `is_itching`, `is_painful`, `is_growing`, `is_bleeding`, `is_changed`, `is_elevated`) serta `duration_days` opsional.
5. **`screening_predictions`:** Menyimpan rincian Top-3 probabilitas per skrining (`prediction_id`, FK `screening_id` `ON DELETE CASCADE`, FK `disease_id` `ON DELETE RESTRICT`, `cnn_prob`, `lgbm_prob`, `fusion_prob`, `rank_order`).

Untuk menjamin konsistensi data, penyimpanan hasil skrining dilakukan secara **atomik** melalui `db.transaction`: foto disalin terlebih dahulu ke `ApplicationDocumentsDirectory/screening_images/scr_<epochMs>.jpg`, kemudian baris `screenings`, `clinical_symptoms`, dan 3 baris `screening_predictions` dimasukkan dalam satu transaksi. Apabila transaksi gagal, SQLite melakukan *rollback* otomatis dan berkas foto salinan segera dihapus agar tidak meninggalkan *orphan file*.

### 3.5 Perancangan Kontrak API Multipart dan Pemulihan Error

Aplikasi berkomunikasi dengan *backend* FastAPI melalui 3 endpoint utama:
- `GET /api/v1/health`: Pemeriksaan status server (`real`/`mock`) dan kesiapan model (`cnn`, `lgbm`).
- `GET /api/v1/diseases`: Daftar katalog 6 penyakit kanonis.
- `POST /api/v1/screenings/analyze`: Menerima `multipart/form-data` berisi berkas `image` (JPEG/PNG <= 5 MB) serta field gejala `age`, `gender` (`L`/`P`), `body_location` (14 enum PAD-UFES-20), 6 gejala biner (`is_itching`, `is_painful`, `is_growing`, `is_bleeding`, `is_changed`, `is_elevated`), dan `duration_days` opsional.

Seluruh kegagalan HTTP (400/413/422/500) maupun gangguan jaringan (`connectionError`, `connectionTimeout`, `receiveTimeout`) dipetakan oleh `ScreeningRemoteDataSource` menjadi pesan berbahasa Indonesia yang ramah tanpa menghapus *state* draf pada `ScreeningBloc`.

### 3.6 Perancangan Antarmuka Pengguna (Clinical Minimalist)

Antarmuka mengusung gaya *Clinical Minimalist* dengan latar bersih, aksen warna medis *teal* (`#0D9488`), tipografi mudah dibaca, serta kode warna triase risiko yang konsisten:
- **Risiko Tinggi (`MEL`, `BCC`, `SCC`):** Badge merah lembut dengan ikon peringatan dan anjuran konsultasi segera ke Sp.KK/Sp.DVE.
- **Risiko Sedang (`ACK`):** Badge kuning/amber dengan anjuran evaluasi medis dan proteksi UV.
- **Risiko Rendah (`NEV`, `SEK`):** Badge hijau lembut dengan anjuran pemantauan berkala (aturan ABCDE).

Navigasi utama menggunakan `MainShellPage` dengan 3 tab (*Beranda*, tombol tengah menonjol *Pindai*, dan *Riwayat*), memastikan pengguna dapat mencapai hasil skrining dalam maksimal 4 layar (*Beranda -> Pindai -> Formulir Gejala -> Hasil Skrining Awal*).

### 3.7 Ringkasan Pipeline AI Multimodal dan Pencegahan Kebocoran Data

Model yang dipasang pada *backend* FastAPI (`backend_api/artifacts/`) dibangun melalui prosedur ilmiah ketat:
1. **Validasi & Anti-Leakage Split:** Dataset HAM10000 (10.015 citra) dipisah berdasarkan `lesion_id` (`overlap = 0`), sedangkan PAD-UFES-20 (2.298 citra, 26 kolom) dipisah berdasarkan `patient_id` (`overlap = 0`; *train* = 1.632, *val* = 308, *test* = 358).
2. **Penghapusan Target Leakage:** Audit EDA (`cleaning_log.md`) membuktikan bahwa 100% kasus kanker (`BCC`, `MEL`, `SCC`) memiliki `biopsed == True`. Oleh sebab itu, kolom `biopsed` beserta 16 kolom non-aplikasi lainnya dihapus sehingga model tabular hanya menggunakan **9 fitur klinis** yang realistis diisi pengguna.
3. **Pelatihan Model & Kalibrasi Fusion:** Model tabular terbaik (LightGBM dibanding 4 *baseline*: Random Forest, SVM, KNN, GaussianNB) digabungkan dengan CNN MobileNetV2 *Two-Stage Transfer Learning* (HAM10000 -> PAD-UFES-20). *Grid search* pada split validasi (`n = 308`) menetapkan bobot optimal **`w_cnn = 0.50` dan `w_lgbm = 0.50`** (`Selection Score = 0.6324`).

---

## BAB IV

## HASIL DAN PEMBAHASAN

### 4.1 Hasil Implementasi Aplikasi Mobile Flutter dan Build APK Release

Aplikasi **DermaScan AI** berhasil diimplementasikan secara lengkap pada `mobile_app/` (Dart SDK `^3.13.2`, `flutter_bloc ^9.1.0`, `dio ^5.8.0`, `sqflite ^2.4.2`, `camera ^0.11.1`, `image_picker ^1.1.2`, `flutter_image_compress ^2.4.0`, `get_it ^8.0.3`) dan dikompilasi menjadi berkas instalasi produksi Android:
- **Artefak APK:** `mobile_app/build/app/outputs/flutter-apk/app-release.apk`
- **Versi & Ukuran:** Versi `1.0.0+1`, ukuran **53,9 MB**.
- **Audit Sinkronisasi Lintas Modul (`T5.0`):** 12/12 poin audit lulus (`0` ketidakcocokan urutan 6 kelas kanonis, nama field multipart, skala skor 0–100, serta `0` pelanggaran impor `dio`/`sqflite` di `domain/` dan `presentation/`).

Rangkaian tangkapan layar aktual implementasi antarmuka pada perangkat Android fisik (**Samsung Galaxy A25 5G — Android 16**) tersimpan di `docs/screenshots/testing manual/` (21 berkas `.jpeg`), dengan representasi alur utama ditampilkan pada Gambar 4.1 hingga Gambar 4.8 di bawah ini:

![Gambar 4.1 Halaman Onboarding Selamat Datang dan Pembuatan Profil Awal](../screenshots/testing manual/1_halaman awal Selamat Datang dan buat profil.jpeg)

*Gambar 4.1 Halaman Onboarding Selamat Datang dan Pembuatan Profil Awal*

![Gambar 4.2 Halaman Beranda DermaScan AI dan Navigasi Utama](../screenshots/testing manual/3_Beranda.jpeg)

*Gambar 4.2 Halaman Beranda DermaScan AI dan Navigasi Utama*

![Gambar 4.3 Manajemen Multi-Profil pada Profile Switcher](../screenshots/testing manual/6_Berhasil Tambah Profil Baru.jpeg)

*Gambar 4.3 Manajemen Multi-Profil pada Profile Switcher*

![Gambar 4.4 Layar Pindai Kamera dengan Kotak Fokus dan Toggle Flash](../screenshots/testing manual/14_Pindai menggunakan kamera.jpeg)

*Gambar 4.4 Layar Pindai Kamera dengan Kotak Fokus dan Toggle Flash*

![Gambar 4.5 Formulir Gejala Klinis dan Lokasi Tubuh](../screenshots/testing manual/11_Form Gejala Klinis untuk gambar dari galeri(1).jpeg)

*Gambar 4.5 Formulir Gejala Klinis dan Lokasi Tubuh*

![Gambar 4.6 Hasil Skrining Awal Multimodal Real (Galeri — BCC 47,72%, 1081 ms)](../screenshots/testing manual/13_Hasil Skrining Awal untuk gambar dari galeri.jpeg)

*Gambar 4.6 Hasil Skrining Awal Multimodal Real (Galeri — BCC 47,72%, 1081 ms)*

![Gambar 4.7 Daftar Riwayat Skrining Lokal Offline-First (SQLite 3NF)](../screenshots/testing manual/17_Cek Riwayat Skrining.jpeg)

*Gambar 4.7 Daftar Riwayat Skrining Lokal Offline-First (SQLite 3NF)*

![Gambar 4.8 Dialog Pemulihan Error Jaringan saat Server Tidak Terjangkau](../screenshots/testing manual/20_Proses Analisis Skrining ketika Uvicorn dimatikan dulu.jpeg)

*Gambar 4.8 Dialog Pemulihan Error Jaringan saat Server Tidak Terjangkau*

![Gambar 4.9 Hasil Pemulihan Retry (Coba Lagi) Tanpa Menghapus Draf (NEV 42,12%, 87 ms)](../screenshots/testing manual/21_Hasil Analisis Skrining ketika Uvicorn dihidupkan lagi dan klik coba lagi.jpeg)

*Gambar 4.9 Hasil Pemulihan Retry (Coba Lagi) Tanpa Menghapus Draf (NEV 42,12%, 87 ms)*

### 4.2 Hasil Evaluasi Model AI Multimodal yang Diintegrasikan

Seluruh metrik berikut diambil langsung dari berkas keluaran aktual pada `ai_pipeline/outputs/tables/` pada *held-out test split* PAD-UFES-20 (`n = 358` citra, `patient_id` *overlap* = 0).

#### 4.2.1 Ringkasan Pre-Training CNN Stage 1 (HAM10000)

Pada tahap *pre-training* MobileNetV2 di dataset HAM10000 (7 kelas, *val split* `n = 2.014` citra, `metrics_cnn_ham10000_val.csv`), model memperoleh *Recall* tinggi pada kelas dominan `nv` (`0.8467`, `n = 1.363`) dan `vasc` (`0.8824`, `n = 34`), serta `bcc` (`0.7000`, `n = 100`) dan `mel` (`0.5360`, `n = 222`). *Backbone* hasil Stage 1 ini kemudian dijadikan inisialisasi bobot untuk *fine-tuning* Stage 2 pada PAD-UFES-20. Grafik kurva pelatihan dan *Confusion Matrix* tersimpan pada `ai_pipeline/outputs/figures/cnn_stage1_curves.png` dan `cm_cnn_ham10000.png`.

#### 4.2.2 Perbandingan Model Tabular Gejala Klinis (PAD-UFES-20)

Tabel 4.1 menyajikan hasil perbandingan 5 algoritma *machine learning* pada 9 fitur klinis (`metrics_tabular_comparison.md`).

**Tabel 4.1 Perbandingan 5 Model Tabular pada Held-Out Test Split PAD-UFES-20 (`n = 358`)**

| Model | Val Macro F1 | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **LightGBM** | **0.5807** | **0.7207** | **0.6234** | **0.6456** | 0.4286 | 0.7847 | **0.5714** | **0.5949** |
| SVM | 0.5606 | 0.7067 | 0.6043 | 0.5946 | 0.7143 | 0.8472 | 0.1429 | 0.5681 |
| Random Forest | 0.5269 | 0.6983 | 0.5869 | 0.5669 | 0.4286 | 0.8542 | 0.2286 | 0.5038 |
| KNN | 0.4634 | 0.6816 | 0.4682 | 0.4576 | 0.1429 | 0.8750 | 0.0571 | 0.3583 |
| Naive Bayes (GaussianNB) | 0.3173 | 0.4385 | 0.3648 | 0.5075 | 1.0000 | 0.6458 | 0.0857 | 0.5772 |

LightGBM dipilih sebagai model tabular final karena mencatat **Test Macro F1 tertinggi (`0.6234`)**, **Test Balanced Accuracy tertinggi (`0.6456`)**, dan **Mean Cancer Recall tertinggi (`0.5949`)** dengan keseimbangan paling baik di ketiga kelas kanker (terutama Recall SCC `0.5714` dibanding `0.0571–0.2286` pada pembanding lain).

#### 4.2.3 Perbandingan Unimodal vs Multimodal Late Fusion

Tabel 4.2 menunjukkan perbandingan kinerja CNN Direct, CNN Two-Stage, LightGBM, dan Multimodal Late Fusion (`metrics_cnn_fusion_comparison.md`), sedangkan Tabel 4.3 menampilkan rincian metrik per kelas untuk model akhir yang dipasang pada aplikasi (`metrics_fusion_per_class.csv`).

**Tabel 4.2 Perbandingan Model Unimodal vs Multimodal Late Fusion (`n = 358`)**

| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| CNN Direct (ImageNet -> PAD) | 0.5978 | 0.4951 | 0.4996 | 0.2857 | 0.6042 | 0.3429 | 0.4109 |
| CNN Two-Stage (HAM10000 -> PAD) | 0.6536 | 0.5533 | 0.5628 | 0.7143 | 0.8403 | 0.2571 | 0.6039 |
| LightGBM (9 Fitur Klinis) | 0.7207 | 0.6234 | 0.6456 | 0.4286 | 0.7847 | 0.5714 | 0.5949 |
| **Multimodal Late Fusion (`w_cnn=0.50, w_lgbm=0.50`)** | **0.7654** | **0.6880** | **0.6963** | **0.7143** | **0.8889** | 0.4857 | **0.6963** |

**Tabel 4.3 Metrik Per Kelas — Multimodal Late Fusion pada Held-Out Test Split (`n = 358`)**

| Kelas | Jumlah Uji (`n`) | Precision | Recall | F1-Score | Kategori Triase |
|---|---:|---:|---:|---:|---|
| `ACK` | 100 | 0.7917 | 0.7600 | 0.7755 | Risiko Sedang |
| `BCC` | 144 | 0.8205 | 0.8889 | 0.8533 | Risiko Tinggi |
| `MEL` | 7 | 0.5000 | 0.7143 | 0.5882 | Risiko Tinggi |
| `NEV` | 39 | 0.7941 | 0.6923 | 0.7397 | Risiko Rendah |
| `SCC` | 35 | 0.5484 | 0.4857 | 0.5152 | Risiko Tinggi |
| `SEK` | 33 | 0.6774 | 0.6364 | 0.6562 | Risiko Rendah |

Hasil evaluasi membuktikan dua peningkatan kunci: (1) *Two-Stage Transfer Learning* meningkatkan Test Macro F1 CNN sebesar `+0.0582` dibanding *Direct ImageNet* (`0.4951 -> 0.5533`) dan meningkatkan Mean Cancer Recall dari `0.4109` menjadi `0.6039`; (2) **Multimodal Late Fusion** mengungguli seluruh model unimodal dengan **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`**, dan **Mean Cancer Recall `0,6963`** (`+0,0924` di atas CNN Two-Stage dan `+0,1014` di atas LightGBM). Visualisasi *Confusion Matrix* 300 DPI model akhir ditampilkan pada Gambar 4.10.

![Gambar 4.10 Confusion Matrix Multimodal Late Fusion pada Held-Out Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_fusion_pad_ufes.png)

*Gambar 4.10 Confusion Matrix Multimodal Late Fusion pada Held-Out Test Split PAD-UFES-20 (n = 358)*

### 4.3 Hasil Pengujian Otomatis (Flutter dan Backend API)

Sebelum pengujian perangkat fisik, seluruh modul diuji secara otomatis dengan hasil 100% lulus:
1. **Analisis Statis Flutter (`flutter analyze`):** `0` error dan `0` warning pada seluruh kode sumber `mobile_app/`.
2. **Pengujian Otomatis Flutter (`flutter test`):** **59 dari 59 pengujian lulus** (`100%`), mencakup pengujian skema SQLite 5 tabel 3NF & `PRAGMA foreign_keys = ON` (`sqflite_common_ffi`), *seeding* 6 kelas, transaksi atomik & *rollback* pembersihan file foto, `ProfileCubit`, `ScreeningBloc` (termasuk alur gagal -> *retry* -> sukses), *parsing* seluruh *fixtures* API, `HistoryCubit` (linimasa, edit catatan, hapus), serta *widget test* validasi formulir dan *disclaimer*.
3. **Pengujian Otomatis Backend & Paritas (`pytest`):** **38 dari 38 pengujian lulus** (`100%`), mencakup 14 kasus uji API (`B-01` s.d. `B-14`) baik pada mode *mock* maupun mode *real*, verifikasi paritas probabilitas CNN dan LightGBM antara *offline pipeline* dan FastAPI (`selisih < 1e-3`), verifikasi 0 berkas ditulis ke disk server (`B-12`), serta *benchmark* 10 permintaan beruntun mode *real* dengan **median latensi `0,097 detik` (`97 ms`)**.

### 4.4 Hasil Pengujian Black-Box pada Perangkat Android Fisik (`BB-01` – `BB-16`)

Pengujian *Black-Box* dilakukan langsung pada APK *release* (`1.0.0+1`) yang terpasang di perangkat Android fisik **Samsung Galaxy A25 5G (Android 16)** dan terhubung ke server FastAPI mode **real** pada alamat `http://10.28.91.44:8000` (tanggal uji `2026-12-02`, pukul `03:57–04:07 WIB`). Rincian hasil berdasarkan `docs/blackbox_test_sheet.md` dirangkum pada Tabel 4.4 dan Tabel 4.5.

**Tabel 4.4 Rekapitulasi Pengujian Black-Box Perangkat Fisik (`BB-01` – `BB-16`)**

| ID | Fitur/NFR | Skenario Uji | Ringkasan Hasil Aktual & Bukti | Status |
|---|---|---|---|---|
| BB-01 | FR-01 | Onboarding & multi-profil | Profil `Irwan Afandi` tersimpan & masuk Beranda; Ubah Profil & Tambah Profil `Nurmala Rahmawati` di *Profile Switcher* berhasil (`1_`–`6_`). | **LULUS** |
| BB-02 | FR-01 | Persistensi lokal | Profil dan riwayat persisten di SQLite lokal selama sesi uji (termasuk Mode Pesawat) & lulus unit test `F-10` *(force-close belum discreenshot terpisah)*. | **LULUS** |
| BB-03 | FR-02 | Akuisisi via Kamera | Kamera aktif dengan kotak fokus ~15 cm & flash, foto lanjut ke formulir dan lolos analisis server < 5 MB (`14_`–`16_`). | **LULUS** |
| BB-04 | FR-02 | Akuisisi via Galeri | Android Photo Picker & Pratinjau Foto berjalan lancar, lanjut ke formulir dan berhasil dianalisis (`9_`–`13_`). | **LULUS** |
| BB-05 | FR-02 | Izin kamera ditolak | Dialog izin kamera Android muncul (`8_`); cabang setelah klik *Jangan izinkan* belum terdokumentasi tangkapan layarnya pada sesi ini. | **PERLU KONFIRMASI** |
| BB-06 | FR-03 | Validasi lokasi kosong | Penanda `(Wajib)` tampil di formulir (`11_`) dan lulus *automated test* `F-06`, namun belum diambil tangkapan layar khusus di HP fisik. | **PERLU KONFIRMASI** |
| BB-07 | FR-04/05 | Analisis sukses (real) | 3 analisis sukses (`1081 ms`, `714 ms`, `87 ms` <= 5 s) menampilkan badge risiko, skor gabungan, CNN vs LightGBM 50%/50%, Top-3, saran, dan *disclaimer* (`13_`, `16_`, `21_`). | **LULUS** |
| BB-08 | FR-05 | Simpan & edit catatan | Catatan `"muncul ketika bangun tidur"` tampil di Detail Riwayat (`19_`) dan dikonfirmasi persisten setelah diedit & dibuka ulang. | **LULUS** |
| BB-09 | FR-06/NFR-02 | Mode Pesawat (*offline*) | Daftar Riwayat & Detail Riwayat (beserta foto privat, skor, gejala, catatan) tetap terbaca 100% *offline* dari SQLite lokal (`17_`–`19_` + uji Mode Pesawat). | **LULUS** |
| BB-10 | FR-06 | Hapus riwayat | Konfirmasi hapus menghapus entri bersih dari UI & SQLite (`ON DELETE CASCADE`) serta membersihkan file foto (`18_` + uji fisik & `F-11`). | **LULUS** |
| BB-11 | FR-07 | Server dimatikan | Muncul dialog ramah *"Analisis Belum Berhasil — Tidak dapat terhubung ke server... Foto dan isian gejala Anda tetap tersimpan aman."* (`20_`). | **LULUS** |
| BB-12 | FR-07 | *Retry* (*Coba Lagi*) | Setelah `uvicorn` dinyalakan kembali dan *Coba Lagi* ditekan tanpa mengisi ulang draf, analisis sukses menghasilkan NEV 42,12% dalam `87 ms` (`21_`). | **LULUS** |
| BB-13 | FR-03 | Pantau Lesi Lama | Skrining lanjutan pada `lesion_group_id` yang sama tampil kronologis pada layar Linimasa (dikonfirmasi pada uji HP fisik; tombol akses tampak pada `18_`–`19_`). | **LULUS** |
| BB-14 | NFR-01 | Performa latensi | 3 sampel aktual HP fisik: `1081 ms`, `714 ms`, `87 ms` (median `714 ms`, maks `1081 ms` <= 5000 ms); 10x *benchmark* backend real: median `97 ms`. | **LULUS** |
| BB-15 | NFR-03 | Privasi & *stateless* | Backend terbukti 0 file ditulis ke disk (`pytest` B-12 & audit `T5.0`); aplikasi menyimpan foto hanya di direktori privat `screening_images/`. | **LULUS** |
| BB-16 | NFR-06 | *Usability* alur utama | Alur Beranda -> Pindai -> Form Gejala -> Hasil tepat **4 layar** (<= 4 layar); durasi aktual alur kamera (`14_`–`16_`) tercatat **50 detik** (< 60 s). | **LULUS** |

**Tabel 4.5 Bukti Inferensi Multimodal Real pada Perangkat Android Fisik**

| Sesi Uji | Sumber Foto | Lokasi & Gejala Utama | Prediksi Utama | Risiko | Skor Fusion | CNN (50%) | LightGBM (50%) | Latensi | Tangkapan Layar |
|---|---|---|---|---|---:|---:|---:|---:|---|
| #1 | Galeri | Punggung, 65 hari, 6/6 gejala `Ya` | `BCC` | Tinggi | `47.72%` | `58.17%` | `37.26%` | `1081 ms` | `13_Hasil Skrining...galeri.jpeg` |
| #2 | Kamera | Tangan, 2 hari, `Gatal: Ya` | `NEV` | Rendah | `44.55%` | `25.73%` | `63.36%` | `714 ms` | `16_Hasil Skrining...kamera.jpeg` |
| #3 | Retry (Kamera) | Draf utuh setelah server pulih | `NEV` | Rendah | `42.12%` | `20.87%` | `63.36%` | `87 ms` | `21_Hasil Analisis...coba lagi.jpeg` |

### 4.5 Pembahasan Integrasi, Performa, dan Keterbatasan Sistem

Hasil pengujian menunjukkan bahwa arsitektur *Clean Architecture* + `flutter_bloc` + SQLite 3NF berhasil memenuhi seluruh kebutuhan inti aplikasi *mobile*. Waktu inferensi pada perangkat fisik berkisar antara `87 ms` hingga `1081 ms` (jauh di bawah ambang batas 5.000 ms pada NFR-01). Perbedaan waktu antara permintaan pertama (`1081 ms`) dan berikutnya (`87 ms`) wajar terjadi akibat *caching* memori dan koneksi jaringan lokal. Mekanisme pemulihan kegagalan jaringan (`BB-11` dan `BB-12`) terbukti menjaga kenyamanan pengguna karena *state* draf foto serta formulir tidak hilang saat server tidak terjangkau.

Meskipun integrasi teknis berjalan baik, beberapa **keterbatasan ilmiah dan teknis** wajib dinyatakan secara transparan:
1. **Ukuran Sampel Kelas Melanoma (`MEL`) Sangat Kecil:** Pada dataset PAD-UFES-20, kelas `MEL` hanya berjumlah 52 citra (2,26% dari total data) sehingga pada *held-out test split* hanya terdapat **`n = 7` sampel**. Konsekuensinya, perubahan 1 prediksi saja menggeser *Recall* `MEL` sebesar ~14,3%, sehingga metrik `MEL` belum stabil secara statistik.
2. **Penghapusan Kolom Target Leakage (`biopsed`):** Penghapusan kolom `biopsed` (yang bernilai `True` pada 100% kasus kanker di PAD-UFES-20) membuat skor evaluasi tabular tampak lebih moderat, namun keputusan ini mutlak diperlukan agar model tidak melakukan kecurangan statistik (*data leakage*) dan tetap valid digunakan oleh masyarakat awam yang belum menjalani biopsi.
3. **Ketiadaan Kelas Kulit Sehat (*Healthy Skin*):** Karena PAD-UFES-20 hanya memiliki 6 kelas lesi patologis/jinak tanpa kelas kulit normal, foto kulit sehat yang dipindai tetap akan dipetakan ke salah satu dari 6 kelas tersebut (umumnya kelas jinak berisiko rendah seperti `NEV` dengan skor gabungan moderat, sebagaimana terlihat pada uji kamera #2 dan #3).
4. **Domain Gap dan Bias Populasi:** Terdapat perbedaan karakteristik pencitraan antara citra dermatoskopi HAM10000 dan kamera *smartphone* PAD-UFES-20 (*domain gap*). Selain itu, PAD-UFES-20 dikumpulkan dari populasi klinik di Brasil sehingga performa pada variasi warna kulit pengguna Indonesia belum divalidasi secara klinis.
5. **Status Verifikasi 2 Kasus Uji Minor:** Kasus `BB-05` (cabang penolakan izin kamera) dan `BB-06` (tangkapan layar validasi lokasi kosong pada HP fisik) ditandai `PERLU KONFIRMASI` pada lembar uji fisik meski logikanya telah lulus pada pengujian otomatis.

---

## BAB V

## KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

1. Aplikasi *mobile* Android **DermaScan AI** berhasil dirancang dan diimplementasikan menggunakan Flutter dengan *Clean Architecture* tiga lapis (*domain*, *data*, *presentation*), manajemen *state* `flutter_bloc` (`ProfileCubit`, `ScreeningBloc`, `HistoryCubit`), serta dikompilasi menjadi APK *release* (`1.0.0+1`, 53,9 MB) dengan `0` error pada `flutter analyze` dan `59/59` pengujian otomatis Flutter lulus.
2. Integrasi akuisisi foto (kamera dan galeri dengan kompresi < 5 MB), formulir gejala klinis, dan komunikasi `dio` *multipart/form-data* ke server FastAPI *stateless* (`38/38` `pytest` lulus, 0 file foto ditulis ke disk server) berhasil dijalankan bersama mekanisme pemulihan error jaringan (*Coba Lagi* tanpa menghapus draf).
3. Basis data lokal SQLite 5 tabel berbentuk 3NF (`sqflite`) dengan `PRAGMA foreign_keys = ON` dan transaksi atomik berhasil mendukung arsitektur *offline-first* sehingga fitur profil, daftar riwayat, detail skrining, catatan pribadi, linimasa pemantauan lesi (`lesion_group_id`), serta penghapusan riwayat berjalan 100% pada Mode Pesawat.
4. Model **Multimodal Late Fusion** (CNN MobileNetV2 Two-Stage + LightGBM, bobot `0,50 : 0,50`) yang diintegrasikan mencapai **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`**, dan **Mean Cancer Recall `0,6963`** pada *held-out test split* PAD-UFES-20 (`n = 358`), mengungguli seluruh model unimodal. Pengujian *Black-Box* pada perangkat Android fisik menunjukkan **14 dari 16 kasus uji lulus** dengan latensi inferensi aktual `87–1081 ms` (<= 5 detik) dan alur utama 4 layar (< 60 detik), sementara 2 kasus minor (`BB-05`, `BB-06`) dicatat secara transparan untuk kelengkapan tangkapan layar.

### 5.2 Saran

1. **Penambahan Kelas Kulit Sehat & Validasi Populasi Lokal:** Penelitian lanjutan disarankan menambahkan kelas kulit normal (*healthy skin*) serta melakukan pengumpulan dan validasi data citra lesi kulit pada populasi Indonesia bersama dokter spesialis kulit (Sp.KK/Sp.DVE) guna mengurangi bias populasi dan memperbaiki stabilitas metrik kelas minoritas (`MEL` dan `SCC`).
2. **Inferensi *On-Device* (TensorFlow Lite):** Untuk menghilangkan ketergantungan pada server lokal saat inferensi, model CNN MobileNetV2 dapat dikonversi dan dikuantisasi ke format TensorFlow Lite (`.tflite`) agar proses klasifikasi dapat berjalan langsung di perangkat Android.
3. **Pelengkapan Bukti Pengujian Fisik Pra-Rilis:** Sebelum publikasi atau sidang akhir, disarankan mengambil tangkapan layar khusus cabang penolakan izin kamera (`BB-05`) dan validasi lokasi kosong (`BB-06`) pada Samsung Galaxy A25 5G, serta melakukan pengukuran 10 permintaan beruntun *end-to-end* langsung dari perangkat Android untuk mencatat nilai p95 jaringan Wi-Fi.
4. **Penguatan Keamanan Komunikasi Produksi:** Pada skenario *deployment* publik di luar jaringan lokal, komunikasi HTTP perlu ditingkatkan menggunakan HTTPS (TLS) dengan manajemen sertifikat yang aman serta pembatasan laju permintaan (*rate limiting*) pada *backend* FastAPI.

---

## DAFTAR PUSTAKA

Anjani, I. A. D. P., Bimantoro, F., & Akhyar, H. (2026). Klasifikasi Citra Kelainan Kulit Menggunakan ResNet50 dan MobileNetV2 pada Dataset HAM10000. *Jurnal Teknologi Informasi, Komputer, dan Aplikasinya (JTIKA)*, 8(2), 167–180. https://doi.org/10.29303/jtika.v8i2.612

Esteva, A., Kuprel, B., Novoa, R. A., Ko, J., Swetter, S. M., Blau, H. M., & Thrun, S. (2017). Dermatologist-level classification of skin cancer with deep neural networks. *Nature*, 542(7639), 115–118. https://doi.org/10.1038/nature21056

Herimanto, Dharma, A. S., Amalia, J., Largo, D., & Sihite, C. A. P. (2024). Performance Analysis of MobileNetV3-based Convolutional Neural Network for Facial Skin Disorder Classification. *Jurnal RESTI (Rekayasa Sistem dan Teknologi Informasi)*, 8(6), 701–709. https://doi.org/10.29207/resti.v8i6.5982

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 3146–3154.

Kushartanto, A. I., Fauziah, F., & Aldisa, R. T. (2024). Comparison of CNN and SVM Methods on Web-based Skin Disease Classification Process. *Sinkron: Jurnal dan Penelitian Teknik Informatika*, 8(2), 778–788. https://doi.org/10.33395/sinkron.v8i2.13349

Martin, R. C. (2017). *Clean Architecture: A craftsman's guide to software structure and design*. Prentice Hall.

Pacheco, A. G. C., & Krohling, R. A. (2020). The impact of patient clinical information on automated skin cancer detection. *Computers in Biology and Medicine*, 116, 103545. https://doi.org/10.1016/j.compbiomed.2019.103545

Pacheco, A. G. C., Lima, G. R., Salomão, A. S., Krohling, B., Biral, I. P., de Angelo, G. G., Alves Jr, F. C. R., Esgario, J. G. M., Simora, A. C., Castro, P. B. C., Rodrigues, F. B., Frasson, P. H. L., Krohling, R. A., Knidel, H., Santos, M. C. S., do Espírito Santo, R. B., Macedo, T. L. S. G., Canuto, T. R. P., & de Barros, L. F. S. (2020). PAD-UFES-20: A skin lesion dataset composed of patient data and clinical images collected from smartphones. *Data in Brief*, 32, 106221. https://doi.org/10.1016/j.dib.2020.106221

Rizqya, A. I., Anggadimas, N. M., & Misdram, M. (2025). Deteksi Penyakit Kulit dengan Metode Convolutional Neural Network Menggunakan Arsitektur VGG19. *Jurnal Teknologi Terpadu*, 11(2), 87–93. https://doi.org/10.54914/jtt.v11i2.1900

Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474

Sari, D. P., & Irawan, B. (2026). Implementasi CNN MobileNetV2 untuk Klasifikasi Kanker Kulit Dermatoskopi Digital Medis. *RIGGS: Journal of Artificial Intelligence and Digital Business*, 4(4), 14959–14968. https://doi.org/10.31004/riggs.v4i4.6050

Tschandl, P., Rosendahl, C., & Kittler, H. (2018). The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions. *Scientific Data*, 5(1), 180161. https://doi.org/10.1038/sdata.2018.161
