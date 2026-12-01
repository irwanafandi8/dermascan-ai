# Training Speed Benchmark & Profile Decision (T2.0)

## 1. Spesifikasi Lingkungan
- **OS / Platform:** `Windows-10-10.0.26200-SP0`
- **Python:** `3.10.6`
- **TensorFlow:** `2.17.1` (weights benchmark: `imagenet`)
- **GPU Terdeteksi (`tf.config.list_physical_devices('GPU')`):** `0` (`[]`)
- **CPU Logis:** `12` (`[PhysicalDevice(name='/physical_device:CPU:0', device_type='CPU')]`)
- **Batch Size:** `32` | **Ukuran Input:** `224x224x3` | **Langkah Uji:** `50` langkah (+ 3 langkah warm-up)

## 2. Hasil Pengukuran Kecepatan Aktual (50 Langkah)
| Fase | Konfigurasi Layer | Detik / Langkah | Sampel / Detik |
|---|---|---:|---:|
| **Fase A** | Backbone MobileNetV2 dibekukan (`trainable=False`) | `0.3462` s | `92.43` img/s |
| **Fase B** | 30 layer terakhir di-unfreeze (`lr=1e-4`) | `0.4275` s | `74.85` img/s |

## 3. Estimasi Durasi per Epoch & Total Pelatihan
| Skenario / Profil | Gambar Train Stage 1 | Steps/Epoch S1 | Menit/Epoch S1 (Fase A / B) | Menit/Epoch S2 (`1632` img, `51` step) (Fase A / B) | Est. Total Stage 1 | Est. Total Stage 2 |
|---|---:|---:|---:|---:|---:|---:|
| **Data Penuh ( jadwal GPU: S1 5+10, S2 8+20 )** | `8001` | `251` | `1.45` / `1.79` mnt | `0.29` / `0.36` mnt | `25.1` mnt | `9.6` mnt |
| **CPU-Fast ( cap 1500/kls: S1 3+4, S2 6+10 )** | `4159` | `130` | `0.75` / `0.93` mnt | `0.29` / `0.36` mnt | `6.0` mnt | `5.4` mnt |
| **CPU-Minimal ( cap 800/kls: S1 2+3, S2 5+6 )** | `3274` | `103` | `0.59` / `0.73` mnt | `0.29` / `0.36` mnt | `3.4` mnt | `3.7` mnt |

*(Catatan: estimasi total belum menghitung overhead evaluasi `val` di akhir tiap epoch sekitar ~15-20% tambahan waktu).*

## 4. Rekomendasi Keputusan Profil Training
- **Profil Direkomendasikan:** **`CPU-Fast`** (kunci YAML: `cpu_fast`)
- **Alasan:** Tidak ada GPU pada Windows native, namun CPU cepat (1.79 menit/epoch pada data penuh; 0.93 menit/epoch pada cap 1500/kelas). Profil `CPU-Fast` direkomendasikan sebagai pilihan aman non-GPU untuk sprint 7 hari (opsi data penuh juga layak dijalankan semalam).
