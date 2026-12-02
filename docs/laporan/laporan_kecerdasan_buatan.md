# LAPORAN TUGAS AKHIR MATA KULIAH KECERDASAN BUATAN

**Judul Proyek:**
**Implementasi Algoritma LightGBM dan Multimodal Late Fusion pada Sistem Skrining Awal Penyakit Kulit (DermaScan AI) Berbasis Data Gejala Klinis dan Citra**

| Keterangan | Detail |
|---|---|
| **Mata Kuliah** | Kecerdasan Buatan |
| **Dosen Pengampu** | Vera Wati, M.Kom. *(Catatan: harap verifikasi ulang nama/gelar dosen pengampu sesuai kelas sebelum dicetak)* |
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

Penyakit kulit merupakan salah satu gangguan kesehatan yang paling sering ditemui di masyarakat, mencakup spektrum yang luas mulai dari lesi jinak seperti *Melanocytic Nevus* (NEV) dan *Seborrheic Keratosis* (SEK), lesi prakanker seperti *Actinic Keratosis* (ACK), hingga kanker kulit ganas meliputi *Basal Cell Carcinoma* (BCC), *Squamous Cell Carcinoma* (SCC), dan *Melanoma* (MEL). Di antara jenis keganasan tersebut, deteksi dini sangat krusial karena keterlambatan identifikasi dapat meningkatkan risiko invasi jaringan lokal maupun metastasis. Akan tetapi, keterbatasan jumlah dokter spesialis kulit (Sp.KK/Sp.DVE), kendala biaya dan jarak menuju fasilitas kesehatan, serta kemiripan tampilan klinis antar-lesi sering kali membuat masyarakat menunda pemeriksaan medis awal.

Perkembangan bidang Kecerdasan Buatan (*Artificial Intelligence*) dan *Machine Learning* membuka peluang besar dalam pengembangan sistem pendukung keputusan klinis (*clinical decision support*) untuk skrining awal penyakit kulit. Sebagian besar penelitian terdahulu berfokus pada pendekatan klasifikasi citra tunggal menggunakan *Convolutional Neural Network* (CNN) yang telah menunjukkan kinerja setara dermatolog pada citra dermatoskopi seperti HAM10000 (Esteva et al., 2017; Tschandl et al., 2018; Anjani et al., 2026; Sari & Irawan, 2026; Rizqya et al., 2025). Studi pembanding juga memperlihatkan keunggulan CNN maupun arsitektur ringan MobileNet dibandingkan pendekatan klasik seperti SVM pada sistem klasifikasi kelainan kulit (Herimanto et al., 2024; Kushartanto et al., 2024). Meskipun efektif pada kondisi laboratorium atau alat dermatoskopi khusus, model berbasis citra tunggal menghadapi tantangan serius ketika dihadapkan pada foto kamera *smartphone* pengguna umum yang sangat dipengaruhi oleh pencahayaan tidak merata, jarak fokus, keburaman, serta tumpang tindih karakteristik visual antar-penyakit kulit.

Dalam praktik medis nyata, dokter dermatologi tidak pernah mengevaluasi kelainan kulit hanya dari tampilan visual semata. Informasi anamnesis atau data gejala klinis tabular—seperti usia pasien, jenis kelamin, lokasi anatomis lesi pada tubuh, keluhan gatal (*itch*), nyeri (*hurt*), pertumbuhan ukuran (*grew*), perdarahan (*bleed*), perubahan bentuk/warna (*changed*), dan permukaan menonjol (*elevation*)—terbukti meningkatkan ketepatan deteksi otomatis kanker kulit secara signifikan ketika digabungkan dengan citra klinis (Pacheco et al., 2020; Pacheco & Krohling, 2020). Oleh karena itu, pemodelan data klinis tabular menggunakan algoritma *Machine Learning* modern seperti *Light Gradient Boosting Machine* (LightGBM) menjadi komponen strategis yang dapat berdiri sendiri maupun saling melengkapi dengan analisis citra visual.

Namun demikian, pemodelan data medis tabular pada dataset nyata seperti PAD-UFES-20 (Pacheco et al., 2020) menyimpan berbagai tantangan metodologis yang krusial. Tantangan tersebut mencakup tingginya proporsi data hilang (*missing values*) mencapai sekitar 35% pada sejumlah atribut klinis, ketidakseimbangan kelas (*class imbalance*) yang ekstrem—di mana kelas *Melanoma* hanya mencakup 2,26% dari total data—serta risiko **kebocoran data (*data leakage*)**. Kebocoran data dapat terjadi baik melalui fitur pasca-tindakan seperti kolom `biopsed` (yang tercatat bernilai `True` pada 100% kasus kanker kulit) maupun melalui pemisahan acak (*random split*) yang menempatkan beberapa lesi dari pasien yang sama (`patient_id`) ke dalam himpunan latih dan uji secara bersamaan.

Berangkat dari permasalahan tersebut, penelitian ini membangun dan mengevaluasi *pipeline* Kecerdasan Buatan berbasis **LightGBM** untuk klasifikasi 6 kelas penyakit kulit dari 9 fitur gejala klinis bebas *leakage* pada dataset PAD-UFES-20, membandingkannya secara adil terhadap 4 algoritma *baseline* (Random Forest, Support Vector Machine, K-Nearest Neighbors, dan Naive Bayes), serta menggabungkannya dengan model visual CNN MobileNetV2 (*Two-Stage Transfer Learning*) melalui strategi **Multimodal Late Fusion**. Model yang telah terkalibrasi dan diverifikasi paritasnya kemudian diekspor ke format `.joblib` dan diintegrasikan pada layanan *backend* FastAPI *stateless* untuk mendukung aplikasi *mobile* **DermaScan AI** sebagai alat bantu skrining awal (bukan alat diagnosis dokter).

### 1.2 Rumusan Masalah

Berdasarkan uraian latar belakang di atas, rumusan masalah dalam penelitian ini adalah:
1. Bagaimana merancang tahapan pembersihan data (*data cleaning*), penanganan *missing values*, pencegahan kebocoran data (*target leakage* kolom `biopsed` dan *group split* per `patient_id`), serta prapemrosesan 9 fitur gejala klinis pada dataset PAD-UFES-20?
2. Bagaimana perbandingan kinerja algoritma **LightGBM** terhadap empat algoritma *machine learning* pembanding (**Random Forest, SVM, KNN, dan Gaussian Naive Bayes**) pada klasifikasi 6 kelas penyakit kulit dengan metrik yang sensitif terhadap ketidakseimbangan kelas dan risiko medis (*Macro F1, Balanced Accuracy*, serta *Recall* kelas kanker `MEL`, `BCC`, `SCC`)?
3. Bagaimana pengaruh penggabungan probabilitas model tabular LightGBM dengan model citra CNN MobileNetV2 melalui metode **Multimodal Late Fusion** terhadap peningkatan performa skrining dibandingkan masing-masing model unimodal?
4. Bagaimana mekanisme ekspor, verifikasi paritas inferensi, serta integrasi artefak model tabular `.joblib` dan konfigurasi *fusion* ke dalam REST API FastAPI *stateless* agar dapat diakses secara cepat dan konsisten oleh aplikasi *mobile* DermaScan AI?

### 1.3 Batasan Masalah

Agar kajian bersifat terfokus, objektif, dan dapat dipertanggungjawabkan secara ilmiah, batasan masalah penelitian ini meliputi:
1. **Cakupan Dataset dan Kelas Penyakit:** Pemodelan tabular berfokus pada dataset publik PAD-UFES-20 (2.298 citra dan metadata klinis) dengan tepat 6 kelas diagnosis kanonis (`ACK`, `BCC`, `MEL`, `NEV`, `SCC`, `SEK`). Dataset tidak mencakup kelas **kulit sehat/normal** (*healthy skin*).
2. **Seleksi Fitur Bebas Leakage:** Model tabular hanya menggunakan **9 fitur klinis** yang wajar dan aman diisi langsung oleh pengguna awam pada aplikasi (`age`, `gender`, `region`, `itch`, `hurt`, `grew`, `bleed`, `changed`, `elevation`). Sebanyak 17 kolom lainnya—termasuk `biopsed`, `diameter_1`, `diameter_2`, serta atribut identitas dan riwayat lingkungan yang tidak digunakan di formulir aplikasi—dihapus untuk mencegah *target leakage* dan menjaga kesesuaian produksi.
3. **Keterbatasan Statistik Sampel Kecil dan Populasi:** Jumlah sampel kelas `MEL` pada PAD-UFES-20 sangat kecil (52 data; split uji `n = 7`), sehingga metrik kelas `MEL` memiliki varians statistik yang tinggi. Selain itu, data berasal dari populasi klinik di Brasil sehingga generalisasi pada karakteristik kulit populasi Indonesia belum divalidasi secara klinis.
4. **Peran Sistem Non-Diagnostik:** Keluaran sistem berupa probabilitas triase awal (*Risiko Rendah, Sedang, Tinggi*) beserta rekomendasi konsultasi dan *disclaimer* medis, bukan diagnosis klinis resmi pengganti pemeriksaan dokter spesialis kulit.

### 1.4 Tujuan Penelitian

Tujuan yang ingin dicapai pada penelitian ini adalah:
1. Melakukan *Exploratory Data Analysis* (EDA), pembersihan data, penghapusan fitur *leakage* (`biopsed`), pengkodean fitur klinis (`ColumnTransformer`), dan pemisahan data *anti-leakage* berbasis `patient_id` pada dataset PAD-UFES-20.
2. Melatih dan membandingkan algoritma **LightGBM** dengan empat model pembanding (**Random Forest, SVM, KNN, Naive Bayes**) menggunakan metrik evaluasi medis (*Accuracy, Precision, Recall, Macro F1, Balanced Accuracy*, dan *Mean Cancer Recall*).
3. Mengkalibrasi dan mengevaluasi metode **Multimodal Late Fusion** yang menggabungkan probabilitas LightGBM dan CNN MobileNetV2 (*Two-Stage Transfer Learning*) pada *held-out test split* PAD-UFES-20.
4. Mengekspor artefak model (`.joblib`, `.json`) yang telah lulus uji paritas numerik ke dalam *backend* REST API FastAPI *stateless* sehingga siap melayani inferensi *real-time* pada aplikasi DermaScan AI.

### 1.5 Manfaat Penelitian

1. **Manfaat Akademik/Ilmiah:** Memberikan bukti empiris mengenai pentingnya pencegahan *data leakage* (khususnya kolom `biopsed` dan pemisahan per pasien) serta efektivitas penggabungan data gejala klinis tabular (LightGBM) dan citra (CNN) dalam meningkatkan akurasi dan *Recall* deteksi kanker kulit.
2. **Manfaat Praktis bagi Masyarakat:** Menyediakan fondasi model AI yang transparan—menampilkan kontribusi skor gejala klinis dan skor visual secara terpisah—untuk membantu skrining awal lesi kulit sebelum berkonsultasi ke dokter.
3. **Manfaat Rekayasa Sistem AI:** Menyediakan contoh implementasi lengkap *pipeline* pemodelan tabular yang reproduksibel (*deterministic seed*, paritas prapemrosesan *offline* vs *online* API, dan integrasi FastAPI *stateless*).
4. **Manfaat bagi Pengembangan Lanjutan:** Mendokumentasikan secara jujur performa per kelas beserta keterbatasan dataset sebagai pijakan ilmiah bagi penelitian selanjutnya dalam pengumpulan data lokal dan kalibrasi probabilitas medis.

---

## BAB II
## TEORI DASAR

### 2.1 Kecerdasan Buatan dan Machine Learning pada Klasifikasi Data Tabular Medis

Kecerdasan Buatan (*Artificial Intelligence* / AI) adalah cabang ilmu komputer yang berfokus pada perancangan sistem yang mampu meniru kemampuan kognitif manusia seperti belajar dari pengalaman, mengenali pola kompleks, dan mengambil keputusan berbasis data. Di dalam AI, *Machine Learning* (ML) berfokus pada pengembangan algoritma statistik yang mempelajari fungsi pemetaan $f: \mathbf{X} \rightarrow y$ dari sekumpulan data latih berlabel (*supervised learning*) tanpa perlu diprogram secara eksplisit untuk setiap aturan keputusan.

Pada ranah informatika medis, data klinis umumnya tersimpan dalam format **tabular** (baris merepresentasikan pasien atau kunjungan, sedangkan kolom merepresentasikan atribut demografi, lokasi anatomis, serta gejala klinis). Karakteristik data tabular medis memiliki tantangan khas dibandingkan data citra atau teks, yaitu: (1) heterogenitas tipe fitur (gabungan numerik kontinu seperti usia dan kategorikal/biner seperti lokasi tubuh serta keberadaan gejala), (2) tingginya nilai hilang (*missing values*) akibat pencatatan klinis yang tidak seragam, (3) korelasi non-linear antar-gejala, serta (4) distribusi kelas yang tidak seimbang (*imbalanced classes*) karena kasus penyakit ganas umumnya jauh lebih jarang dibandingkan kondisi jinak. Dalam literatur pembelajaran mesin modern, keluarga algoritma berbasis pohon keputusan (*tree-based ensemble*), khususnya *Gradient Boosted Decision Trees* (GBDT), secara konsisten menunjukkan kinerja sangat kompetitif pada data tabular heterogen berukuran kecil hingga menengah dibandingkan jaringan saraf tiruan standar.

### 2.2 Algoritma LightGBM (*Light Gradient Boosting Machine*)

**LightGBM** adalah implementasi *Gradient Boosted Decision Trees* (GBDT) yang dikembangkan oleh Microsoft untuk mencapai efisiensi komputasi tinggi, konsumsi memori rendah, dan akurasi prediktif unggul pada data tabular (Ke et al., 2017). Berbeda dari model ansambel paralel seperti *bagging*, *gradient boosting* membangun pohon keputusan secara sekuensial (*additive modeling*) di mana setiap pohon baru $h_t(\mathbf{x})$ dilatih untuk meminimalkan gradien negatif dari fungsi kerugian (*loss function*) model sebelumnya:

$$F_t(\mathbf{x}) = F_{t-1}(\mathbf{x}) + \eta \cdot h_t(\mathbf{x})$$

dengan $\eta$ merupakan *learning rate* yang mengendalikan kontribusi tiap pohon terhadap fungsi prediksi akhir. Untuk klasifikasi multi-kelas (seperti 6 kelas penyakit kulit), LightGBM mengoptimalkan fungsi kerugian *multiclass log-loss* (*cross-entropy*) dan menghasilkan distribusi probabilitas melalui fungsi *softmax*.

Keunggulan arsitektural LightGBM bertumpu pada empat mekanisme utama (Ke et al., 2017):
1. **Histogram-Based Split Finding:** Alih-alih mengurutkan seluruh nilai fitur kontinu untuk mencari titik pisah (*split point*) optimal, LightGBM mengelompokkan nilai fitur ke dalam *bin* diskret (histogram), sehingga kompleksitas pencarian *split* berkurang drastis dan membantu mengurangi *overfitting* melalui efek regularisasi.
2. **Leaf-Wise Tree Growth:** Berbeda dengan strategi *level-wise* (pertumbuhan seragam per kedalaman) yang membelah simpul dengan pengurangan *loss* kecil sekalipun, LightGBM memilih satu daun (*leaf*) dengan penurunan *loss* terbesar (*best-first*) untuk dibelah lebih lanjut. Strategi ini mencapai konvergensi *loss* lebih rendah dengan jumlah daun lebih sedikit, namun memerlukan pengendalian parameter `num_leaves` dan `min_child_samples` agar tidak *overfit* pada dataset berukuran kecil.
3. **Gradient-based One-Side Sampling (GOSS):** Mempertahankan seluruh sampel dengan gradien besar (sampel yang masih sulit diprediksi) dan melakukan *subsampling* acak terhadap sampel bergradien kecil guna mempercepat pelatihan tanpa mengorbankan akurasi estimasi *information gain*.
4. **Exclusive Feature Bundling (EFB):** Menggabungkan fitur-fitur *sparse* yang saling eksklusif (misalnya hasil *one-hot encoding* lokasi tubuh atau gejala) ke dalam bundel fitur lebih ringkas untuk mengurangi dimensi efektif.

Dalam konteks ketidakseimbangan kelas pada data medis, LightGBM mendukung parameter `class_weight='balanced'`, yang secara otomatis memberikan bobot kerugian berbanding terbalik dengan frekuensi masing-masing kelas:

$$w_c = \frac{N}{K \cdot n_c}$$

di mana $N$ adalah total sampel latih, $K$ adalah jumlah kelas ($K=6$), dan $n_c$ adalah jumlah sampel pada kelas $c$. Dengan demikian, kesalahan prediksi pada kelas minoritas berisiko tinggi seperti `MEL` dan `SCC` dikenakan penalti lebih besar selama proses pelatihan.

### 2.3 Ringkasan Teori Empat Algoritma Pembanding

Untuk memastikan pemilihan LightGBM didasarkan pada bukti empiris yang objektif, dilakukan perbandingan terhadap empat algoritma klasifikasi klasik:
1. **Random Forest (RF):** Algoritma ansambel berbasis *bagging* yang membangun banyak pohon keputusan independen pada sampel *bootstrap* dan subset fitur acak, lalu menggabungkan prediksi melalui pemungutan suara mayoritas atau rata-rata probabilitas (Breiman, 2001). RF tangguh terhadap *noise*, namun cenderung kurang optimal dibanding *boosting* dalam memfokuskan pembelajaran pada kelas minoritas yang sulit dipisahkan.
2. **Support Vector Machine (SVM):** Algoritma klasifikasi diskriminatif yang mencari *hyperplane* pemisah dengan margin maksimum antar-kelas. Dengan fungsi kernel *Radial Basis Function* (RBF), SVM memetakan data ke ruang fitur berdimensi lebih tinggi untuk menangani batas keputusan non-linear, serta menghasilkan estimasi probabilitas melalui kalibrasi *Platt scaling* (`probability=True`).
3. **K-Nearest Neighbors (KNN):** Algoritma *instance-based* (non-parametrik) yang mengklasifikasikan sampel uji berdasarkan mayoritas label dari $k$ tetangga terdekatnya menggunakan metrik jarak (seperti jarak Euclidean). KNN sensitif terhadap skala fitur, dimensi tinggi hasil *one-hot encoding*, serta dominasi kelas mayoritas pada data tidak seimbang.
4. **Naive Bayes (GaussianNB):** Klasifier probabilistik berbasis Teorema Bayes dengan asumsi independensi bersyarat antar-fitur terhadap kelas target. Pada matriks fitur numerik dan *one-hot* padat, *Gaussian Naive Bayes* mengasumsikan distribusi Gaussian pada tiap fitur. Meskipun sangat cepat, pelanggaran asumsi independensi antar-gejala klinis yang saling berkorelasi (misalnya gatal, nyeri, dan perdarahan) sering menurunkan akurasi keseluruhannya.

### 2.4 Konsep Data Leakage dan Stratified Group Split pada Data Klinis

**Data Leakage** (kebocoran data) terjadi ketika informasi dari variabel target atau dari himpunan pengujian secara tidak sah bocor ke dalam proses pelatihan model, sehingga menghasilkan metrik evaluasi yang tampak tinggi secara artifisial namun gagal total ketika diterapkan di dunia nyata. Pada dataset medis PAD-UFES-20, terdapat dua sumber *data leakage* kritis yang wajib dicegah:
1. **Target Leakage via Fitur Pasca-Tindakan (`biopsed`):** Kolom `biopsed` mencatat apakah lesi pasien telah menjalani pemeriksaan biopsi jaringan. Secara klinis, diagnosis definitif kanker kulit (`BCC`, `MEL`, `SCC`) hampir selalu ditegakkan melalui biopsi, sedangkan lesi jinak jarang dibiopsi. Jika kolom ini dibiarkan menjadi fitur, model hanya akan mempelajari pintasan artifisial (`biopsed == True -> kanker`), padahal pengguna aplikasi skrining awal belum menjalani biopsi.
2. **Group/Patient Leakage pada Pemisahan Data:** Satu pasien (`patient_id`) dalam dataset PAD-UFES-20 dapat memiliki lebih dari satu rekaman lesi. Jika pemisahan *train/val/test* dilakukan secara acak biasa (*random split*), rekaman dari pasien yang sama (dengan usia, jenis kelamin, dan latar belakang serupa) dapat muncul bersamaan di *train* dan *test*. Solusi bakunya adalah **Stratified Group Split** berdasarkan `patient_id` sehingga irisan identitas pasien antar-split tepat bernilai **0**, sementara proporsi kelas pada *train*, *validation*, dan *test* tetap terjaga. Selain itu, seluruh transformasi prapemrosesan (imputasi median usia dan *one-hot encoding*) wajib di-`fit` **hanya pada split `train`**.

### 2.5 Multimodal Late Fusion

Sistem diagnostik atau skrining multimodal menggabungkan dua atau lebih sumber informasi heterogen—dalam penelitian ini citra visual lesi kulit (CNN MobileNetV2; Sandler et al., 2018) dan data gejala klinis tabular (LightGBM)—untuk memperoleh keputusan yang lebih andal daripada sistem unimodal. Pada strategi **Late Fusion** (*decision-level fusion*), setiap modalitas dilatih secara terpisah menggunakan arsitektur yang paling sesuai dengan karakteristik datanya, kemudian vektor probabilitas keluaran keduanya digabungkan menggunakan rata-rata tertimbang:

$$P_{\text{fusion}}(c) = w_{\text{cnn}} \cdot P_{\text{cnn}}(c) + w_{\text{lgbm}} \cdot P_{\text{lgbm}}(c), \quad w_{\text{cnn}} + w_{\text{lgbm}} = 1$$

dengan bobot $(w_{\text{cnn}}, w_{\text{lgbm}})$ dikalibrasi secara sistematis hanya pada split **validasi** (*val*) menggunakan fungsi objektif yang menyeimbangkan kinerja seluruh kelas dan sensitivitas deteksi kanker, tanpa menyentuh split pengujian (*test*).

### 2.6 Profil Enam Kondisi Dermatologi dan Metrik Evaluasi Medis

Dataset PAD-UFES-20 mencakup 6 kategori penyakit kulit kanonis yang dipetakan ke dalam tiga tingkat triase risiko pada aplikasi DermaScan AI (Pacheco et al., 2020):
1. **Actinic Keratosis (`ACK`) — Risiko Sedang:** Lesi prakanker berupa bercak kasar bersisik akibat paparan sinar ultraviolet kronis yang berpotensi berkembang menjadi SCC bila tidak ditangani.
2. **Basal Cell Carcinoma (`BCC`) — Risiko Tinggi:** Jenis kanker kulit paling umum yang tumbuh lambat pada area terpapar matahari dan jarang bermetastasis, namun tetap bersifat destruktif secara lokal.
3. **Melanoma (`MEL`) — Risiko Tinggi:** Kanker kulit paling agresif yang berasal dari sel melanosit dengan risiko penyebaran tinggi apabila terlambat dideteksi.
4. **Melanocytic Nevus (`NEV`) — Risiko Rendah:** Tahi lalat berupa kumpulan sel pigmen yang umumnya jinak, cukup dipantau berkala menggunakan panduan ABCDE.
5. **Squamous Cell Carcinoma (`SCC`) — Risiko Tinggi:** Kanker kulit sel skuamosa yang sering tampak menonjol, bersisik, atau mudah berdarah dan berisiko menyebar bila dibiarkan.
6. **Seborrheic Keratosis (`SEK`) — Risiko Rendah:** Pertumbuhan kulit jinak yang umum muncul seiring bertambahnya usia dengan tampilan menyerupai kutil atau bercak kecokelatan.

Karena kelas sangat tidak seimbang dan kesalahan *False Negative* pada kelas kanker (`MEL`, `BCC`, `SCC`) berisiko jauh lebih fatal daripada *False Positive*, evaluasi tidak boleh hanya mengandalkan *Overall Accuracy*. Metrik utama yang digunakan meliputi **Confusion Matrix**, **Precision**, **Recall (Sensitivity)** khususnya pada kelas kanker (*Mean Cancer Recall*), **Macro F1-Score** (rata-rata F1 tanpa bobot antar-kelas), dan **Balanced Accuracy** (rata-rata *Recall* antar-kelas).

---

## BAB III
## METODE PENELITIAN

### 3.1 Alur Penelitian (Flowchart)

Tahapan penelitian dirancang secara sistematis mulai dari akuisisi dataset, validasi dan pembersihan data, pemisahan *anti-leakage*, pemodelan tabular dan pembanding, kalibrasi *Multimodal Late Fusion*, hingga ekspor artefak dan integrasi ke *backend* REST API FastAPI.

```mermaid
flowchart TD
    A["1. Akuisisi & Validasi Dataset\nPAD-UFES-20 (2.298 baris, 26 kolom)\n& HAM10000 (10.015 citra)"] --> B["2. EDA & Data Cleaning\nAudit missing ~35%, audit usia,\ndrop 17 kolom terlarang (termasuk biopsed)"]
    B --> C["3. Anti-Leakage Group Split\nSplit per patient_id (overlap = 0)\nTrain: 1.632 | Val: 308 | Test: 358"]
    C --> D["4. Prapemrosesan Tabular\nColumnTransformer (fit HANYA di Train)\n9 fitur -> 35 fitur terenkode"]
    D --> E["5. Pemodelan Tabular\nLightGBM (balanced) vs\nRF, SVM, KNN, GaussianNB"]
    C --> F["5b. Pemodelan Citra CNN\nMobileNetV2 Two-Stage\n(HAM10000 -> PAD-UFES-20)"]
    E --> G["6. Evaluasi & Kalibrasi Late Fusion\nGrid search w_cnn & w_lgbm di Val\n(Optimal: w_cnn=0.50, w_lgbm=0.50)"]
    F --> G
    G --> H["7. Evaluasi Final pada Held-Out Test\nConfusion Matrix, Macro F1,\nBal. Acc, Recall MEL/BCC/SCC"]
    H --> I["8. Ekspor Artefak & Integrasi API\nlgbm_model.joblib + encoder + schema\n-> FastAPI Stateless + Uji Paritas (< 1e-3)"]
```

Penjelasan ringkas tiap tahapan:
1. **Akuisisi & Validasi Dataset (`validate_datasets.py`):** Memeriksa kelengkapan baris, jumlah kolom, keberadaan seluruh berkas gambar (0 hilang), duplikat ID (0 duplikat), serta pemetaan nilai unik fitur kategorikal.
2. **EDA & Data Cleaning (`eda_cleaning.py`):** Menghasilkan 4 grafik EDA 300 DPI, mengaudit *missing values* dan outlier usia, membuktikan *target leakage* pada `biopsed`, lalu menyaring dataset menjadi tepat 9 fitur klinis valid.
3. **Anti-Leakage Split (`prepare_splits.py`):** Memisahkan data PAD-UFES-20 berdasarkan `patient_id` menjadi `train` (1.632 baris), `val` (308 baris), dan `test` (358 baris) dengan verifikasi otomatis irisan `patient_id = 0` dan seluruh 6 kelas terwakili di tiap split.
4. **Prapemrosesan Tabular (`preprocess.py`):** Membangun `ColumnTransformer` dengan `SimpleImputer(strategy='median')` untuk fitur numerik `age` dan `OneHotEncoder(handle_unknown='ignore')` untuk 8 fitur kategorikal (`gender`, `region`, dan 6 gejala biner), yang di-`fit` khusus pada split `train`.
5. **Pemodelan Tabular (`train_lgbm.py`):** Melatih LightGBM (`objective='multiclass'`, `num_class=6`, `class_weight='balanced'`, `n_estimators=300`, `learning_rate=0.05`, `num_leaves=15`, `min_child_samples=10`, `subsample=0.8`, `colsample_bytree=0.8`, `early_stopping_rounds=30`, `random_state=42`) beserta 4 model pembanding (*Random Forest* 300 pohon *balanced*, *SVM* RBF *balanced*, *KNN* $k=7$, dan *GaussianNB*).
6. **Kalibrasi Late Fusion (`calibrate.py`):** Menguji grid bobot `w_cnn` dari `0,50` hingga `0,80` (langkah `0,05`) pada split `val` (`n = 308`) menggunakan metrik seleksi $S = 0{,}5 \times \text{Macro F1} + 0{,}5 \times \text{Mean Recall}(\text{MEL, BCC, SCC})$.
7. **Evaluasi Final & Ekspor (`evaluate_fusion.py`, `export_to_backend.py`):** Mengukur performa akhir satu kali pada split `test` (`n = 358`), menyimpan 3 kasus referensi paritas (`lgbm_parity_ref.json`), dan mengekspor 6 artefak final bersertifikat SHA-256 ke `backend_api/artifacts/`.

### 3.2 Deskripsi Dataset PAD-UFES-20

Dataset PAD-UFES-20 (Pacheco et al., 2020) yang digunakan pada `ai_pipeline/data/raw/pad_ufes_20/metadata.csv` terdiri atas **2.298 baris** dan **26 kolom**, dengan `0` duplikat baris penuh dan `0` duplikat `img_id`. Tabel 3.1 menyajikan distribusi aktual 6 kelas diagnosis beserta bukti *target leakage* pada kolom `biopsed` yang tercatat dalam `ai_pipeline/outputs/logs/cleaning_log.md`.

**Tabel 3.1 Distribusi 6 Kelas PAD-UFES-20 dan Persentase `biopsed == True`**

| Kelas | Nama Kondisi | Jumlah (`n`) | Proporsi (%) | `biopsed == True` (%) | Kategori Triase |
|---|---|---:|---:|---:|---|
| `ACK` | *Actinic Keratosis* | 730 | 31,77% | 24,38% | Risiko Sedang |
| `BCC` | *Basal Cell Carcinoma* | 845 | 36,77% | **100,00%** | Risiko Tinggi |
| `MEL` | *Melanoma* | 52 | 2,26% | **100,00%** | Risiko Tinggi |
| `NEV` | *Melanocytic Nevus* | 244 | 10,62% | 24,59% | Risiko Rendah |
| `SCC` | *Squamous Cell Carcinoma* | 192 | 8,36% | **100,00%** | Risiko Tinggi |
| `SEK` | *Seborrheic Keratosis* | 235 | 10,23% | 6,38% | Risiko Rendah |
| **Total** | | **2.298** | **100,00%** | — | |

### 3.3 Proses Exploratory Data Analysis (EDA) dan Prapemrosesan Data

Berdasarkan audit EDA pada `cleaning_log.md` dan `data_validation_report.md`, diperoleh temuan kualitas data dan langkah pembersihan sebagai berikut:
1. **Audit Missing Values:** Rata-rata nilai hilang di seluruh sel dataset adalah **17,55%**, dengan **13 kolom** memiliki proporsi hilang sekitar **34,99% – 35,77%** (termasuk fitur `gender` sebesar **34,99%**, `smoke`, `drink`, `fitspatrick`, `diameter_1`, `diameter_2`, dan riwayat kanker). Sebaliknya, fitur `age`, `region`, dan keenam gejala biner (`itch`, `hurt`, `grew`, `bleed`, `changed`, `elevation`) memiliki `0,00%` *NaN*, namun nilai tidak diketahui pada gejala biner dicatat sebagai token `'UNK'`.
2. **Penghapusan Fitur Leakage dan Non-Aplikasi (17 Kolom):** Sebagaimana terlihat pada Tabel 3.1, tepat **100,00%** kasus kanker (`BCC`, `MEL`, `SCC`) memiliki `biopsed == True`. Oleh karena itu, `biopsed` beserta 16 kolom terlarang lainnya (`patient_id`, `lesion_id`, `img_id`, `diagnostic`, `diameter_1`, `diameter_2`, `smoke`, `drink`, `background_father`, `background_mother`, `pesticide`, `skin_cancer_history`, `cancer_history`, `has_piped_water`, `has_sewage_system`, `fitspatrick`) dihapus sepenuhnya.
3. **Audit Usia (`age`):** Distribusi usia pasien memiliki nilai minimum `6,0` tahun, kuartil 1 (Q1) `52,0` tahun, median `62,0` tahun, kuartil 3 (Q3) `72,0` tahun (IQR = `20,0`), dan maksimum `94,0` tahun. Terdapat `0` baris di luar rentang biologis `[0, 120]` tahun, sementara `53` baris yang terdeteksi sebagai *outlier* statistik (aturan $1{,}5 \times \text{IQR}$, yakni pasien berusia muda) tetap dipertahankan karena valid secara klinis.
4. **Normalisasi & Encoding 9 Fitur Klinis:** Nilai mentah gejala biner pada CSV (`'TRUE'`, `'FALSE'`, `'UNK'`) dinormalisasi seragam menjadi `'True'`, `'False'`, `'UNK'` agar identik dengan pemetaan REST API (`1 -> 'True'`, `0 -> 'False'`). Kolom `gender` dinormalisasi menjadi `'MALE'`, `'FEMALE'`, `'UNK'` (API: `'L' -> 'MALE'`, `'P' -> 'FEMALE'`), sedangkan `region` mencakup 14 lokasi tubuh standar (`ABDOMEN`, `ARM`, `BACK`, `CHEST`, `EAR`, `FACE`, `FOOT`, `FOREARM`, `HAND`, `LIP`, `NECK`, `NOSE`, `SCALP`, `THIGH`). Setelah transformasi `ColumnTransformer` pada split `train`, 9 fitur klinis menghasilkan tepat **35 fitur terenkode** (`feature_schema.json`).
5. **Visualisasi EDA 300 DPI:** Seluruh temuan EDA didokumentasikan dalam 4 grafik beresolusi 300 DPI pada Gambar 3.1 hingga Gambar 3.4 di bawah ini.

![Gambar 3.1 Distribusi 6 Kelas Penyakit Kulit pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_class_distribution.png)

![Gambar 3.2 Proporsi Missing Values per Kolom pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_missing_values.png)

![Gambar 3.3 Distribusi Usia Pasien pada Dataset PAD-UFES-20](../../ai_pipeline/outputs/figures/eda_age_distribution.png)

![Gambar 3.4 Persentase Kemunculan Gejala Klinis per Kelas Penyakit](../../ai_pipeline/outputs/figures/eda_symptom_rates.png)

---

## BAB IV
## HASIL DAN PEMBAHASAN

### 4.1 Perbandingan Lima Algoritma Klasifikasi Tabular

Evaluasi lima model tabular pada *held-out test split* PAD-UFES-20 (`n = 358`, `patient_id` *overlap* = 0) dengan 9 fitur klinis bebas `biopsed` disajikan pada Tabel 4.1 (bersumber langsung dari `ai_pipeline/outputs/tables/metrics_tabular_comparison.md`).

**Tabel 4.1 Perbandingan Kinerja 5 Algoritma Tabular (Val & Held-Out Test Split, `n = 358`)**

| Model | Val Macro F1 | Val Bal. Acc | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **LightGBM** | **0.5807** | **0.6202** | **0.7207** | **0.6234** | **0.6456** | 0.4286 | 0.7847 | **0.5714** | **0.5949** |
| SVM (RBF) | 0.5606 | 0.5540 | 0.7067 | 0.6043 | 0.5946 | 0.7143 | 0.8472 | 0.1429 | 0.5681 |
| Random Forest | 0.5269 | 0.5209 | 0.6983 | 0.5869 | 0.5669 | 0.4286 | 0.8542 | 0.2286 | 0.5038 |
| KNN ($k=7$) | 0.4634 | 0.4593 | 0.6816 | 0.4682 | 0.4576 | 0.1429 | 0.8750 | 0.0571 | 0.3583 |
| Naive Bayes (GaussianNB) | 0.3173 | 0.4504 | 0.4385 | 0.3648 | 0.5075 | 1.0000 | 0.6458 | 0.0857 | 0.5772 |

**Analisis Pemilihan LightGBM:**
Berdasarkan Tabel 4.1, **LightGBM** secara konsisten menempati peringkat pertama pada hampir seluruh metrik kunci baik di split validasi maupun pengujian:
1. **Unggul pada Metrik Seimbang:** LightGBM mencatat **Test Accuracy tertinggi (`72,07%`)**, **Test Macro F1 tertinggi (`0,6234`)**, dan **Test Balanced Accuracy tertinggi (`0,6456`)**, melampaui SVM (`0,6043`), Random Forest (`0,5869`), KNN (`0,4682`), dan GaussianNB (`0,3648`).
2. **Keseimbangan Sensitivitas Kanker (*Mean Cancer Recall*):** Meskipun GaussianNB mencatat Recall `MEL` `1,0000`, model tersebut gagal secara menyeluruh (*Test Accuracy* anjlok ke `43,85%` dan *Recall* `SCC` hanya `8,57%`) karena kecenderungan memprediksi kelas minoritas secara berlebihan (*over-predicting*). Begitu pula SVM dan Random Forest hanya mencapai *Recall* `SCC` sebesar `14,29%` dan `22,86%`. Sebaliknya, LightGBM mencapai **Mean Cancer Recall tertinggi (`0,5949`)** dengan *Recall* `SCC` mencapai **`57,14%`** — lebih dari dua kali lipat seluruh pembandingnya — sambil menjaga *Recall* `BCC` tetap tinggi (`78,47%`).

### 4.2 Evaluasi Per Kelas LightGBM dan Multimodal Late Fusion

Rincian kinerja per kelas model **LightGBM** pada *held-out test split* (`n = 358`) disajikan pada Tabel 4.2 (`metrics_tabular_comparison.md`), dengan visualisasi *Confusion Matrix* 300 DPI tersimpan pada `ai_pipeline/outputs/figures/cm_lgbm_pad_ufes.png`.

**Tabel 4.2 Metrik Evaluasi Per Kelas — LightGBM (Held-Out Test Split, `n = 358`)**

| Kelas | Support (`n`) | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `ACK` | 100 | 0.7849 | 0.7300 | 0.7565 |
| `BCC` | 144 | 0.8760 | 0.7847 | 0.8278 |
| `MEL` | 7 | 0.3000 | 0.4286 | 0.3529 |
| `NEV` | 39 | 0.7105 | 0.6923 | 0.7013 |
| `SCC` | 35 | 0.3774 | 0.5714 | 0.4545 |
| `SEK` | 33 | 0.6286 | 0.6667 | 0.6471 |

Pada LightGBM unimodal, terlihat bahwa data gejala klinis saja sudah cukup kuat membedakan `BCC` (F1 `0,8278`), `ACK` (F1 `0,7565`), dan `NEV` (F1 `0,7013`), tetapi masih kesulitan memisahkan `MEL` (F1 `0,3529`) dan `SCC` (F1 `0,4545`) yang sangat membutuhkan informasi morfologi dan pola warna dari citra visual.

Oleh karena itu, dilakukan kalibrasi **Multimodal Late Fusion** antara LightGBM dan CNN MobileNetV2 (*Two-Stage Transfer Learning* HAM10000 -> PAD-UFES-20) pada split validasi (`n = 308`). Hasil *grid search* (`metrics_cnn_fusion_comparison.md`) menunjukkan bahwa bobot **`w_cnn = 0,50` dan `w_lgbm = 0,50`** menghasilkan skor seleksi validasi tertinggi (`0,6324`, dengan *Val Macro F1* `0,6754` dan *Val Mean Cancer Recall* `0,5894`), mengungguli kombinasi bobot lain (`0,55/0,45` s.d. `0,80/0,20`).

Tabel 4.3 menampilkan perbandingan akhir model unimodal terhadap **Multimodal Late Fusion** pada *held-out test split* (`n = 358`), diikuti rincian per kelas Multimodal Late Fusion pada Tabel 4.4 (`metrics_fusion_per_class.csv`).

**Tabel 4.3 Perbandingan Unimodal vs Multimodal Late Fusion (Held-Out Test Split, `n = 358`)**

| Model | Test Acc | Test Macro F1 | Test Bal. Acc | Recall MEL (n=7) | Recall BCC (n=144) | Recall SCC (n=35) | Mean Cancer Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| CNN Direct (ImageNet -> PAD) | 0.5978 | 0.4951 | 0.4996 | 0.2857 | 0.6042 | 0.3429 | 0.4109 |
| CNN Two-Stage (HAM10000 -> PAD) | 0.6536 | 0.5533 | 0.5628 | 0.7143 | 0.8403 | 0.2571 | 0.6039 |
| LightGBM (9 Fitur Klinis) | 0.7207 | 0.6234 | 0.6456 | 0.4286 | 0.7847 | 0.5714 | 0.5949 |
| **Multimodal Late Fusion (`w_cnn=0.50, w_lgbm=0.50`)** | **0.7654** | **0.6880** | **0.6963** | **0.7143** | **0.8889** | 0.4857 | **0.6963** |

**Tabel 4.4 Metrik Per Kelas — Multimodal Late Fusion (Held-Out Test Split, `n = 358`)**

| Kelas | Support (`n`) | Precision | Recall | F1-Score | Perubahan F1 vs LightGBM |
|---|---:|---:|---:|---:|---:|
| `ACK` | 100 | 0.7917 | 0.7600 | 0.7755 | `+0.0190` |
| `BCC` | 144 | 0.8205 | 0.8889 | 0.8533 | `+0.0255` |
| `MEL` | 7 | 0.5000 | 0.7143 | 0.5882 | **`+0.2353`** |
| `NEV` | 39 | 0.7941 | 0.6923 | 0.7397 | `+0.0384` |
| `SCC` | 35 | 0.5484 | 0.4857 | 0.5152 | **`+0.0607`** |
| `SEK` | 33 | 0.6774 | 0.6364 | 0.6562 | `+0.0091` |

Penggabungan modalitas citra dan gejala klinis terbukti saling melengkapi secara nyata:
- **Seluruh 6 kelas mengalami peningkatan F1-Score** dibandingkan LightGBM tunggal, dengan lonjakan terbesar pada dua kelas kanker yang paling sulit: `MEL` (`+0,2353`, Recall naik dari `42,86%` menjadi `71,43%`) dan `SCC` (`+0,0607`, Precision naik dari `37,74%` menjadi `54,84%`).
- Secara keseluruhan, **Multimodal Late Fusion** mencapai **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`** (`+0,0646` di atas LightGBM dan `+0,1347` di atas CNN Two-Stage), serta **Mean Cancer Recall `0,6963`** (`+0,1014` di atas LightGBM dan `+0,0924` di atas CNN Two-Stage).

**Visualisasi Confusion Matrix Aktual (`ai_pipeline/outputs/figures/`):**

![Gambar 4.1 Confusion Matrix Model Tabular LightGBM pada Held-Out Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_lgbm_pad_ufes.png)

![Gambar 4.2 Confusion Matrix Multimodal Late Fusion pada Held-Out Test Split PAD-UFES-20 (n = 358)](../../ai_pipeline/outputs/figures/cm_fusion_pad_ufes.png)

*(Catatan G-09: Grafik Feature Importance LightGBM belum diekspor sebagai berkas PNG tersendiri pada direktori `ai_pipeline/outputs/figures/`.)*

### 4.3 Pembahasan Keterbatasan Ilmiah dan Integrasi REST API FastAPI

#### 4.3.1 Keterbatasan Ilmiah
1. **Ketidakstabilan Statistik Kelas Melanoma (`MEL`, `n = 7`):** Karena PAD-UFES-20 hanya memiliki 52 sampel `MEL` (2,26%), *held-out test split* hanya memuat `7` kasus `MEL`. Setiap perubahan 1 prediksi mengubah *Recall* `MEL` sebesar ~14,3% (`1/7`), sehingga angka Recall `71,43%` (5 dari 7 kasus terdeteksi) harus ditafsirkan secara hati-hati dan bukan sebagai jaminan klinis.
2. **Ketiadaan Kelas Kulit Sehat (*Healthy Skin*):** Keenam kelas pada model seluruhnya adalah kategori lesi/penyakit kulit. Ketika pengguna memindai kulit normal tanpa lesi, model *softmax* tetap memaksakan distribusi probabilitas ke salah satu dari 6 kelas tersebut (cenderung ke kelas jinak berisiko rendah seperti `NEV`).
3. **Bias Populasi Klinik Brasil:** Dataset PAD-UFES-20 berasal dari pasien klinik dermatologi di Brasil yang mayoritas memiliki profil warna kulit dan insidensi paparan UV berbeda dengan populasi Indonesia. Validasi klinis lokal mutlak diperlukan sebelum penggunaan medis formal.
4. **Dampak Penghapusan `biopsed`:** Meskipun menghapus `biopsed` mencegah skor uji tampak terlalu tinggi secara semu, langkah ini menjamin model benar-benar belajar dari gejala klinis yang tersedia sebelum tindakan biopsi.

#### 4.3.2 Integrasi Artefak `.joblib` ke REST API FastAPI Stateless
Artefak hasil pelatihan tabular (`lgbm_model.joblib` berukuran 889.500 byte, `tabular_encoder.joblib` 4.693 byte, `feature_schema.json` 2.371 byte) bersama `mobilenetv2.keras`, `fusion_config.json`, dan `diseases_catalog.json` telah diekspor ke `backend_api/artifacts/` lengkap dengan *checksum* SHA-256 pada `VERSIONS.txt`. Pada layanan `backend_api/app/services/lgbm_service.py`, seluruh normalisasi fitur (`L/P -> MALE/FEMALE`, `0/1 -> False/True`, urutan 9 fitur) dijaga identik dengan *pipeline* pelatihan.

Hasil verifikasi integrasi melalui `pytest` (**38 dari 38 tes lulus**):
- **Uji Paritas Numerik (`lgbm_parity_ref.json`):** Ketiga kasus profil risiko uji (profil risiko tinggi usia 68 th di `FACE` -> `BCC 57,54%`; profil risiko sedang usia 54 th di `FOREARM` -> `ACK 92,69%`; profil risiko rendah usia 26 th di `BACK` -> `NEV 97,03%`) menghasilkan selisih probabilitas **`< 1e-3`** antara *offline pipeline* dan endpoint `POST /api/v1/screenings/analyze`.
- **Performa & Privasi:** Inferensi paralel CNN + LightGBM pada mode *real* mencatat **median latensi `97 ms` (`0,097 s`)** pada 10 permintaan beruntun di server dan `87–1081 ms` pada pengujian langsung dari perangkat Android fisik (`docs/blackbox_test_sheet.md`), dengan `0` berkas foto ditulis ke disk server (*stateless*).

---

## BAB V
## KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

Berdasarkan seluruh tahapan eksperimen dan evaluasi aktual pada penelitian ini, diperoleh kesimpulan sebagai berikut:
1. Tahapan EDA dan prapemrosesan data pada dataset PAD-UFES-20 (2.298 baris, 26 kolom) berhasil mengatasi nilai hilang (rata-rata `17,55%`, dengan `34,99%` pada `gender`), menghilangkan *target leakage* melalui penghapusan kolom `biopsed` (yang bernilai `True` pada 100% kasus `BCC`, `MEL`, dan `SCC`) beserta 16 kolom non-aplikasi lainnya, serta menerapkan *Stratified Group Split* berdasarkan `patient_id` (`overlap = 0`) dan pengkodean `ColumnTransformer` (9 fitur -> 35 fitur terenkode) yang di-`fit` hanya pada split `train`.
2. Pada perbandingan 5 algoritma *machine learning* tabular di *held-out test split* (`n = 358`), **LightGBM** terpilih sebagai model terbaik dengan **Test Accuracy `72,07%`**, **Test Macro F1 `0,6234`**, **Test Balanced Accuracy `0,6456`**, dan **Mean Cancer Recall `0,5949`** (termasuk *Recall* `SCC` `57,14%` yang melampaui SVM `14,29%`, Random Forest `22,86%`, KNN `5,71%`, dan GaussianNB `8,57%`).
3. Penggabungan probabilitas LightGBM dengan CNN MobileNetV2 (*Two-Stage Transfer Learning*) melalui **Multimodal Late Fusion** dengan bobot terkalibrasi **`w_cnn = 0,50` dan `w_lgbm = 0,50`** meningkatkan performa secara menyeluruh menjadi **Test Accuracy `76,54%`**, **Test Macro F1 `0,6880`**, **Test Balanced Accuracy `0,6963`**, dan **Mean Cancer Recall `0,6963`**, serta meningkatkan *F1-Score* pada seluruh 6 kelas (termasuk lonjakan `MEL` sebesar `+0,2353` dan `SCC` sebesar `+0,0607`).
4. Artefak model `.joblib` dan konfigurasi *fusion* berhasil diintegrasikan pada REST API FastAPI *stateless* dengan kelulusan `38/38` `pytest`, paritas probabilitas `< 1e-3`, median latensi server `97 ms`, serta pengujian *end-to-end* pada perangkat Android fisik dalam rentang `87–1081 ms`.

### 5.2 Saran

1. **Pengembangan Dataset & Kelas Kulit Sehat:** Penelitian selanjutnya disarankan memperluas jumlah sampel kelas minoritas (`MEL` dan `SCC`), menambahkan kelas kulit normal/sehat (*healthy skin*), serta membangun dataset lokal berbasis populasi Indonesia bekerja sama dengan rumah sakit atau dokter spesialis kulit.
2. **Kalibrasi Probabilitas & Penyetelan Threshold Medis:** Untuk aplikasi skrining kesehatan, dapat diterapkan teknik kalibrasi probabilitas lanjutan (*Temperature Scaling* atau *Isotonic Regression*) serta penyesuaian *decision threshold* khusus kelas kanker guna meminimalkan risiko *False Negative* pada `SCC` dan `MEL`.
3. **Eksplorasi Interpretabilitas Model (SHAP / Feature Importance):** Menambahkan visualisasi kontribusi fitur gejala klinis per pasien menggunakan SHAP (*SHapley Additive exPlanations*) atau *Feature Importance* LightGBM agar hasil skrining semakin mudah dipahami secara klinis.
4. **Validasi Klinis Prospektif:** Sebelum aplikasi digunakan di lingkungan pelayanan kesehatan primer, diperlukan uji validasi klinis prospektif yang membandingkan keluaran triase sistem terhadap pemeriksaan langsung dokter spesialis kulit (Sp.KK/Sp.DVE).

---

## DAFTAR PUSTAKA

### Jurnal & Publikasi Internasional

Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324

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
