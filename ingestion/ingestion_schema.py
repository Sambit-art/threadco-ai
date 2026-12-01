from datetime import date
from typing import Literal

from pydantic import BaseModel


class Chunk(BaseModel):
    id: str
    doc_id: str
    text: str
    section_path: str          # e.g. "Travel Policy > International > Visas"
    department: str
    access_level: Literal["public", "internal", "restricted"]
    effective_date: date
    version: int
    embedding: list[float] | None = None