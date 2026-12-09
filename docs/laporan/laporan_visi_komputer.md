# LAPORAN TUGAS AKHIR MATA KULIAH VISI KOMPUTER

**Judul Proyek:**
**Klasifikasi Citra Penyakit Kulit Menggunakan Convolutional Neural Network (MobileNetV2) dengan Two-Stage Transfer Learning dan Integrasi Multimodal pada Aplikasi DermaScan AI**

| Keterangan | Detail |
|---|---|
| **Mata Kuliah** | Visi Komputer |
| **Dosen Pengampu** | Rosena Shintabella, S.T., M.Kom. |
| **Kelompok / Kelas** | Kelompok 9 — Kelas D4RPL.C |
| **Anggota Tim** | 1. Irwan Afandi (2305066)<br>2. Nurmala Rahmawati (2305077)<br>3. Tiara Sifani (2305084) |
| **Program Studi** | D4 Rekayasa Perangkat Lunak |
| **Jurusan** | Teknik Informatika |
| **Institusi** | Politeknik Negeri Indramayu |
| **Tahun** | 2026 |

*(Catatan Format Dokumen Word: Sesuai ketentuan mata kuliah Visi Komputer, saat menyalin ke `.docx` atur kertas A4, margin kiri 4 cm / kanan-atas-bawah 3 cm, font Times New Roman — Judul Bab 16 pt Bold, Subjudul 12 pt Bold, Isi 12 pt, spasi 1,5.)*

---

## BAB I

## PENDAHULUAN

### 1.1 Latar Belakang

Kulit merupakan organ terluar tubuh manusia yang paling rentan terpapar radiasi ultraviolet, polusi, serta faktor patologis yang memicu berbagai kelainan mulai dari lesi jinak hingga keganasan kulit (*skin cancer*). Kanker kulit seperti *Basal Cell Carcinoma* (BCC), *Squamous Cell Carcinoma* (SCC), dan *Melanoma* (MEL) membutuhkan deteksi dini agar tindakan medis dapat dilakukan sebelum sel ganas menyebar lebih luas. Namun, keterbatasan akses terhadap dokter spesialis kulit (Sp.KK/Sp.DVE) dan kemiripan morfologi antar-lesi sering membuat masyarakat kesulitan mengenali tanda peringatan awal secara mandiri.

Pemanfaatan bidang **Visi Komputer (*Computer Vision*)** dan *Deep Learning*, khususnya *Convolutional Neural Network* (CNN), telah membawa kemajuan signifikan dalam analisis citra dermatologi otomatis, bahkan mencapai kinerja klasifikasi kanker kulit yang kompetitif dengan dokter spesialis kulit (Esteva et al., 2017). Sejumlah penelitian terbaru juga membuktikan efektivitas berbagai arsitektur CNN seperti VGG19, ResNet50, MobileNetV2, dan MobileNetV3 dalam mengklasifikasikan citra kelainan kulit baik pada dataset dermatoskopi maupun citra wajah, serta keunggulannya dibandingkan metode konvensional seperti SVM (Anjani et al., 2026; Herimanto et al., 2024; Kushartanto et al., 2024; Rizqya et al., 2025; Sari & Irawan, 2026). Pada lingkungan klinis, citra lesi kulit biasanya diambil menggunakan alat dermatoskopi beresolusi tinggi dengan pencahayaan terpolarisasi dan pembesaran optik seragam, sebagaimana tersedia pada dataset HAM10000 (Tschandl et al., 2018). Akan tetapi, masyarakat umum di luar fasilitas medis hanya memiliki kamera *smartphone* biasa untuk memotret kelainan kulit mereka.

Penggunaan kamera *smartphone* memunculkan tantangan visi komputer yang jauh lebih kompleks dibandingkan citra dermatoskopi. Citra yang diambil melalui kamera ponsel sangat dipengaruhi oleh pencahayaan ruangan yang tidak merata, bayangan, sudut pengambilan gambar, jarak fokus yang bervariasi, refleksi kulit, rambut, serta *noise* latar belakang. Selain itu, banyak penyakit kulit memiliki kemiripan visual tinggi (*inter-class similarity*)—misalnya bercak kemerahan bersisik pada *Actinic Keratosis* (ACK) yang menyerupai karsinoma sel skuamosa (SCC), atau lesi berpigmen gelap pada *Seborrheic Keratosis* (SEK) yang kerap menyerupai *Melanoma* (MEL).

Tantangan tersebut diperparah oleh fenomena ***domain gap*** antara citra dermatoskopi (HAM10000, 10.015 citra) dan citra klinis kamera *smartphone* (PAD-UFES-20, 2.298 citra; Pacheco et al., 2020). Melatih CNN secara langsung (*direct transfer learning* dari bobot umum ImageNet) pada dataset *smartphone* berukuran kecil seperti PAD-UFES-20 rentan mengalami *overfitting* dan menghasilkan sensitivitas rendah pada kelas kanker minoritas. Pendekatan **Two-Stage Transfer Learning**—yakni melakukan *pre-training* arsitektur ringan **MobileNetV2** (Sandler et al., 2018) terlebih dahulu pada HAM10000 agar model mempelajari representasi tekstur dan warna dermatologi sebelum dilakukan *fine-tuning* pada PAD-UFES-20—menawarkan solusi untuk menjembatani keterbatasan data *smartphone* tersebut.

Lebih jauh lagi, karena analisis visual tunggal tetap memiliki keterbatasan terhadap *noise* kamera *smartphone*, penggabungan probabilitas keluaran CNN MobileNetV2 dengan model klasifikasi data gejala klinis tabular (*LightGBM*; Ke et al., 2017) melalui **Multimodal Late Fusion** terbukti mampu mengoreksi ambiguitas visual dan meningkatkan ketepatan deteksi kanker kulit (Pacheco & Krohling, 2020). Seluruh model visi komputer dan multimodal tersebut diintegrasikan pada aplikasi *mobile* Android **DermaScan AI** melalui REST API FastAPI *stateless* sebagai alat bantu skrining awal (triase), bukan alat diagnosis medis resmi pengganti dokter.

### 1.2 Rumusan Masalah

Berdasarkan uraian latar belakang di atas, rumusan masalah pada penelitian ini adalah:
1. Bagaimana merancang *pipeline* pra-pemrosesan citra (konversi RGB, *resize* bilinear $224 \times 224$, normalisasi MobileNetV2 $[-1, 1]$, dan augmentasi khusus data latih) serta pemisahan data *anti-leakage* berbasis `lesion_id` (HAM10000) dan `patient_id` (PAD-UFES-20)?
2. Bagaimana kinerja arsitektur **MobileNetV2** pada tahap *pre-training* Stage 1 di dataset dermatoskopi HAM10000 (7 kelas)?
3. Seberapa besar peningkatan kinerja pendekatan **CNN Two-Stage Transfer Learning** (HAM10000 -> PAD-UFES-20) dibandingkan pendekatan *baseline* **CNN Direct** (ImageNet -> PAD-UFES-20) pada klasifikasi 6 kelas citra *smartphone* PAD-UFES-20?
4. Bagaimana kontribusi penggabungan **Multimodal Late Fusion** (CNN Stage 2 + LightGBM) terhadap peningkatan metrik evaluasi (*Accuracy, Precision, Recall, Macro F1*, dan *Mean Cancer Recall*) serta stabilitas prediksi pada pengujian foto *smartphone* langsung di aplikasi DermaScan AI?

### 1.3 Batasan Masalah

Batasan masalah yang ditetapkan pada penelitian ini meliputi:
1. **Perbedaan Domain Citra (*Domain Gap*):** Tahap *pre-training* menggunakan citra dermatoskopi HAM10000 (7 kelas), sedangkan tahap *fine-tuning* dan pengujian menggunakan citra kamera *smartphone* PAD-UFES-20 (6 kelas kanonis: `ACK`, `BCC`, `MEL`, `NEV`, `SCC`, `SEK`).
2. **Ketiadaan Kelas Kulit Sehat & Sampel Minoritas Kecil:** Dataset PAD-UFES-20 tidak memiliki kelas **kulit sehat/normal** (*healthy skin*), dan kelas `MEL` hanya terdiri atas 52 citra (split uji `n = 7`) sehingga metrik `MEL` belum stabil secara statistik.
3. **Keterbatasan Komputasi Pelatihan:** Pelatihan CNN dijalankan pada lingkungan CPU menggunakan profil terkalibrasi `cpu_fast` dengan *cache* citra $224 \times 224$ untuk menjaga efisiensi waktu dan mencegah *overfitting* melalui *EarlyStopping*.
4. **Bukan Alat Diagnosis Medis:** Aplikasi DermaScan AI dirancang khusus sebagai sistem skrining awal (triase risiko) berbasis AI, bukan pengganti pemeriksaan histopatologi maupun diagnosis resmi dokter spesialis kulit.

### 1.4 Tujuan Penelitian

Tujuan dari penelitian ini adalah:
1. Mengimplementasikan *pipeline* pengolahan citra digital dan pemisahan *anti-leakage* yang konsisten antara lingkungan pelatihan *offline* dan layanan inferensi FastAPI *in-memory*.
2. Melatih dan mengevaluasi *backbone* CNN **MobileNetV2** pada Stage 1 (HAM10000, 7 kelas) menggunakan *class weighting* dan augmentasi citra.
3. Membandingkan secara empiris performa **CNN Direct (ImageNet -> PAD-UFES-20)**, **CNN Two-Stage (HAM10000 -> PAD-UFES-20)**, dan **Multimodal Late Fusion (CNN Stage 2 + LightGBM)** pada *held-out test split* PAD-UFES-20 (`n = 358`).
4. Mengintegrasikan model CNN dan *Multimodal Fusion* ke dalam aplikasi Android DermaScan AI serta memverifikasi kinerja inferensi nyata menggunakan foto galeri dan kamera *smartphone* fisik.

### 1.5 Manfaat Penelitian

1. **Manfaat Akademik/Ilmiah:** Memberikan bukti empiris perbandingan *Direct Transfer Learning*, *Two-Stage Transfer Learning* lintas domain (dermatoskopi ke *smartphone*), dan *Multimodal Late Fusion* pada klasifikasi lesi kulit.
2. **Manfaat Teknis Visi Komputer:** Menyediakan arsitektur prapemrosesan citra yang ringan, deterministik, dan bebas kebocoran data (*anti-leakage* per `lesion_id`/`patient_id`) menggunakan arsitektur efisien MobileNetV2.
3. **Manfaat Praktis bagi Masyarakat:** Menghadirkan alat bantu skrining awal berbasis foto *smartphone* dan gejala klinis yang cepat (< 1,1 detik) untuk mendorong deteksi dini dan konsultasi tepat waktu ke dokter kulit.
4. **Manfaat bagi Penelitian Lanjutan:** Menyajikan dokumentasi transparan atas kurva pelatihan, *Confusion Matrix*, dan keterbatasan *domain gap* sebagai acuan pengembangan sistem dermatologi berbasis visi komputer berikutnya.

---

## BAB II

## TEORI DASAR

### 2.1 Pengolahan Citra Digital dan Visi Komputer pada Dermatologi

**Citra digital** adalah representasi diskret dua dimensi dari intensitas cahaya yang direpresentasikan sebagai matriks piksel berukuran $H \times W \times C$, di mana $H$ adalah tinggi, $W$ adalah lebar, dan $C$ adalah jumlah kanal warna (pada citra RGB berwarna, $C = 3$ dengan nilai intensitas 8-bit pada rentang $[0, 255]$). **Visi Komputer (*Computer Vision*)** merupakan disiplin ilmu yang memungkinkan komputer mengekstraksi informasi semantik tingkat tinggi dari citra digital untuk melakukan tugas seperti deteksi objek, segmentasi, dan klasifikasi.

Dalam dermatologi digital, pendekatan klasifikasi citra tradisional sebelumnya bergantung pada ekstraksi fitur manual (*hand-crafted features*) seperti *Histogram of Oriented Gradients* (HOG), fitur tekstur *Gray-Level Co-Occurrence Matrix* (GLCM), atau aturan morfologi ABCD (*Asymmetry, Border, Color, Diameter*) yang diproses dengan pustaka pengolahan citra seperti OpenCV atau Pillow (PIL). Namun, ekstraksi fitur manual sangat rentan gagal ketika menghadapi variasi pencahayaan, rambut, bayangan, serta perbedaan skala pada foto kamera *smartphone*. Pendekatan *Deep Learning* berbasis *Convolutional Neural Network* (CNN) mengatasi keterbatasan tersebut dengan mempelajari hierarki filter visual secara otomatis dari data latih (*end-to-end representation learning*).

### 2.2 Convolutional Neural Network (CNN)

*Convolutional Neural Network* (CNN) adalah arsitektur jaringan saraf tiruan yang dirancang khusus untuk data berstruktur spasial seperti citra. Komponen utama CNN meliputi:
1. **Lapisan Konvolusi (*Convolutional Layer*):** Menerapkan sekumpulan kernel/filter berukuran kecil (misalnya $3 \times 3$) yang digeser (*sliding window*) melintasi citra masukan untuk menghasilkan *feature map* yang menangkap tepi, gradasi warna, hingga pola tekstur lesi kulit.
2. **Fungsi Aktivasi ReLU / ReLU6:** Memperkenalkan non-linearitas agar jaringan mampu memodelkan hubungan visual kompleks. MobileNetV2 secara spesifik menggunakan $\text{ReLU6}(x) = \min(\max(0, x), 6)$ agar stabil pada komputasi presisi rendah.
3. **Pooling dan GlobalAveragePooling2D (GAP):** Mengurangi dimensi spasial *feature map* untuk menurunkan jumlah parameter dan meningkatkan ketahanan terhadap pergeseran posisi lesi. *GlobalAveragePooling2D* merata-ratakan setiap *feature map* spasial menjadi satu skalar sehingga secara drastis menekan risiko *overfitting* dibandingkan lapisan *Flatten* tradisional.
4. **Dropout:** Teknik regularisasi yang secara acak menonaktifkan sebagian neuron (pada penelitian ini laju `0,30` di Stage 1 dan `0,35` di Stage 2) selama pelatihan agar jaringan tidak bergantung berlebihan pada subset fitur tertentu.
5. **Lapisan Keluaran Softmax Multi-Kelas:** Mengubah vektor *logit* $z_k$ dari $K$ kelas penyakit menjadi distribusi probabilitas yang berjumlah 1:

$$\text{Softmax}(z_k) = \frac{e^{z_k}}{\sum_{j=1}^{K} e^{z_j}}, \quad k \in \{1, \dots, K\}$$

### 2.3 Arsitektur MobileNetV2

**MobileNetV2** (Sandler et al., 2018) merupakan arsitektur CNN modern yang dirancang agar efisien secara komputasi dan ukuran memori namun tetap akurat untuk aplikasi *mobile* dan inferensi CPU. Dua inovasi inti pada MobileNetV2 adalah:
1. **Depthwise Separable Convolution:** Memecah operasi konvolusi standar menjadi dua langkah terpisah, yaitu *depthwise convolution* (satu filter spasial per kanal masukan) diikuti *pointwise convolution* ($1 \times 1$ untuk menggabungkan kanal). Dekomposisi ini mengurangi jumlah operasi perkalian-penjumlahan (*FLOPs*) dan jumlah parameter secara drastis dibandingkan konvolusi standar.
2. **Inverted Residuals dan Linear Bottlenecks:** Berbeda dari blok *residual* klasik yang menyempitkan lalu melebarkan kanal, MobileNetV2 memperluas dimensi kanal terlebih dahulu dengan konvolusi $1 \times 1$, menerapkan *depthwise convolution* $3 \times 3$, lalu memproyeksikan kembali ke dimensi *bottleneck* yang sempit menggunakan lapisan linear (tanpa ReLU pada *bottleneck* akhir) agar informasi fitur visual halus tidak hilang.

### 2.4 Transfer Learning dan Two-Stage Fine-Tuning

*Transfer Learning* memanfaatkan bobot representasi visual yang telah dipelajari pada dataset sumber berukuran besar untuk mempercepat konvergensi dan meningkatkan generalisasi pada dataset target berukuran kecil. Pada penelitian ini diterapkan **Two-Stage Transfer Learning** lintas domain:
- **Stage 1 (Adaptasi Domain Dermatologi):** Bobot awal ImageNet pada MobileNetV2 diadaptasikan terlebih dahulu ke dataset dermatoskopi **HAM10000** (10.015 citra, 7 kelas) melalui dua fase: *Phase A* (melatih kepala klasifikasi dengan *backbone* dibekukan pada `lr = 1e-3`) dan *Phase B* (*fine-tuning* 30 lapisan terakhir *backbone* pada `lr = 1e-4`).
- **Stage 2 (Adaptasi ke Citra Smartphone):** *Backbone* hasil Stage 1 dimuat kembali, dipasangi kepala klasifikasi baru 6 kelas kanonis PAD-UFES-20, lalu dilatih ulang dengan protokol dua fase yang sama (*Phase A* beku -> *Phase B* buka 30 lapisan terakhir) disertai *EarlyStopping* yang memantau `val_loss`.

### 2.5 Augmentasi Citra dan Class Weighting

Untuk memperkaya variasi geometris dan fotometris citra *smartphone* tanpa mengubah label kelas, diterapkan **augmentasi citra khusus pada data latih** (tidak pernah diterapkan pada *validation* maupun *test*), meliputi pembalikan horizontal dan vertikal (*horizontal/vertical flip*), rotasi acak hingga $\pm 20^\circ$, perbesaran (*zoom*) hingga $15\%$, serta variasi kecerahan ($\pm 0{,}1$) dan kontras ($[0{,}9, 1{,}1]$).

Untuk menangani ketidakseimbangan kelas ekstrem pada HAM10000 (kelas `nv` 6.705 citra vs `df` 115 citra) dan PAD-UFES-20 (kelas `BCC` 845 citra vs `MEL` 52 citra), digunakan **`class_weight = 'balanced'`** pada fungsi kerugian *sparse categorical cross-entropy* sehingga kesalahan pada kelas minoritas mendapat penalti proporsional lebih besar.

### 2.6 Metrik Evaluasi Klasifikasi Medis

Evaluasi sistem visi komputer medis tidak cukup hanya melihat *Overall Accuracy*, melainkan wajib menganalisis:
- **Confusion Matrix:** Matriks $K \times K$ yang memetakan prediksi model terhadap label aktual untuk mengidentifikasi pola salah klasifikasi antar-penyakit (misalnya `SCC` yang tertukar dengan `ACK` atau `BCC`).
- **Precision, Recall (Sensitivity), dan F1-Score per Kelas:** *Recall* pada kelas kanker (`MEL`, `BCC`, `SCC`) merupakan metrik keamanan klinis paling kritis karena mencerminkan proporsi kasus ganas yang berhasil terdeteksi.
- **Macro F1-Score dan Balanced Accuracy:** Rata-rata *F1-Score* dan *Recall* tanpa bobot antar-kelas sehingga kelas minoritas seperti `MEL` dan `SCC` memiliki bobot evaluasi yang setara dengan kelas mayoritas.
- **Mean Cancer Recall:** Rata-rata *Recall* pada tiga kelas kanker kulit ($\frac{1}{3}[\text{Recall}_{\text{MEL}} + \text{Recall}_{\text{BCC}} + \text{Recall}_{\text{SCC}}]$).

---

## BAB III

## METODE PENELITIAN

### 3.1 Alur Pipeline Two-Stage Transfer Learning dan Multimodal Fusion

Diagram alur berikut menggambarkan keseluruhan *pipeline* visi komputer mulai dari validasi dua dataset, pembuatan *cache* citra $224 \times 224$, pelatihan Stage 1 dan Stage 2 (beserta eksperimen pembanding CNN Direct), kalibrasi *Multimodal Late Fusion*, hingga ekspor ke *backend* FastAPI.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#F8FAFC', 'primaryBorderColor': '#1E293B', 'primaryTextColor': '#0F172A', 'lineColor': '#334155', 'fontFamily': 'Times New Roman'}}}%%
flowchart TD
    S(["Mulai"]) --> PREP{{"Setup Konfigurasi & Profil cpu_fast<br/>SEED=42, Input 224x224, Batch=32"}}
    PREP --> DB_DS[("Dataset HAM10000 (10.015 citra, 7 kelas)<br/>& PAD-UFES-20 (2.298 citra, 6 kelas)")]
    DB_DS --> SPLIT[["Anti-Leakage StratifiedGroupKFold<br/>HAM: lesion_id | PAD: patient_id (overlap=0)"]]
    SPLIT --> PRE["Prapemrosesan & Cache 224x224<br/>PIL RGB -> Bilinear -> preprocess_input [-1,1]"]
    PRE --> S1[["Stage 1: Pre-Training MobileNetV2 (HAM10000)<br/>Augmentasi Train + Class Weight<br/>Phase A (3 ep) -> Phase B Unfreeze 30 Layer (4 ep)"]]
    S1 --> BB[("Simpan Backbone Dermatologi<br/>mobilenetv2_ham10000_backbone.keras")]
    BB --> M_B[["Model B: CNN Two-Stage (PAD-UFES-20)<br/>Head 6 Kelas + Dropout 0.35 (Phase A 6 ep -> Phase B 10 ep)"]]
    PRE --> M_A[["Model A Baseline: CNN Direct<br/>ImageNet -> PAD-UFES-20 (tanpa Stage 1)"]]
    M_B --> FUS["Kalibrasi Multimodal Late Fusion di Val (n=308)<br/>CNN Stage 2 + LightGBM (w_cnn=0.50, w_lgbm=0.50)"]
    M_A --> EVAL
    FUS --> EVAL["Evaluasi Final Held-Out Test (n=358)<br/>CM 300 DPI, Per-Class Metrics & Parity Check"]
    EVAL --> DEC{"Paritas & performa<br/>memenuhi target?"}
    DEC -->|Tidak| M_B
    DEC -->|Ya| EXP[("Ekspor mobilenetv2.keras (21,8 MB)")]
    EXP --> API[["Integrasi FastAPI Stateless -> DermaScan AI"]]
    API --> OUT[/"Keluaran: Top-3 Prediksi Visual & Fusion"/]
    OUT --> E(["Selesai"])
```

*Gambar 3.1 Flowchart Pipeline Two-Stage Transfer Learning MobileNetV2 dan Multimodal Late Fusion (Simbol ISO/ANSI)*

### 3.2 Penjelasan Dataset Citra dan Pemisahan Anti-Leakage

1. **HAM10000 (Tschandl et al., 2018):** Terdiri atas **10.015 citra dermatoskopi** (`0` gambar hilang, `0` duplikat `image_id`) dalam 7 kelas: `nv` (6.705), `mel` (1.113), `bkl` (1.099), `bcc` (514), `akiec` (327), `vasc` (142), dan `df` (115). Pemisahan data dilakukan berdasarkan **`lesion_id`** (`overlap = 0`) agar berbagai foto dari lesi yang sama tidak bocor ke himpunan validasi. Pada profil `cpu_fast`, data latih Stage 1 dibatasi maksimal `1.500` citra per kelas (`train_samples = 4.159`, `val_samples = 2.014`) untuk menekan dominasi ekstrem kelas `nv` sekaligus mempercepat waktu latih.
2. **PAD-UFES-20 (Pacheco et al., 2020):** Terdiri atas **2.298 citra klinis kamera *smartphone*** (`0` gambar hilang, `0` duplikat `img_id`) dalam 6 kelas kanonis: `BCC` (845; 36,77%), `ACK` (730; 31,77%), `NEV` (244; 10,62%), `SEK` (235; 10,23%), `SCC` (192; 8,36%), dan `MEL` (52; 2,26%). Pemisahan data dilakukan berdasarkan **`patient_id`** (`overlap = 0`) menjadi `train` (`1.632` citra), `val` (`308` citra), dan `test` (`358` citra) dengan jaminan seluruh 6 kelas hadir di setiap split.

### 3.3 Pra-Pemrosesan Citra, Augmentasi, dan Strategi Fine-Tuning

Agar tidak terjadi selisih numerik (*training-serving skew*) antara pelatihan *offline* dan inferensi *online*, fungsi prapemrosesan citra diseragamkan secara identik *bit-for-bit* pada `ai_pipeline/src/common/preprocess_image.py` dan `backend_api/app/services/cnn_service.py`:
1. Membaca berkas citra dan mengonversi ruang warna ke **RGB** menggunakan Pillow (`PIL.Image`).
2. Mengubah ukuran spasial menjadi **$224 \times 224$ piksel** menggunakan interpolasi **Bilinear**.
3. Mengonversi ke larik `float32` dan menerapkan normalisasi baku **`tf.keras.applications.mobilenet_v2.preprocess_input`** yang memetakan rentang piksel $[0, 255]$ ke $[-1, 1]$.
4. Pada sisi server FastAPI, seluruh proses di atas dijalankan langsung di RAM via `io.BytesIO` (0 berkas ditulis ke disk).

Pada tahap pelatihan, augmentasi citra (*horizontal/vertical flip*, rotasi $\pm 20^\circ$, *zoom* $0{,}15$, *brightness* $\pm 0{,}1$, *contrast* $[0{,}9, 1{,}1]$) diterapkan secara dinamis **hanya pada split `train`**. Strategi pelatihan dua fase (*frozen backbone* -> *unfreeze 30 lapisan terakhir*) dengan *optimizer* Adam dan *EarlyStopping* (`patience = 3` di Stage 1; `patience = 5` di Stage 2) menjaga agar bobot fitur tingkat rendah dari prapelatihan tidak rusak oleh gradien besar pada awal pelatihan.

---

## BAB IV

## HASIL DAN PEMBAHASAN

### 4.1 Hasil Evaluasi Stage 1: Pre-Training MobileNetV2 pada HAM10000

Pelatihan Stage 1 pada HAM10000 (`cpu_fast`, durasi `10,31 menit`) menghasilkan **Val Accuracy `74,63%`**, **Val Macro F1 `0,5413`**, dan **Val Balanced Accuracy `0,6053`** pada *validation split* (`n = 2.014`). Rincian per kelas berdasarkan `ai_pipeline/outputs/tables/metrics_cnn_ham10000_val.csv` disajikan pada Tabel 4.1.

**Tabel 4.1 Metrik Per Kelas Stage 1 — MobileNetV2 pada HAM10000 Validation Split (`n = 2.014`)**

| Kelas (`dx`) | Support (`n`) | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `akiec` | 68 | 0.3830 | 0.5294 | 0.4444 |
| `bcc` | 100 | 0.4795 | 0.7000 | 0.5691 |
| `bkl` | 205 | 0.5918 | 0.4244 | 0.4943 |
| `df` | 22 | 0.3500 | 0.3182 | 0.3333 |
| `mel` | 222 | 0.4391 | 0.5360 | 0.4828 |
| `nv` | 1.363 | 0.9101 | 0.8467 | 0.8772 |
| `vasc` | 34 | 0.4412 | 0.8824 | 0.5882 |

*Backbone* Stage 1 (`mobilenetv2_ham10000_backbone.keras`) menunjukkan kemampuan ekstraksi fitur lesi kulit yang solid, terutama pada `nv` (F1 `0,8772`), `vasc` (Recall `88,24%`), `bcc` (Recall `70,00%`), dan `mel` (Recall `53,60%`). Kurva pelatihan dan *Confusion Matrix* Stage 1 ditampilkan pada Gambar 4.1 dan Gambar 4.2.

![Gambar 4.1 Kurva Pelatihan Stage 1 MobileNetV2 pada HAM10000](../../ai_pipeline/outputs/figures/cnn_stage1_curves.png)

*Gambar 4.1 Kurva Pelatihan Stage 1 MobileNetV2 pada HAM10000*

![Gambar 4.2 Confusion Matrix Stage 1 MobileNetV2 pada HAM10000 Validation Split (n = 2.014)](../../ai_pipeline/outputs/figures/cm_cnn_ham10000.png)

*Gambar 4.2 Confusion Matrix Stage 1 MobileNetV2 pada HAM10000 Validation Split (n = 2.014)*

### 4.2 Perbandingan Model A (CNN Direct) vs Model B (CNN Two-Stage) vs Multimodal Fusion

Untuk menguji efektivitas *Two-Stage Transfer Learning* dan penggabungan multimodal pada citra *smartphone* PAD-UFES-20, dilakukan evaluasi pada *held-out test split* (`n = 358`, `patient_id` *overlap* = 0). Tabel 4.2 menyajikan perbandingan menyeluruh berdasarkan `ai_pipeline/outputs/tables/metrics_cnn_fusion_comparison.md`.

**Tabel 4.2 Perbandingan Model A (CNN Direct), Model B (CNN Two-Stage), LightGBM, dan Multimodal Late Fusion (`n = 358`)**

| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Model A:** CNN Direct (ImageNet -> PAD) | 0.5978 | 0.4951 | 0.4996 | 0.2857 | 0.6042 | 0.3429 | 0.4109 |
| **Model B:** CNN Two-Stage (HAM10000 -> PAD) | 0.6536 | 0.5533 | 0.5628 | **0.7143** | 0.8403 | 0.2571 | 0.6039 |
| LightGBM (9 Fitur Gejala Klinis) | 0.7207 | 0.6234 | 0.6456 | 0.4286 | 0.7847 | **0.5714** | 0.5949 |
| **Multimodal Late Fusion (`w_cnn=0.50, w_lgbm=0.50`)** | **0.7654** | **0.6880** | **0.6963** | **0.7143** | **0.8889** | 0.4857 | **0.6963** |

Dari Tabel 4.2 terlihat dua temuan eksperimental utama:
1. **Keunggulan Two-Stage Transfer Learning (Model B vs Model A):** Inisialisasi bobot dari *backbone* dermatologi HAM10000 meningkatkan **Test Accuracy sebesar `+5,58%`** (`59,78% -> 65,36%`), **Test Macro F1 sebesar `+0,0582`** (`0,4951 -> 0,5533`), dan **Mean Cancer Recall sebesar `+19,30%`** (`41,09% -> 60,39%`). Secara khusus, *Recall* `MEL` melonjak dari `28,57%` (2/7) menjadi `71,43%` (5/7) dan *Recall* `BCC` meningkat dari `60,42%` menjadi `84,03%`. Hal ini membuktikan bahwa prapelatihan pada citra dermatoskopi HAM10000 tetap mentransfer representasi tekstur dan pigmentasi lesi yang berguna ke domain kamera *smartphone*.
2. **Keunggulan Multimodal Late Fusion:** Walaupun CNN Two-Stage unggul kuat pada deteksi visual `MEL` (`71,43%`) dan `BCC` (`84,03%`), model visual tunggal masih kesulitan pada `SCC` (`Recall 25,71%`) yang secara visual sangat mirip dengan `ACK` dan `BCC`. Ketika digabungkan dengan LightGBM (`w_cnn = 0,50, w_lgbm = 0,50`), seluruh metrik puncak tercapai: **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`**, **Test Balanced Accuracy `0,6963`**, dan **Mean Cancer Recall `0,6963`**, dengan *Recall* `SCC` meningkat hampir dua kali lipat dari `25,71%` menjadi `48,57%` serta *Recall* `BCC` naik ke `88,89%`.

### 4.3 Evaluasi Per Kelas dan Analisis Kelas Berisiko Tinggi

Tabel 4.3 dan Tabel 4.4 menyajikan perbandingan metrik per kelas antara **CNN Two-Stage** (`metrics_cnn_stage2_per_class.csv`) dan **Multimodal Late Fusion** (`metrics_fusion_per_class.csv`) pada *held-out test split* (`n = 358`).

**Tabel 4.3 Metrik Per Kelas — CNN Two-Stage (Model B, `n = 358`)**

| Kelas | Support (`n`) | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `ACK` | 100 | 0.6907 | 0.6700 | 0.6802 |
| `BCC` | 144 | 0.7076 | 0.8403 | 0.7683 |
| `MEL` | 7 | 0.4545 | 0.7143 | 0.5556 |
| `NEV` | 39 | 0.7619 | 0.4103 | 0.5333 |
| `SCC` | 35 | 0.3750 | 0.2571 | 0.3051 |
| `SEK` | 33 | 0.4706 | 0.4848 | 0.4776 |

**Tabel 4.4 Metrik Per Kelas — Multimodal Late Fusion (`w_cnn=0.50, w_lgbm=0.50`, `n = 358`)**

| Kelas | Support (`n`) | Precision | Recall | F1-Score | Peningkatan F1 vs CNN Two-Stage |
|---|---:|---:|---:|---:|---:|
| `ACK` | 100 | 0.7917 | 0.7600 | 0.7755 | `+0.0953` |
| `BCC` | 144 | 0.8205 | 0.8889 | 0.8533 | `+0.0850` |
| `MEL` | 7 | 0.5000 | 0.7143 | 0.5882 | `+0.0326` |
| `NEV` | 39 | 0.7941 | 0.6923 | 0.7397 | **`+0.2064`** |
| `SCC` | 35 | 0.5484 | 0.4857 | 0.5152 | **`+0.2101`** |
| `SEK` | 33 | 0.6774 | 0.6364 | 0.6562 | `+0.1786` |

**Analisis Kelas Berisiko Tinggi (`BCC`, `MEL`, `SCC`):**
- **`BCC` (`n = 144`):** Menjadi kelas kanker dengan performa paling stabil (*Precision* `82,05%`, *Recall* `88,89%`, F1 `0,8533`) karena didukung jumlah sampel latih yang besar serta pola visual tepi mengilap/ulserasi yang diperkuat gejala perdarahan dan pertumbuhan lesi.
- **`MEL` (`n = 7`):** Mencapai *Recall* `71,43%` (5 dari 7 kasus terdeteksi) dan *Precision* meningkat dari `45,45%` (CNN tunggal) menjadi `50,00%` (Fusion).
- **`SCC` (`n = 35`):** Merupakan kelas tersulit bagi CNN murni (*Recall* `25,71%`, F1 `0,3051`) karena kemiripan visual tinggi dengan `ACK` dan `BCC`; penggabungan gejala klinis meningkatkan F1 `SCC` sebesar `+0,2101` menjadi `0,5152`, namun masih menyisakan ruang perbaikan di masa mendatang.

**Visualisasi Kurva Pelatihan dan Confusion Matrix Stage 2 serta Multimodal Fusion:**

![Gambar 4.3 Kurva Pelatihan Model A — CNN Direct (ImageNet ke PAD-UFES-20)](../../ai_pipeline/outputs/figures/cnn_direct_curves.png)

*Gambar 4.3 Kurva Pelatihan Model A — CNN Direct (ImageNet ke PAD-UFES-20)*

![Gambar 4.4 Confusion Matrix Model A — CNN Direct pada Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_cnn_direct_pad_ufes.png)

*Gambar 4.4 Confusion Matrix Model A — CNN Direct pada Test Split PAD-UFES-20 (n = 358)*

![Gambar 4.5 Kurva Pelatihan Model B — CNN Two-Stage (HAM10000 ke PAD-UFES-20)](../../ai_pipeline/outputs/figures/cnn_stage2_curves.png)

*Gambar 4.5 Kurva Pelatihan Model B — CNN Two-Stage (HAM10000 ke PAD-UFES-20)*

![Gambar 4.6 Confusion Matrix Model B — CNN Two-Stage pada Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_cnn_pad_ufes.png)

*Gambar 4.6 Confusion Matrix Model B — CNN Two-Stage pada Test Split PAD-UFES-20 (n = 358)*

![Gambar 4.7 Confusion Matrix Multimodal Late Fusion pada Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_fusion_pad_ufes.png)

*Gambar 4.7 Confusion Matrix Multimodal Late Fusion pada Test Split PAD-UFES-20 (n = 358)*

### 4.4 Verifikasi Inferensi Aktual pada Perangkat Smartphone Fisik

Model `mobilenetv2.keras` (21,8 MB) beserta artefak LightGBM dan *fusion* telah diuji langsung pada perangkat Android fisik **Samsung Galaxy A25 5G (Android 16)** melalui APK *release* DermaScan AI yang terhubung ke server FastAPI mode *real* (`http://10.28.91.44:8000`, tercatat pada `docs/blackbox_test_sheet.md` dan `docs/screenshots/testing manual/`):
1. **Uji Foto Galeri — Lesi Berisiko Tinggi (Gambar 4.8):** Pada foto lesi kulit di punggung dengan 6/6 gejala klinis bernilai `Ya`, CNN memberikan keyakinan `58,17%` dan LightGBM `37,26%` terhadap **`BCC`**, menghasilkan Skor Gabungan **`47,72%`** (*Risiko Tinggi*) dalam **`1081 ms`**.
2. **Uji Foto Kamera Smartphone Langsung — Koreksi Noise Visual (Gambar 4.9):** Ketika pengguna memotret langsung kulit tangan menggunakan kamera HP (dengan *noise* pencahayaan ruangan dan tanpa lesi ganas, hanya keluhan `Gatal: Ya`), probabilitas visual CNN terhadap `NEV` relatif rendah dan terbagi antar-kelas (`25,73%` pada uji #2 dan `20,87%` pada uji #3) akibat *noise* latar belakang kamera *smartphone*. Namun, kontribusi LightGBM (`63,36%`) secara efektif mengoreksi ketidakpastian visual tersebut sehingga *Multimodal Late Fusion* tetap stabil memprediksi **`NEV` (*Risiko Rendah*)** dengan skor **`44,55%`** (`714 ms`) dan **`42,12%`** (`87 ms`).

![Gambar 4.8 Hasil Inferensi Aktual pada Samsung Galaxy A25 5G — Foto Galeri (BCC 47,72%, 1081 ms)](../screenshots/testing manual/13_Hasil Skrining Awal untuk gambar dari galeri.jpeg)

*Gambar 4.8 Hasil Inferensi Aktual pada Samsung Galaxy A25 5G — Foto Galeri (BCC 47,72%, 1081 ms)*

![Gambar 4.9 Hasil Inferensi Aktual pada Samsung Galaxy A25 5G — Kamera Smartphone dengan Koreksi Multimodal (NEV 44,55%, 714 ms)](../screenshots/testing manual/16_Hasil Skrining Awal untuk gambar dari kamera.jpeg)

*Gambar 4.9 Hasil Inferensi Aktual pada Samsung Galaxy A25 5G — Kamera Smartphone dengan Koreksi Multimodal (NEV 44,55%, 714 ms)*

### 4.5 Analisis Ilmiah Keterbatasan Sistem Visi Komputer

Secara objektif dan ilmiah, terdapat empat keterbatasan utama yang perlu diperhatikan dalam menafsirkan hasil model:
1. **Domain Gap Dermatoskopi vs Smartphone:** Citra HAM10000 diambil menggunakan dermatoskopi optik terstandarisasi, sedangkan foto kamera HP memiliki variasi jarak, *white balance*, sudut, dan latar belakang kulit sehat yang luas. Meskipun *Two-Stage Transfer Learning* memperkecil celah ini, akurasi CNN murni pada PAD-UFES-20 (`65,36%`) masih di bawah performa pada HAM10000 (`74,63%`).
2. **Ukuran Sampel `MEL` Sangat Kecil (`n = 7` di Test):** Total citra `MEL` pada PAD-UFES-20 hanya 52 buah sehingga 1 perubahan prediksi pada *test split* menggeser *Recall* `MEL` sebesar ~14,3%.
3. **Ketiadaan Kelas Kulit Sehat (*Healthy Skin*):** Karena 6 kelas pada model seluruhnya adalah kategori lesi, foto kulit normal tetap akan dipetakan ke salah satu dari 6 kelas tersebut (cenderung ke kelas jinak *Risiko Rendah*).
4. **Sensitivitas Pencahayaan dan Fokus Kamera:** Keburaman (*motion blur*), cahaya terlalu gelap, atau pantulan *flash* berlebih dapat menurunkan ketajaman fitur tekstur yang diekstraksi MobileNetV2; oleh karena itu antarmuka aplikasi dilengkapi panduan kotak fokus ~15 cm, toggle *flash*, dan 3 tips pengambilan foto di Beranda.

---

## BAB V

## KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

1. *Pipeline* pra-pemrosesan citra ($224 \times 224$ RGB Bilinear, normalisasi `mobilenet_v2.preprocess_input` $[-1, 1]$), augmentasi khusus data latih, serta pemisahan *anti-leakage* (`lesion_id` pada HAM10000 dan `patient_id` pada PAD-UFES-20, `overlap = 0`) berhasil dibangun secara konsisten antara pelatihan *offline* dan inferensi *in-memory* FastAPI (`38/38 pytest` lulus, paritas probabilitas `< 1e-3`).
2. Pada tahap *pre-training* Stage 1 di HAM10000 (`cpu_fast`, `10,31 menit`), arsitektur **MobileNetV2** mencapai **Val Accuracy `74,63%`**, **Val Macro F1 `0,5413`**, dan **Val Balanced Accuracy `0,6053`** pada 2.014 citra validasi 7 kelas.
3. Pendekatan **CNN Two-Stage Transfer Learning (HAM10000 -> PAD-UFES-20)** terbukti mengungguli *baseline* **CNN Direct (ImageNet -> PAD-UFES-20)** pada *held-out test split* (`n = 358`), meningkatkan *Test Accuracy* dari `59,78%` menjadi `65,36%`, *Test Macro F1* dari `0,4951` menjadi `0,5533`, dan *Mean Cancer Recall* dari `41,09%` menjadi `60,39%` (lonjakan *Recall* `MEL` `28,57% -> 71,43%` dan `BCC` `60,42% -> 84,03%`).
4. Integrasi **Multimodal Late Fusion** (CNN Stage 2 + LightGBM, bobot `0,50 : 0,50`) menghasilkan kinerja terbaik di seluruh metrik utama: **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`**, **Test Balanced Accuracy `0,6963`**, dan **Mean Cancer Recall `0,6963`**, serta terbukti secara aktual pada perangkat Android fisik mampu menstabilkan prediksi terhadap *noise* kamera *smartphone* dengan waktu inferensi `87–1081 ms`.

### 5.2 Saran

1. **Penambahan Kelas Kulit Sehat dan Segmentasi Lesi Otomatis:** Penelitian selanjutnya disarankan menambahkan kelas kulit sehat/normal serta menerapkan tahap pra-segmentasi area lesi (*lesion cropping/segmentation*) sebelum klasifikasi CNN agar *noise* latar belakang foto *smartphone* dapat ditekan.
2. **Eksplorasi Arsitektur Modern dan Pelatihan GPU Penuh:** Dengan dukungan GPU, eksperimen dapat diperluas ke arsitektur modern seperti *EfficientNetV2* atau *ConvNeXt-Tiny* serta *focal loss* untuk meningkatkan *Recall* pada kelas `SCC` (`48,57%`) dan `MEL`.
3. **Deteksi Kualitas Foto Otomatis (*Blur & Lighting Check*):** Menambahkan modul *image quality assessment* berbasis OpenCV/Dart pada sisi aplikasi mobile (misalnya deteksi *Laplacian variance* untuk foto buram) guna mencegah foto berkualitas buruk dikirim ke model CNN.
4. **Kompresi Model ke TensorFlow Lite & Validasi Klinis Lokal:** Mengonversi `mobilenetv2.keras` ke TensorFlow Lite (`.tflite`) untuk inferensi *on-device* serta melakukan validasi klinis pada citra kulit populasi Indonesia bersama dokter spesialis kulit.

---

## DAFTAR PUSTAKA

### Jurnal & Publikasi Internasional

Esteva, A., Kuprel, B., Novoa, R. A., Ko, J., Swetter, S. M., Blau, H. M., & Thrun, S. (2017). Dermatologist-level classification of skin cancer with deep neural networks. *Nature*, 542(7639), 115–118. https://doi.org/10.1038/nature21056

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 3146–3154.

Pacheco, A. G. C., & Krohling, R. A. (2020). The impact of patient clinical information on automated skin cancer detection. *Computers in Biology and Medicine*, 116, 103545. https://doi.org/10.1016/j.compbiomed.2019.103545

Pacheco, A. G. C., Lima, G. R., Salomão, A. S., Krohling, B., Biral, I. P., de Angelo, G. G., Alves Jr, F. C. R., Esgario, J. G. M., Simora, A. C., Castro, P. B. C., Rodrigues, F. B., Frasson, P. H. L., Krohling, R. A., Knidel, H., Santos, M. C. S., do Espírito Santo, R. B., Macedo, T. L. S. G., Canuto, T. R. P., & de Barros, L. F. S. (2020). PAD-UFES-20: A skin lesion dataset composed of patient data and clinical images collected from smartphones. *Data in Brief*, 32, 106221. https://doi.org/10.1016/j.dib.2020.106221

Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474

Tschandl, P., Rosendahl, C., & Kittler, H. (2018). The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions. *Scientific Data*, 5(1), 180161. https://doi.org/10.1038/sdata.2018.161

### Jurnal Nasional

Anjani, I. A. D. P., Bimantoro, F., & Akhyar, H. (2026). Klasifikasi Citra Kelainan Kulit Menggunakan ResNet50 dan MobileNetV2 pada Dataset HAM10000. *Jurnal Teknologi Informasi, Komputer, dan Aplikasinya (JTIKA)*, 8(2), 167–180. https://doi.org/10.29303/jtika.v8i2.612

Herimanto, Dharma, A. S., Amalia, J., Largo, D., & Sihite, C. A. P. (2024). Performance Analysis of MobileNetV3-based Convolutional Neural Network for Facial Skin Disorder Classification. *Jurnal RESTI (Rekayasa Sistem dan Teknologi Informasi)*, 8(6), 701–709. https://doi.org/10.29207/resti.v8i6.5982

Kushartanto, A. I., Fauziah, F., & Aldisa, R. T. (2024). Comparison of CNN and SVM Methods on Web-based Skin Disease Classification Process. *Sinkron: Jurnal dan Penelitian Teknik Informatika*, 8(2), 778–788. https://doi.org/10.33395/sinkron.v8i2.13349

Rizqya, A. I., Anggadimas, N. M., & Misdram, M. (2025). Deteksi Penyakit Kulit dengan Metode Convolutional Neural Network Menggunakan Arsitektur VGG19. *Jurnal Teknologi Terpadu*, 11(2), 87–93. https://doi.org/10.54914/jtt.v11i2.1900

Sari, D. P., & Irawan, B. (2026). Implementasi CNN MobileNetV2 untuk Klasifikasi Kanker Kulit Dermatoskopi Digital Medis. *RIGGS: Journal of Artificial Intelligence and Digital Business*, 4(4), 14959–14968. https://doi.org/10.31004/riggs.v4i4.6050
