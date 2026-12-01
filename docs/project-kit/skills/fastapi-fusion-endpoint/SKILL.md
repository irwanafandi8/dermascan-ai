# Skill: fastapi-fusion-endpoint

Backend stateless + Late Fusion. Rujuk `API.md`, `fixtures/`, `ML_SPEC.md` bagian 5-6.

## Prosedur
1. **Lifespan (`app/main.py`):** muat 6 artefak sekali; `USE_MOCK_MODELS=true` -> `MockInferenceService`. Lakukan 1x warm-up inferensi. Simpan di `app.state`.
2. **Validasi gambar (tanpa disk):**
```python
raw = await image.read()
if len(raw) > 5 * 1024 * 1024: raise ApiError(413, "IMAGE_TOO_LARGE", "...")
try:
    img = Image.open(io.BytesIO(raw)); img.verify()
    img = Image.open(io.BytesIO(raw)); fmt = img.format
except Exception: raise ApiError(400, "INVALID_IMAGE_FORMAT", "...")
if fmt not in ("JPEG", "PNG"): raise ApiError(400, "INVALID_IMAGE_FORMAT", "...")
img = img.convert("RGB")
```
3. **Error format standar (WAJIB):**
```python
class ApiError(Exception):
    def __init__(self, status, code, message, details=None): ...
@app.exception_handler(ApiError)
async def api_error(_, e): return JSONResponse(e.status, {"status":"error","error_code":e.code,"message":e.message})
@app.exception_handler(RequestValidationError)
async def validation_error(_, e):
    return JSONResponse(status_code=422, content={"status":"error","error_code":"VALIDATION_ERROR",
        "message":"Data gejala tidak valid. Periksa kembali isian formulir.",
        "details":[{"field": ".".join(str(x) for x in err["loc"][1:]), "issue": err["msg"]} for err in e.errors()]})
@app.exception_handler(Exception)   # 500 INFERENCE_ERROR, jangan bocorkan stack trace
```
Gunakan `Form(..., ge=0, le=120)` dan `Literal`/Enum untuk `gender`, `body_location`, serta `Literal[0,1]` untuk gejala.
4. **CNN service:** `preprocess_pil(img)` **identik** dengan training -> `model.predict(x, verbose=0)` -> vektor 6 probabilitas urut `CLASS_ORDER`.
5. **LGBM service:** buat `DataFrame` satu baris dengan kolom `age, gender, region, itch, hurt, grew, bleed, changed, elevation` memakai mapping `feature_schema.json` (`L->MALE`, `0->'False'`, ...) -> `encoder.transform` -> `predict_proba`.
6. **Paralel:** `p_cnn, p_lgbm = await asyncio.gather(asyncio.to_thread(cnn.predict, img), asyncio.to_thread(lgbm.predict, row))`.
7. **Fusion:**
```python
p = w_cnn * p_cnn + w_lgbm * p_lgbm              # array 6, jumlah ~1
p = p / p.sum()
order = np.argsort(-p)[:3]
# persen: round(float(v) * 100, 2); primary = order[0]; cnn/lgbm_confidence = p_cnn[k]*100, p_lgbm[k]*100 untuk k=order[0]
```
8. **Tanpa disk, tanpa logging byte gambar.** Hitung `inference_time_ms` dengan `time.perf_counter()`.
9. **Verifikasi:** `cd backend_api && pytest -v`.
