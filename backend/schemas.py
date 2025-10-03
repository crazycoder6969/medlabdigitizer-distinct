from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class BBox(BaseModel):
    left: int
    top: int
    width: int
    height: int

class Token(BaseModel):
    text: str
    bbox: BBox
    conf: float
    page: int

class TestItem(BaseModel):
    name: str
    value: str
    unit: Optional[str] = None
    confidence: float = 1.0

class Patient(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    dob: Optional[str] = None
    date: Optional[str] = None
    patient_id: Optional[str] = None

class ExtractResult(BaseModel):
    patient: Patient
    tests: List[TestItem] = Field(default_factory=list)
    tokens: Optional[List[Token]] = None
    meta: Dict[str, Any] = Field(default_factory=dict)
