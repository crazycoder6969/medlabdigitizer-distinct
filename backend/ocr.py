from typing import List, Dict, Any, Tuple
import numpy as np
from paddleocr import PaddleOCR

_ocr = None

def get_ocr(lang='en'):
    global _ocr
    if _ocr is None:
        _ocr = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)
    return _ocr

def run_ocr(img: np.ndarray, page_index: int = 0) -> List[Dict[str, Any]]:
    ocr = get_ocr()
    result = ocr.ocr(img, cls=True)
    tokens = []
    for line in result[0]:
        bbox_points, (text, conf) = line
        xs = [p[0] for p in bbox_points]
        ys = [p[1] for p in bbox_points]
        left, top = int(min(xs)), int(min(ys))
        width, height = int(max(xs) - left), int(max(ys) - top)
        tokens.append({
            "text": text,
            "bbox": {"left": left, "top": top, "width": width, "height": height},
            "conf": float(conf),
            "page": page_index
        })
    return tokens
