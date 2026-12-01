# Skill: ml-train-evaluate-export

Pelatihan lokal non-Colab, evaluasi, ekspor. Rujuk `ML_SPEC.md` dan `DATA_SPEC.md`.

## Prosedur
1. **Reproducibility:** `seed_everything(42)` (random, numpy, tensorflow); `pathlib.Path`; YAML; `argparse --config`; log ke `outputs/logs/`.
2. **Anti-leakage:** pakai split bersama (`pad_ufes_splits.csv`, `ham10000_splits.csv`); drop kolom terlarang; `fit` transformer **hanya train**.
3. **Class order:** `CLASS_ORDER = ["ACK","BCC","MEL","NEV","SCC","SEK"]`; assert di setiap model/artefak.
4. **Imbalance:** `class_weight='balanced'` (`sklearn.utils.class_weight.compute_class_weight('balanced', classes=np.arange(6), y=y_train)` -> dict untuk Keras).
5. **Training CNN:** checkpoint tiap epoch (`ModelCheckpoint`), `EarlyStopping(restore_best_weights=True)`, dukung `--resume`; baca dari cache 224.
6. **Evaluasi:** `classification_report(output_dict=True)` per kelas + `support`; Confusion Matrix (`plt.savefig(dpi=300)`); Macro F1; Balanced Accuracy; sorot Recall MEL/BCC/SCC; (P2) ROC-AUC OvR.
7. **Output wajib (outputs/):** `figures/cm_cnn_ham10000.png, cm_cnn_pad_ufes.png, cm_lgbm_pad_ufes.png, cm_fusion_pad_ufes.png, cnn_stage1_curves.png, cnn_stage2_curves.png, eda_*.png`; `tables/metrics_tabular_comparison.{csv,md}`, `metrics_cnn_fusion_comparison.{csv,md}`.
8. **Ekspor:** `export_to_backend.py` menyalin 6 artefak, memverifikasi urutan kelas + membuat `VERSIONS.txt`.
9. **Dilarang:** menulis angka metrik secara manual di dokumen; mengubah split setelah melihat hasil test.
