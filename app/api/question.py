"""Question routes — create, audit, apply audit to Question, similar search."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import ExamRecord
from app.services.equation_audit_service import audit_equation_report
from app.services import exam_export_service as export_svc
from app.services import exam_service as exams
from app.services import question_service as qs
from app.services import question_vector_service as qvs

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


@router.get("/export/{record_id}")
def export_exam_paper(
    record_id: int,
    format: str = Query(default="docx"),
    with_answers: bool = Query(default=False),
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("exam", "read")),
):
    if format.lower() != "docx":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "UNSUPPORTED_FORMAT", "message": f"format={format}"},
        )
    try:
        exam = exams.get_exam(db, record_id)
        exams.assert_exam_owner(exam, teacher_id=user.teacher_id, role=user.role)
    except exams.ExamServiceError as e:
        code = status.HTTP_404_NOT_FOUND if e.code == "EXAM_NOT_FOUND" else status.HTTP_403_FORBIDDEN
        if e.code not in {"EXAM_NOT_FOUND", "EXAM_FORBIDDEN"}:
            code = status.HTTP_400_BAD_REQUEST
        raise HTTPException(status_code=code, detail={"code": e.code, "message": e.message}) from e

    questions = exams.list_exam_questions(db, record_id)
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "EMPTY_EXAM", "message": "exam has no questions"},
        )

    school_name = _school_name_for_exam(db, exam)
    payload = [
        export_svc.question_dict_from_orm(q) for q in questions
    ]
    try:
        buf = export_svc.export_exam_to_docx(
            payload,
            exam_name=exam.title,
            school_name=school_name,
            with_answers=with_answers,
        )
    except export_svc.ExamExportError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        ) from e

    filename = f"exam_{record_id}.docx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _school_name_for_exam(db: Session, exam: ExamRecord) -> str:
    clazz = db.get(Class, exam.class_id)
    if clazz is None:
        return ""
    grade = db.get(Grade, clazz.grade_id)
    if grade is None:
        return ""
    school = db.get(School, grade.school_id)
    return school.name if school else ""


@router.get("/similar")
def similar_questions(
    knowledge_points: list[str] | None = Query(default=None),
    kp: str | None = Query(default=None, description="Comma-separated knowledge points"),
    q: str | None = Query(default=None, description="Optional free-text keyword"),
    difficulty: str | None = Query(default=None),
    limit: int = Query(default=5, ge=1, le=50),
    db: Session = Depends(get_db),
    _user=Depends(require_permission("question", "read")),
):
    kps: list[str] = list(knowledge_points or [])
    if kp:
        kps.extend(p.strip() for p in kp.split(",") if p.strip())
    corpus = qvs.load_corpus_from_db(db)
    hits = qvs.retrieve_similar(
        knowledge_points=kps,
        corpus=corpus,
        difficulty=difficulty,
        query_text=q,
        limit=limit,
    )
    return {
        "items": [
            {
                "question_id": h.question_id,
                "score": h.score,
                "stem": h.stem,
                "knowledge_points": h.knowledge_points,
                "difficulty": h.difficulty,
                "source": h.source,
            }
            for h in hits
        ]
    }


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
