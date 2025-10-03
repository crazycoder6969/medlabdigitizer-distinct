from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from typing import List, Dict, Any
import io, os, base64, cv2, json
from .preprocess import pdf_bytes_to_images, preprocess_image
from .ocr import run_ocr
from .inference import infer_from_tokens
from . import storage

app = FastAPI(title="MedLabDigitizer", version="0.1.0")

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATIC = os.path.join(BASE, "frontend")
if os.path.isdir(STATIC):
    app.mount("/ui", StaticFiles(directory=STATIC, html=True), name="ui")


@app.get("/")
def root():
    html = f"""<html><meta http-equiv='refresh' content='0; url=/ui/index.html' /></html>"""
    return HTMLResponse(html)


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    # pdf or image?
    ext = (file.filename or "").lower()
    images = []
    if ext.endswith(".pdf"):
        images = pdf_bytes_to_images(content, dpi=300)
    else:
        data = np.frombuffer(content, dtype='uint8')
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        images = [img]

    all_tokens = []
    annotated_images = []
    for i, img in enumerate(images):
        proc = preprocess_image(img)
        tokens = run_ocr(proc, page_index=i)
        all_tokens.extend(tokens)

        # draw boxes for preview
        anno = cv2.cvtColor(proc, cv2.COLOR_GRAY2BGR)
        for t in tokens:
            b = t["bbox"]
            cv2.rectangle(anno, (b["left"], b["top"]), (b["left"]+b["width"], b["top"]+b["height"]), (0,255,0), 1)
        _, buf = cv2.imencode('.png', anno)
        annotated_images.append(base64.b64encode(buf.tobytes()).decode('ascii'))

    result = infer_from_tokens(all_tokens)
    result.tokens = None  # do not return tokens by default (toggle for debug)
    result.meta = {"pages": len(images), "source": file.filename}

    return JSONResponse({
        "result": result.model_dump(),
        "preview": annotated_images
    })


@app.post("/correct")
async def correct(payload: Dict[str, Any]):
    # expects: original meta + corrected fields/tests
    path = storage.save_correction(payload)
    return {"saved": path}
