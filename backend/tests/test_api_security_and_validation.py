from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings
from app.database import Base, get_db
from app.main import app
from app.models.category import Category
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.question import Question
from app.models.quiz import Quiz
from app.models.user import User
from app.schemas.assignment import SubmissionCreate
from app.schemas.quiz import QuestionCreate
from app.schemas.user import UserRegister
from app.security import create_access_token, hash_password
from app.services import cache
from app.storage import validate_upload


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[tuple[TestClient, sessionmaker], None, None]:
    """An isolated SQLite app instance, with the optional Redis cache disabled."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    test_session = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr(cache, "cached_or_compute", lambda _key, _ttl, compute: compute())
    with TestClient(app) as test_client:
        yield test_client, test_session
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def _user(db: Session, email: str, role: str) -> User:
    user = User(full_name=email.split("@")[0], email=email, password_hash=hash_password("SecurePass123"), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _headers(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def test_teacher_cannot_list_another_teachers_draft(client: tuple[TestClient, sessionmaker]) -> None:
    test_client, session_factory = client
    with session_factory() as db:
        category = Category(name="Engineering")
        db.add(category)
        db.commit()
        first_teacher = _user(db, "first@example.com", "teacher")
        second_teacher = _user(db, "second@example.com", "teacher")
        db.add_all(
            [
                Course(title="First draft", teacher_id=first_teacher.id, category_id=category.id, level="beginner", status="draft"),
                Course(title="Second draft", teacher_id=second_teacher.id, category_id=category.id, level="beginner", status="draft"),
                Course(title="Public course", teacher_id=first_teacher.id, category_id=category.id, level="beginner", status="published"),
            ]
        )
        db.commit()

    response = test_client.get("/api/courses", headers=_headers(second_teacher))

    assert response.status_code == 200
    assert {item["title"] for item in response.json()["items"]} == {"Second draft", "Public course"}


def test_course_and_quiz_reject_invalid_references(client: tuple[TestClient, sessionmaker]) -> None:
    test_client, session_factory = client
    with session_factory() as db:
        teacher = _user(db, "teacher@example.com", "teacher")
        student = _user(db, "student@example.com", "student")
        category = Category(name="Science")
        db.add(category)
        db.commit()
        course = Course(title="Quiz course", teacher_id=teacher.id, category_id=category.id, level="beginner", status="published")
        db.add(course)
        db.commit()
        db.refresh(course)
        db.add(Enrollment(user_id=student.id, course_id=course.id))
        quiz = Quiz(course_id=course.id, title="Quiz", passing_score=1)
        db.add(quiz)
        db.commit()
        db.refresh(quiz)
        question = Question(quiz_id=quiz.id, question_text="Two plus two?", options=["3", "4"], correct_answer="4", score=1)
        db.add(question)
        db.commit()
        db.refresh(question)

    bad_category = test_client.post(
        "/api/courses",
        headers=_headers(teacher),
        json={"title": "Invalid category", "description": "", "categoryId": 9999, "level": "beginner"},
    )
    duplicate_answer = test_client.post(
        f"/api/quizzes/{quiz.id}/submit",
        headers=_headers(student),
        json={"answers": [{"questionId": question.id, "answer": "4"}, {"questionId": question.id, "answer": "3"}]},
    )
    unknown_answer = test_client.post(
        f"/api/quizzes/{quiz.id}/submit",
        headers=_headers(student),
        json={"answers": [{"questionId": 9999, "answer": "4"}]},
    )

    assert bad_category.status_code == 404
    assert duplicate_answer.status_code == 400
    assert unknown_answer.status_code == 400


def test_input_and_production_configuration_guards() -> None:
    with pytest.raises(ValidationError):
        UserRegister(full_name="Student", email="student@example.com", password="ü" * 37, role="student")
    with pytest.raises(ValidationError):
        SubmissionCreate(answer_url="javascript:alert(1)")
    with pytest.raises(ValidationError):
        QuestionCreate(question_text="Question", options=["same", "same"], correct_answer="same")
    with pytest.raises(ValueError):
        validate_upload("lesson.pdf", 10, "image/png")
    with pytest.raises(ValidationError):
        Settings(APP_ENV="production", JWT_SECRET="too-short")

    production = Settings(
        APP_ENV="production",
        JWT_SECRET="a" * 32,
        CLOUDINARY_CLOUD_NAME="cloud",
        CLOUDINARY_API_KEY="key",
        CLOUDINARY_API_SECRET="secret",
    )
    assert production.APP_ENV == "production"
