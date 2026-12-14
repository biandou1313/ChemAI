"""ExamRecord lifecycle APIs."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.services import exam_service as exams

router = APIRouter(
    prefix="/api/exam",
    tags=["exam"],
    dependencies=[Depends(get_current_user)],
)


class CreateExamBody(BaseModel):
    class_id: int
    title: str | None = None
    name: str | None = None  # Doc24 alias
    exam_date: date | None = None
    exam_type: str = "practice"


class AttachQuestionsBody(BaseModel):
    question_ids: list[int] | None = None
    set_id: int | None = None


def _require_teacher_id(user: CurrentUser) -> int:
    if user.teacher_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
    return user.teacher_id


def _map_exam_error(exc: exams.ExamServiceError) -> HTTPException:
    code = status.HTTP_400_BAD_REQUEST
    if exc.code in {"EXAM_NOT_FOUND", "CLASS_NOT_FOUND", "QUESTION_NOT_FOUND", "SET_NOT_FOUND", "QUESTION_NOT_ON_EXAM"}:
        code = status.HTTP_404_NOT_FOUND
    elif exc.code in {"EXAM_FORBIDDEN", "SET_FORBIDDEN"}:
        code = status.HTTP_403_FORBIDDEN
    detail: dict = {"code": exc.code, "message": exc.message}
    if exc.details:
        detail["details"] = exc.details
    return HTTPException(status_code=code, detail=detail)


@router.get("")
def list_exams(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "read")),
):
    tid = _require_teacher_id(user)
    rows = exams.list_exams_for_teacher(db, teacher_id=tid)
    return {"items": [exams.exam_to_dict(e) for e in rows]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_exam(
    body: CreateExamBody,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "create")),
):
    tid = _require_teacher_id(user)
    title = body.title or body.name
    if not title:
        raise HTTPException(status_code=400, detail="title or name required")
    try:
        exam = exams.create_exam(
            db,
            class_id=body.class_id,
            title=title,
            teacher_id=tid,
            school_id=user.school_id,
            exam_date=body.exam_date,
            exam_type=body.exam_type,
        )
        db.commit()
        db.refresh(exam)
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e
    return exams.exam_to_dict(exam)


@router.get("/{exam_id}/questions")
def get_exam_questions(
    exam_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "read")),
):
    try:
        exam = exams.get_exam(db, exam_id)
        exams.assert_exam_owner(exam, teacher_id=user.teacher_id, role=user.role)
        qs = exams.list_exam_questions(db, exam_id)
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e
    return {
        "items": [
            {
                "id": q.id,
                "stem": q.stem,
                "audit_status": q.audit_status,
                "difficulty": q.difficulty,
                "source": q.source,
            }
            for q in qs
        ]
    }


@router.post("/{exam_id}/questions")
def attach_questions(
    exam_id: int,
    body: AttachQuestionsBody,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "update")),
):
    if not body.question_ids and body.set_id is None:
        raise HTTPException(status_code=400, detail="question_ids or set_id required")
    try:
        attached = exams.attach_questions(
            db,
            exam_id=exam_id,
            teacher_id=user.teacher_id,
            role=user.role,
            question_ids=body.question_ids,
            set_id=body.set_id,
        )
        db.commit()
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e
    return {"attached": [q.id for q in attached]}


@router.delete("/{exam_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_question(
    exam_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "update")),
):
    try:
        exams.remove_question(
            db,
            exam_id=exam_id,
            question_id=question_id,
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e


@router.post("/{exam_id}/publish")
def publish_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "publish")),
):
    try:
        exam = exams.publish_exam(
            db,
            exam_id=exam_id,
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
        db.refresh(exam)
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e
    return exams.exam_to_dict(exam)


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "delete")),
):
    try:
        exams.delete_draft_exam(
            db,
            exam_id=exam_id,
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
    except exams.ExamServiceError as e:
        raise _map_exam_error(e) from e
