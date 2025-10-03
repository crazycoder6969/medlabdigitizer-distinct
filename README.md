# MedLabDigitizer (Distinct Variant)

A distinct implementation of **Lab Report Digitization and Structured Data Extraction** that fulfills the lab assignment while differing in design and tech choices from peers' repositories.

## What makes this distinct
- **OCR**: Uses `PaddleOCR` with angle classification and a bbox-conserving postprocessor (others used Tesseract/DocTR).
- **Preprocessing**: Deterministic OpenCV pipeline with adaptive deskew + CLAHE and Sauvola threshold fallback.
- **Extraction**: Hybrid rule engine + **spaCy** NER fine-tuned for BIO labels (`B-PNAME`, `B-AGE`, `B-TEST`, `B-VALUE`, `B-UNIT`).
- **UI**: Single-page app with **canvas-based bbox overlay** and inline confidence bars, keyboard-driven corrections (J/K/N/E).
- **Storage & Retraining**: Corrections saved as token-level JSONL; `retrain.py` builds/update a spaCy model.
- **API**: FastAPI endpoints with Swagger; returns **annotated image** plus JSON with confidences and token indices.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload
# open http://127.0.0.1:8000/docs   or   frontend/index.html in a static server
```
> Ensure Tesseract is **not** required—this repo uses PaddleOCR (pip-installed); for pdfs we use `pdf2image` which needs poppler installed.

## Key Commands
- Upload & extract: via Swagger `/upload` or the web form (`frontend/index.html`)
- Save corrections: `/correct`
- Retrain on corrections: `python backend/retrain.py`
- Evaluate (toy): `python backend/evaluate.py`

## Structure
```
backend/
  app.py                # FastAPI routes
  preprocess.py         # PDF->image, deskew, denoise
  ocr.py                # PaddleOCR wrapper -> tokens with bbox/conf
  extract_rules.py      # regex + bbox heuristics
  inference.py          # combine model + rules -> final JSON
  schemas.py            # Pydantic models for IO
  storage.py            # save/load confirmed & corrections
  model_train.py        # build spaCy project and train
  retrain.py            # convenience retrain script
  evaluate.py           # minimal evaluation
  requirements.txt
frontend/
  index.html            # distinct UI with canvas overlay
  styles.css
  app.js
data/
  uploads/              # incoming files
  final_reports/        # confirmed
  corrections/          # token-level corrections (JSONL)
  training_data/        # prepared NER training files
```

## Assignment mapping
- File input & preprocessing → `preprocess.py`
- OCR & tokenization (bbox) → `ocr.py`
- Rule-based + ML extraction → `extract_rules.py` + `inference.py` (+ `spaCy` model)
- HITL review UI → `frontend/*` + `/correct`
- JSON output + confidences → `/upload` response
- Continuous learning → `retrain.py` (spaCy)
- API & Swagger → `backend/app.py`

## Sample JSON Output
```json
{
  "patient": {"name": "John Doe", "age": 42, "sex": "M"},
  "tests": [
    {"name": "Hemoglobin", "value": "13.5", "unit": "g/dL", "confidence": 0.91}
  ],
  "meta": {"pages": 1, "source": "upload.pdf"}
}
```

---

> Educational use only. Not a medical device.
