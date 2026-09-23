from datetime import datetime
from typing import Optional

from pydantic import Field, field_validator, model_validator

from app.schemas.common import CamelModel


class QuizCreate(CamelModel):
    course_id: int
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    passing_score: int = Field(ge=0)
    time_limit: Optional[int] = Field(default=None, ge=0)


class QuestionCreate(CamelModel):
    question_text: str = Field(min_length=1)
    options: list[str] = Field(min_length=2)
    correct_answer: str
    score: int = Field(default=1, ge=0)

    @field_validator("options")
    @classmethod
    def options_must_be_unique_and_nonempty(cls, value: list[str]) -> list[str]:
        normalized = [option.strip() for option in value]
        if any(not option for option in normalized):
            raise ValueError("Options cannot be blank")
        if len(set(normalized)) != len(normalized):
            raise ValueError("Options must be unique")
        return normalized

    @model_validator(mode="after")
    def correct_answer_must_be_an_option(self) -> "QuestionCreate":
        self.correct_answer = self.correct_answer.strip()
        if self.correct_answer not in self.options:
            raise ValueError("correctAnswer must match one of the provided options")
        return self


class QuestionOut(CamelModel):
    id: int
    quiz_id: int
    question_text: str
    options: list[str]
    score: int
    correct_answer: Optional[str] = None


class QuizOut(CamelModel):
    id: int
    course_id: int
    title: str
    description: Optional[str] = None
    passing_score: int
    time_limit: Optional[int] = None


class QuizDetailOut(QuizOut):
    questions: list[QuestionOut] = []


class QuizAnswerIn(CamelModel):
    question_id: int
    answer: str


class QuizSubmit(CamelModel):
    answers: list[QuizAnswerIn]


class QuizAttemptOut(CamelModel):
    id: int
    quiz_id: int
    student_id: int
    score: int
    submitted_at: datetime
    passed: bool
