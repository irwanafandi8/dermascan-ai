"""Sync full verbatim code from notebooks/DermaScan_KB_LightGBM_PAD_UFES_20.ipynb
and backend_api/app/services/lgbm_service.py into docs/laporan/laporan_kecerdasan_buatan.md
(Bab 3.3.1 s.d. 3.3.12).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = REPO_ROOT / "notebooks" / "DermaScan_KB_LightGBM_PAD_UFES_20.ipynb"
LGBM_SVC_PATH = REPO_ROOT / "backend_api" / "app" / "services" / "lgbm_service.py"
KB_MD_PATH = REPO_ROOT / "docs" / "laporan" / "laporan_kecerdasan_buatan.md"


def get_cell_code(cells: list[dict], idx: int) -> str:
    return "".join(cells[idx]["source"]).strip("\n")


def build_12_blocks() -> list[str]:
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    cells = nb["cells"]

    c1 = get_cell_code(cells, 2)
    c2 = get_cell_code(cells, 4)
    c3 = get_cell_code(cells, 6)

    # Split Cell 8 (Tahap 4 & 5) at `def build_preprocessor()`
    c45 = get_cell_code(cells, 8)
    idx_pre = c45.index("def build_preprocessor()")
    c4 = c45[:idx_pre].rstrip()
    c5 = c45[idx_pre:].strip()

    c6 = get_cell_code(cells, 10)

    # Split Cell 12 (Tahap 7 & 8): Tahap 7 = evaluate_predictions + Baseline Mayoritas + 4 baselines;
    # Tahap 8 = LGBMClassifier config + .fit() + print res_df
    c78 = get_cell_code(cells, 12)
    idx_lgbm = c78.index("# 1. LightGBM (Model Utama)")
    idx_base = c78.index("# 2-5. Empat Model Pembanding")
    idx_res = c78.index("res_df = pd.DataFrame(results)")
    c7 = (c78[:idx_lgbm].rstrip() + "\n\n" + c78[idx_base:idx_res].rstrip()).strip()
    c8 = (c78[idx_lgbm:idx_base].rstrip() + "\n\n" + c78[idx_res:].rstrip()).strip()

    # Split Cell 14 (Tahap 9 & 10): Tahap 9 = classification_report + CM + 5-Fold CV;
    # Tahap 10 = Top-15 Feature Importance extraction & plot
    c910 = get_cell_code(cells, 14)
    idx_fi = c910.index("top15 = sorted(")
    idx_cv = c910.index("# Validasi Silang 5-Fold")
    c9_head = c910[:idx_fi].rstrip()
    c10_fi = c910[idx_fi:idx_cv].rstrip()
    c9_cv = c910[idx_cv:].strip()
    c9 = (c9_head + "\nplt.tight_layout()\nplt.show()\n\n" + c9_cv).strip()
    c10 = (
        "fig, ax = plt.subplots(figsize=(8, 5.5))\n"
        + c10_fi.replace("axes[1]", "ax")
    ).strip()

    c11 = get_cell_code(cells, 16)

    # Tahap 12: Core FastAPI inference service from backend_api/app/services/lgbm_service.py
    svc_text = LGBM_SVC_PATH.read_text(encoding="utf-8")
    idx_payload = svc_text.index("def payload_to_model_dataframe(")
    c12 = svc_text[idx_payload:].strip()

    headers = [
        "# Colab: Tahap 1 | Repo: ai_pipeline/configs/lgbm_pad_ufes.yaml",
        "# Colab: Tahap 2 | Repo: ai_pipeline/scripts/validate_datasets.py",
        "# Colab: Tahap 3 | Repo: ai_pipeline/src/tabular/eda_cleaning.py",
        "# Colab: Tahap 4 | Repo: ai_pipeline/src/tabular/preprocess.py",
        "# Colab: Tahap 5 | Repo: ai_pipeline/src/tabular/preprocess.py",
        "# Colab: Tahap 6 | Repo: ai_pipeline/scripts/prepare_splits.py",
        "# Colab: Tahap 7 | Repo: ai_pipeline/scripts/train_lgbm.py",
        "# Colab: Tahap 8 | Repo: ai_pipeline/scripts/train_lgbm.py",
        "# Colab: Tahap 9 | Repo: ai_pipeline/scripts/eval_kb_extra.py",
        "# Colab: Tahap 10 | Repo: ai_pipeline/scripts/eval_kb_extra.py",
        "# Colab: Tahap 11 | Repo: ai_pipeline/scripts/export_to_backend.py",
        "# Colab: Tahap 12 | Repo: backend_api/app/services/lgbm_service.py",
    ]
    raw_blocks = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12]
    return [f"```python\n{h}\n{b}\n```" for h, b in zip(headers, raw_blocks)]


def main():
    md_text = KB_MD_PATH.read_text(encoding="utf-8")
    new_blocks = build_12_blocks()

    py_pattern = re.compile(r"```python\s*\n.*?```", re.DOTALL)
    matches = list(py_pattern.finditer(md_text))
    assert len(matches) == 12, f"Expected 12 python code blocks in KB report, found {len(matches)}"

    out_parts = []
    last_end = 0
    for m, replacement in zip(matches, new_blocks):
        out_parts.append(md_text[last_end:m.start()])
        out_parts.append(replacement)
        last_end = m.end()
    out_parts.append(md_text[last_end:])

    updated = "".join(out_parts)
    KB_MD_PATH.write_text(updated, encoding="utf-8")
    total_lines = sum(len(b.splitlines()) - 2 for b in new_blocks)
    print(f"[OK] Synced 12 verbatim code blocks ({total_lines} total lines of code) into {KB_MD_PATH.name}")


if __name__ == "__main__":
    main()
