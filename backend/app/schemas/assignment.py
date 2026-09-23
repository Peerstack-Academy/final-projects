from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

from pydantic import Field, field_validator

from app.schemas.common import CamelModel


class AssignmentCreate(CamelModel):
    course_id: int
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    deadline: datetime
    max_score: int = Field(default=100, ge=1)


class AssignmentOut(CamelModel):
    id: int
    course_id: int
    title: str
    description: Optional[str] = None
    deadline: datetime
    max_score: int


class SubmissionCreate(CamelModel):
    answer_url: str = Field(min_length=1, max_length=1024)

    @field_validator("answer_url")
    @classmethod
    def answer_url_must_be_http_url(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("answerUrl must be an absolute http(s) URL")
        return value


class SubmissionGrade(CamelModel):
    score: int = Field(ge=0)
    feedback: Optional[str] = None


class SubmissionOut(CamelModel):
    id: int
    assignment_id: int
    student_id: int
    answer_url: str
    score: Optional[int] = None
    feedback: Optional[str] = None
    is_late: bool
    submitted_at: datetime
