from typing import Dict, Any, List
from . import extract_rules
from .schemas import ExtractResult, Patient, TestItem, Token

def infer_from_tokens(tokens: List[dict]) -> ExtractResult:
    lines = extract_rules.join_tokens_to_lines(tokens)
    patient_fields = extract_rules.extract_patient_fields(lines)
    tests_rows = extract_rules.detect_test_rows(lines)
    tests = [TestItem(**r, confidence=0.75) for r in tests_rows]
    return ExtractResult(patient=Patient(**patient_fields), tests=tests, tokens=None, meta={})
