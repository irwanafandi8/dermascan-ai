# DermaScan AI - Stateless FastAPI Backend

Layanan REST API in-memory untuk inferensi gabungan (CNN MobileNetV2 + LightGBM Late Fusion).
- **Stateless (Privasi Medis):** Foto pengguna dibaca di memori (`io.BytesIO`) dan tidak pernah ditulis ke disk.
- **Mode Mock (`USE_MOCK_MODELS=true`):** Mengembalikan respons deterministik sesuai kontrak `docs/project-kit/API.md` dan `fixtures/`.

## Setup & Menjalankan
```bash
pip install -r backend_api/requirements-api.txt
cd backend_api
# Mode mock (Windows PowerShell):
$env:USE_MOCK_MODELS="true"; uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Acuan kontrak: `docs/project-kit/API.md`.
