"""ExamRecord lifecycle: Draft ±questions → Publish Gate → frozen Published; Draft delete."""

from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.domain.identity.models import ROLE_ADMIN, Student
from app.domain.org.models import Class, Grade
from app.domain.teaching.models import ExamRecord, Question, QuestionSet, QuestionSetItem
from app.services.question_service import is_releasable


class ExamServiceError(Exception):
    def __init__(self, code: str, message: str = "", *, details: dict | None = None):
        self.code = code
        self.message = message or code
        self.details = details or {}
        super().__init__(self.message)


STATUS_DRAFT = "Draft"
STATUS_PUBLISHED = "Published"


def get_exam(db: Session, exam_id: int) -> ExamRecord:
    exam = db.get(ExamRecord, exam_id)
    if exam is None:
        raise ExamServiceError("EXAM_NOT_FOUND")
    return exam


def _get_exam(db: Session, exam_id: int) -> ExamRecord:
    return get_exam(db, exam_id)


def assert_exam_owner(exam: ExamRecord, *, teacher_id: int | None, role: str) -> None:
    if role == ROLE_ADMIN:
        return
    if exam.teacher_id != teacher_id:
        raise ExamServiceError("EXAM_FORBIDDEN")


def _assert_class_in_school(db: Session, class_id: int, school_id: int | None) -> Class:
    clazz = db.get(Class, class_id)
    if clazz is None:
        raise ExamServiceError("CLASS_NOT_FOUND")
    if school_id is not None:
        grade = db.get(Grade, clazz.grade_id)
        if grade is None or grade.school_id != school_id:
            raise ExamServiceError("CLASS_SCHOOL_MISMATCH")
    return clazz


def create_exam(
    db: Session,
    *,
    class_id: int,
    title: str,
    teacher_id: int,
    school_id: int | None,
    exam_date: date | None = None,
    exam_type: str = "practice",
) -> ExamRecord:
    _assert_class_in_school(db, class_id, school_id)
    exam = ExamRecord(
        class_id=class_id,
        teacher_id=teacher_id,
        title=title,
        exam_date=exam_date,
        exam_type=exam_type,
        status=STATUS_DRAFT,
        question_count=0,
        participant_count=0,
    )
    db.add(exam)
    db.flush()
    return exam


def list_exams_for_teacher(db: Session, *, teacher_id: int) -> list[ExamRecord]:
    return (
        db.query(ExamRecord)
        .filter(ExamRecord.teacher_id == teacher_id)
        .order_by(ExamRecord.id.desc())
        .all()
    )


def list_exam_questions(db: Session, exam_id: int) -> list[Question]:
    return db.query(Question).filter(Question.exam_id == exam_id).order_by(Question.id).all()


def attach_questions(
    db: Session,
    *,
    exam_id: int,
    teacher_id: int | None,
    role: str,
    question_ids: list[int] | None = None,
    set_id: int | None = None,
) -> list[Question]:
    exam = _get_exam(db, exam_id)
    assert_exam_owner(exam, teacher_id=teacher_id, role=role)
    if exam.status != STATUS_DRAFT:
        raise ExamServiceError("EXAM_FROZEN")

    ids: list[int] = list(question_ids or [])
    if set_id is not None:
        qs = db.get(QuestionSet, set_id)
        if qs is None:
            raise ExamServiceError("SET_NOT_FOUND")
        if role != ROLE_ADMIN and not qs.is_system_preset and qs.teacher_id != teacher_id:
            raise ExamServiceError("SET_FORBIDDEN")
        item_ids = [
            row.question_id
            for row in db.query(QuestionSetItem).filter(QuestionSetItem.question_set_id == set_id).all()
        ]
        ids.extend(item_ids)

    # unique preserve order
    seen: set[int] = set()
    ordered: list[int] = []
    for qid in ids:
        if qid not in seen:
            seen.add(qid)
            ordered.append(qid)

    conflicts: list[int] = []
    questions: list[Question] = []
    for qid in ordered:
        q = db.get(Question, qid)
        if q is None:
            raise ExamServiceError("QUESTION_NOT_FOUND", f"question_id={qid}")
        if q.exam_id is not None and q.exam_id != exam_id:
            conflicts.append(qid)
        questions.append(q)

    if conflicts:
        raise ExamServiceError(
            "QUESTION_ALREADY_ON_EXAM",
            "one or more questions already attached to another exam",
            details={"conflicting_ids": conflicts},
        )

    for q in questions:
        q.exam_id = exam_id
    db.flush()
    return questions


def remove_question(
    db: Session,
    *,
    exam_id: int,
    question_id: int,
    teacher_id: int | None,
    role: str,
) -> None:
    exam = _get_exam(db, exam_id)
    assert_exam_owner(exam, teacher_id=teacher_id, role=role)
    if exam.status != STATUS_DRAFT:
        raise ExamServiceError("EXAM_FROZEN")
    q = db.get(Question, question_id)
    if q is None or q.exam_id != exam_id:
        raise ExamServiceError("QUESTION_NOT_ON_EXAM")
    q.exam_id = None
    db.flush()


def publish_exam(
    db: Session,
    *,
    exam_id: int,
    teacher_id: int | None,
    role: str,
) -> ExamRecord:
    exam = _get_exam(db, exam_id)
    assert_exam_owner(exam, teacher_id=teacher_id, role=role)
    if exam.status != STATUS_DRAFT:
        raise ExamServiceError("EXAM_NOT_DRAFT")

    questions = list_exam_questions(db, exam_id)
    if not questions:
        raise ExamServiceError("EXAM_EMPTY")

    blocked = [q.id for q in questions if not is_releasable(q.audit_status)]
    if blocked:
        raise ExamServiceError(
            "PUBLISH_GATE_FAILED",
            "unaudited or blocked questions present",
            details={"question_ids": blocked},
        )

    roster = db.query(Student).filter(Student.class_id == exam.class_id).count()
    exam.status = STATUS_PUBLISHED
    exam.published_at = datetime.now(timezone.utc)
    exam.question_count = len(questions)
    exam.participant_count = roster
    db.flush()
    return exam


def delete_draft_exam(
    db: Session,
    *,
    exam_id: int,
    teacher_id: int | None,
    role: str,
) -> None:
    exam = _get_exam(db, exam_id)
    assert_exam_owner(exam, teacher_id=teacher_id, role=role)
    if exam.status != STATUS_DRAFT:
        raise ExamServiceError("EXAM_NOT_DRAFT")

    for q in list_exam_questions(db, exam_id):
        q.exam_id = None
    db.delete(exam)
    db.flush()


def exam_to_dict(exam: ExamRecord) -> dict:
    return {
        "id": exam.id,
        "class_id": exam.class_id,
        "teacher_id": exam.teacher_id,
        "title": exam.title,
        "exam_type": exam.exam_type,
        "exam_date": exam.exam_date.isoformat() if exam.exam_date else None,
        "status": exam.status,
        "published_at": exam.published_at.isoformat() if exam.published_at else None,
        "question_count": exam.question_count,
        "participant_count": exam.participant_count,
        "created_at": exam.created_at.isoformat() if exam.created_at else None,
    }
