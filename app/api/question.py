"""Question routes — create, audit, apply audit to Question."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user, require_permission
from app.core.db import get_db
from app.services.equation_audit_service import audit_equation_report
from app.services import question_service as qs

router = APIRouter(
    prefix="/api/question",
    tags=["question"],
    dependencies=[Depends(get_current_user)],
)


class AuditBody(BaseModel):
    equation: str = Field(..., min_length=1)
    question_id: str | None = None


class CreateQuestionBody(BaseModel):
    stem: str = Field(..., min_length=1)
    options_json: str | None = None
    answer: str | None = None
    analysis: str | None = None
    knowledge_point_id: int | None = None
    difficulty: str = "medium"
    source: str = "manual"


class ApplyAuditBody(BaseModel):
    equation: str | None = None
    overall_status: str | None = None
    report: dict | None = None


def _map_q_error(exc: qs.QuestionServiceError) -> HTTPException:
    code = status.HTTP_400_BAD_REQUEST
    if exc.code == "QUESTION_NOT_FOUND":
        code = status.HTTP_404_NOT_FOUND
    return HTTPException(status_code=code, detail={"code": exc.code, "message": exc.message})


@router.post("/audit")
def audit_equation_route(
    body: AuditBody,
    _user=Depends(require_permission("question", "create")),
):
    return audit_equation_report(body.equation, question_id=body.question_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_question(
    body: CreateQuestionBody,
    db: Session = Depends(get_db),
    _user=Depends(require_permission("question", "create")),
):
    q = qs.create_question(
        db,
        stem=body.stem,
        options_json=body.options_json,
        answer=body.answer,
        analysis=body.analysis,
        knowledge_point_id=body.knowledge_point_id,
        difficulty=body.difficulty,
        source=body.source,
    )
    db.commit()
    db.refresh(q)
    return {
        "id": q.id,
        "stem": q.stem,
        "audit_status": q.audit_status,
        "difficulty": q.difficulty,
        "source": q.source,
    }


@router.post("/{question_id}/audit")
def apply_audit(
    question_id: int,
    body: ApplyAuditBody,
    db: Session = Depends(get_db),
    _user=Depends(require_permission("question", "update")),
):
    try:
        q = qs.apply_audit_to_question(
            db,
            question_id=question_id,
            equation=body.equation,
            overall_status=body.overall_status,
            report=body.report,
        )
        db.commit()
        db.refresh(q)
    except qs.QuestionServiceError as e:
        raise _map_q_error(e) from e
    return {"id": q.id, "audit_status": q.audit_status}


@router.get("/{question_id}")
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    _user=Depends(require_permission("question", "read")),
):
    from app.domain.teaching.models import Question

    q = db.get(Question, question_id)
    if q is None:
        raise HTTPException(status_code=404, detail="QUESTION_NOT_FOUND")
    return {
        "id": q.id,
        "stem": q.stem,
        "answer": q.answer,
        "audit_status": q.audit_status,
        "exam_id": q.exam_id,
        "difficulty": q.difficulty,
        "source": q.source,
    }
