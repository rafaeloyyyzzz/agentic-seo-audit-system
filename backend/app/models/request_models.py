from pydantic import BaseModel
from typing import List

class AuditRequest(BaseModel):
    website: str
    service: str
    market: str
    competitors: List[str]