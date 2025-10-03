import json, os, time
from typing import Dict, Any

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FINAL_DIR = os.path.join(BASE, "data", "final_reports")
CORR_DIR = os.path.join(BASE, "data", "corrections")
UPLOADS_DIR = os.path.join(BASE, "data", "uploads")

for d in (FINAL_DIR, CORR_DIR, UPLOADS_DIR):
    os.makedirs(d, exist_ok=True)

def save_upload(filename: str, content: bytes) -> str:
    path = os.path.join(UPLOADS_DIR, f"{int(time.time())}_{filename}")
    with open(path, "wb") as f:
        f.write(content)
    return path

def save_final(json_obj: Dict[str, Any]) -> str:
    path = os.path.join(FINAL_DIR, f"final_{int(time.time())}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(json_obj, f, ensure_ascii=False, indent=2)
    return path

def save_correction(correction: Dict[str, Any]) -> str:
    path = os.path.join(CORR_DIR, f"correction_{int(time.time())}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(correction, f, ensure_ascii=False, indent=2)
    return path
