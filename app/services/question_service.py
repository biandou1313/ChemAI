"""Question create + audit disposition persist."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.domain.teaching.models import Question
from app.services.equation_audit_service import audit_equation_report

RELEASABLE_AUDIT_STATUSES = frozenset({"passed"})
NON_RELEASABLE_DEFAULT = "pending"


class QuestionServiceError(Exception):
    def __init__(self, code: str, message: str = ""):
        self.code = code
        self.message = message or code
        super().__init__(self.message)


def create_question(
    db: Session,
    *,
    stem: str,
    options_json: str | None = None,
    answer: str | None = None,
    analysis: str | None = None,
    knowledge_point_id: int | None = None,
    difficulty: str = "medium",
    source: str = "manual",
) -> Question:
    q = Question(
        stem=stem,
        options_json=options_json,
        answer=answer,
        analysis=analysis,
        knowledge_point_id=knowledge_point_id,
        difficulty=difficulty,
        source=source,
        audit_status=NON_RELEASABLE_DEFAULT,
        audit_report_json=None,
        exam_id=None,
    )
    db.add(q)
    db.flush()
    return q


def apply_audit_to_question(
    db: Session,
    *,
    question_id: int,
    equation: str | None = None,
    overall_status: str | None = None,
    report: dict[str, Any] | None = None,
) -> Question:
    q = db.get(Question, question_id)
    if q is None:
        raise QuestionServiceError("QUESTION_NOT_FOUND")

    if equation:
        report = audit_equation_report(equation, question_id=str(question_id))
        overall_status = report.get("overall_status")
    elif report is not None:
        overall_status = report.get("overall_status", overall_status)
    elif overall_status is None:
        raise QuestionServiceError("AUDIT_INPUT_REQUIRED")

    if overall_status not in {"passed", "blocked"}:
        raise QuestionServiceError("INVALID_AUDIT_OVERALL")

    q.audit_status = overall_status
    if report is not None:
        q.audit_report_json = json.dumps(report, ensure_ascii=False)
    db.flush()
    return q


def is_releasable(audit_status: str | None) -> bool:
    return audit_status in RELEASABLE_AUDIT_STATUSES
