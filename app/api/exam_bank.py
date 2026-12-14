"""Exam-bank QuestionSet APIs."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.domain.identity.models import ROLE_ADMIN
from app.services import exam_bank_service as bank

router = APIRouter(
    prefix="/api/exam-bank",
    tags=["exam-bank"],
    dependencies=[Depends(get_current_user)],
)


class CreateSetBody(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    region: str | None = None
    year: int | None = None
    description: str | None = None
    source_note: str | None = None


class ImportBody(BaseModel):
    question_ids: list[int] = Field(..., min_length=1)


def _require_teacher_id(user: CurrentUser) -> int:
    if user.teacher_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
    return user.teacher_id


def _map_bank_error(exc: bank.ExamBankError) -> HTTPException:
    code = status.HTTP_400_BAD_REQUEST
    if exc.code in {"SET_NOT_FOUND", "ITEM_NOT_FOUND", "QUESTION_NOT_FOUND"}:
        code = status.HTTP_404_NOT_FOUND
    elif exc.code in {"SET_FORBIDDEN", "PRESET_READONLY", "PRESET_NOT_DELETABLE"}:
        code = status.HTTP_403_FORBIDDEN
    return HTTPException(status_code=code, detail={"code": exc.code, "message": exc.message})


@router.get("/exam-sets")
def list_exam_sets(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "read")),
):
    tid = _require_teacher_id(user)
    rows = bank.list_sets_for_teacher(db, teacher_id=tid)
    return {"items": [bank.set_to_dict(s) for s in rows]}


@router.post("/exam-sets", status_code=status.HTTP_201_CREATED)
def create_exam_set(
    body: CreateSetBody,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "create")),
):
    tid = _require_teacher_id(user)
    qs = bank.create_set(
        db,
        teacher_id=tid,
        name=body.name,
        region=body.region,
        year=body.year,
        description=body.description,
        source_note=body.source_note,
    )
    db.commit()
    db.refresh(qs)
    return bank.set_to_dict(qs)


@router.get("/exam-sets/{set_id}")
def get_exam_set(
    set_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "read")),
):
    try:
        qs = bank.get_set(db, set_id)
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e
    if user.role != ROLE_ADMIN and not qs.is_system_preset and qs.teacher_id != user.teacher_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
    return bank.set_to_dict(qs)


@router.get("/exam-sets/{set_id}/questions")
def list_set_questions(
    set_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "read")),
):
    try:
        rows = bank.list_set_questions(
            db,
            set_id=set_id,
            teacher_id=user.teacher_id,
            role=user.role,
        )
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e
    return {
        "items": [
            {
                "id": q.id,
                "stem": q.stem,
                "audit_status": q.audit_status,
                "difficulty": q.difficulty,
                "source": q.source,
            }
            for q in rows
        ]
    }


@router.delete("/exam-sets/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam_set(
    set_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "delete")),
):
    try:
        bank.delete_set(db, set_id=set_id, teacher_id=user.teacher_id, role=user.role)
        db.commit()
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e


@router.post("/exam-sets/{set_id}/import-questions")
def import_questions(
    set_id: int,
    body: ImportBody,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "update")),
):
    try:
        items = bank.import_questions(
            db,
            set_id=set_id,
            question_ids=body.question_ids,
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e
    return {"imported": [i.question_id for i in items]}


@router.delete("/exam-sets/{set_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def unlink_question(
    set_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "update")),
):
    try:
        bank.unlink_question(
            db,
            set_id=set_id,
            question_id=question_id,
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e


# Doc24 alias
@router.post("/import-questions")
def import_questions_alias(
    body: dict,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam_bank", "update")),
):
    set_id = body.get("set_id")
    question_ids = body.get("question_ids") or []
    if not set_id or not question_ids:
        raise HTTPException(status_code=400, detail="set_id and question_ids required")
    try:
        items = bank.import_questions(
            db,
            set_id=int(set_id),
            question_ids=[int(x) for x in question_ids],
            teacher_id=user.teacher_id,
            role=user.role,
        )
        db.commit()
    except bank.ExamBankError as e:
        raise _map_bank_error(e) from e
    return {"imported": [i.question_id for i in items]}
