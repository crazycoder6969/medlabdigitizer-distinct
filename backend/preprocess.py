import cv2, numpy as np
from pdf2image import convert_from_bytes
from typing import List, Tuple

def pdf_bytes_to_images(pdf_bytes: bytes, dpi: int = 300) -> List[np.ndarray]:
    pages = convert_from_bytes(pdf_bytes, dpi=dpi)
    return [cv2.cvtColor(np.array(p), cv2.COLOR_RGB2BGR) for p in pages]

def to_gray(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

def deskew(gray: np.ndarray) -> np.ndarray:
    # compute angle via minAreaRect on edges
    bin_img = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
    coords = np.column_stack(np.where(bin_img > 0))
    if coords.size == 0:
        return gray
    rect = cv2.minAreaRect(coords.astype(np.float32))
    angle = rect[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    (h, w) = gray.shape[:2]
    M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
    return cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def enhance(gray: np.ndarray) -> np.ndarray:
    # CLAHE + Sauvola fallback
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    eq = clahe.apply(gray)
    try:
        # Sauvola via ximgproc if available
        thresh = cv2.ximgproc.niBlackThreshold(eq, 255, cv2.THRESH_BINARY, 25, -0.2, binarizationMethod=cv2.ximgproc.BINARIZATION_SAUVOLA)
    except Exception:
        _, thresh = cv2.threshold(eq, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    return thresh

def preprocess_image(img: np.ndarray) -> np.ndarray:
    g = to_gray(img)
    g = deskew(g)
    g = enhance(g)
    return g
