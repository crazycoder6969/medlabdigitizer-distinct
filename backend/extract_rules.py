import re
from typing import List, Dict, Any, Tuple
import numpy as np

PATIENT_PATTERNS = {
    "name": re.compile(r"(?:Patient\s*Name|Name)\s*[:\-]\s*(?P<val>[A-Za-z .,'-]+)", re.I),
    "age": re.compile(r"\bAge\b\s*[:\-]\s*(?P<val>\d{1,3})", re.I),
    "sex": re.compile(r"\b(Sex|Gender)\b\s*[:\-]\s*(?P<val>[MF]|Male|Female)", re.I),
    "date": re.compile(r"\b(Date|Collected|Reported)\b\s*[:\-]\s*(?P<val>\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})", re.I),
    "patient_id": re.compile(r"\b(Patient\s*ID|MRN|UHID)\b\s*[:\-]\s*(?P<val>[A-Za-z0-9\-]+)", re.I),
}

ROW_VALUE = re.compile(r"([-+]?\d+\.?\d*)")
ROW_UNIT  = re.compile(r"(%|g\/dL|mg\/dL|mmol\/L|\/\u00B5L|10\^3\/\u00B5L|IU\/L|ng\/mL|mg\/L|mm\/hr|cells\/\u00B5L)", re.I)

def join_tokens_to_lines(tokens: List[Dict[str, Any]], y_tol: int = 8) -> List[str]:
    # group by y using simple clustering
    lines = []
    if not tokens:
        return lines
    toks = sorted(tokens, key=lambda t: (t["page"], t["bbox"]["top"], t["bbox"]["left"]))
    current_y = toks[0]["bbox"]["top"]
    buf = []
    for t in toks:
        top = t["bbox"]["top"]
        if abs(top - current_y) <= y_tol:
            buf.append(t["text"])
        else:
            lines.append(" ".join(buf))
            buf = [t["text"]]
            current_y = top
    if buf:
        lines.append(" ".join(buf))
    return lines

def extract_patient_fields(lines: List[str]) -> Dict[str, Any]:
    out = {}
    for key, pat in PATIENT_PATTERNS.items():
        for ln in lines:
            m = pat.search(ln)
            if m:
                out[key] = m.group("val")
                break
    if "age" in out:
        try:
            out["age"] = int(out["age"])
        except Exception:
            pass
    return out

def detect_test_rows(lines: List[str]) -> List[Dict[str, Any]]:
    rows = []
    for ln in lines:
        # heuristic: find a value and maybe a unit; name is the leading text
        valm = ROW_VALUE.search(ln)
        if valm:
            value = valm.group(1)
            unitm = ROW_UNIT.search(ln)
            unit = unitm.group(1) if unitm else None
            name = ln.split(str(value))[0].strip(" :-\t")
            if len(name) > 1 and any(c.isalpha() for c in name):
                rows.append({"name": name, "value": value, "unit": unit})
    return rows
