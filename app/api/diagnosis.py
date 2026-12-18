"""Barrier diagnosis APIs — Doc 26."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.services import diagnosis_service as diagnosis

router = APIRouter(
    prefix="/api/diagnosis",
    tags=["diagnosis"],
    dependencies=[Depends(get_current_user)],
)


class OverrideBody(BaseModel):
    barrier_type: str = Field(..., description="concept | reading | expression")
    reason: str = Field(..., min_length=1)


def _require_teacher_id(user: CurrentUser) -> int:
    if user.teacher_id is None and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
    if user.teacher_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="TEACHER_REQUIRED")
    return user.teacher_id


def _map_error(exc: diagnosis.DiagnosisServiceError) -> HTTPException:
    code = status.HTTP_400_BAD_REQUEST
    if exc.code in {"EXAM_NOT_FOUND", "CLASS_NOT_FOUND", "STUDENT_NOT_FOUND"}:
        code = status.HTTP_404_NOT_FOUND
    elif exc.code in {"EXAM_FORBIDDEN", "CLASS_FORBIDDEN"}:
        code = status.HTTP_403_FORBIDDEN
    detail: dict = {"code": exc.code, "message": exc.message}
    if exc.details:
        detail["details"] = exc.details
    return HTTPException(status_code=code, detail=detail)


@router.post("/run-llm/{exam_id}")
def run_llm(
    exam_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("diagnosis", "update")),
):
    _require_teacher_id(user)
    try:
        return diagnosis.run_batch_diagnosis(
            db,
            exam_id=exam_id,
            school_id=user.school_id,
            role=user.role,
        )
    except diagnosis.DiagnosisServiceError as e:
        raise _map_error(e) from e


@router.get("/barrier/{class_id}/{exam_id}")
def get_barrier(
    class_id: int,
    exam_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("diagnosis", "read")),
):
    try:
        return diagnosis.get_class_barrier_distribution(
            db,
            class_id=class_id,
            exam_id=exam_id,
            school_id=user.school_id,
            role=user.role,
            student_id=user.student_id,
        )
    except diagnosis.DiagnosisServiceError as e:
        raise _map_error(e) from e


@router.put("/override/{student_id}")
def override_barrier(
    student_id: int,
    body: OverrideBody,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_permission("diagnosis", "update")),
):
    tid = _require_teacher_id(user)
    try:
        return diagnosis.override_student_barrier(
            db,
            student_id=student_id,
            teacher_id=tid,
            barrier_type=body.barrier_type,
            reason=body.reason,
            school_id=user.school_id,
            role=user.role,
        )
    except diagnosis.DiagnosisServiceError as e:
        raise _map_error(e) from e
