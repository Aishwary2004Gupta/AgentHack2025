from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional

class Resource(BaseModel):
    title: str
    url: HttpUrl
    note: Optional[str] = None
    duration_min: Optional[int] = None
    type: str = Field(default="link", description="e.g., video | doc | article")

class Practice(BaseModel):
    title: str
    description: str
    starter_code: Optional[str] = None
    expected_output: Optional[str] = None

class LearningBundle(BaseModel):
    topic: str
    level: str
    minutes: int
    video: Optional[Resource] = None
    doc: Optional[Resource] = None
    practice: Optional[Practice] = None
    extras: List[Resource] = []