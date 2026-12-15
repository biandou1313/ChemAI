"""QuestionSet CRUD, membership, delete (keep Question rows)."""

from __future__ import annotations

import logging

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.domain.identity.models import ROLE_ADMIN
from app.domain.teaching.models import Question, QuestionSet, QuestionSetItem

logger = logging.getLogger(__name__)


class ExamBankError(Exception):
    def __init__(self, code: str, message: str = ""):
        self.code = code
        self.message = message or code
        super().__init__(self.message)


def create_set(
    db: Session,
    *,
    teacher_id: int,
    name: str,
    region: str | None = None,
    year: int | None = None,
    description: str | None = None,
    source_note: str | None = None,
) -> QuestionSet:
    s = QuestionSet(
        teacher_id=teacher_id,
        name=name,
        region=region,
        year=year,
        description=description,
        source_note=source_note,
        is_system_preset=False,
    )
    db.add(s)
    db.flush()
    return s


def list_sets_for_teacher(db: Session, *, teacher_id: int) -> list[QuestionSet]:
    return (
        db.query(QuestionSet)
        .filter(
            or_(
                QuestionSet.teacher_id == teacher_id,
                QuestionSet.is_system_preset.is_(True),
            )
        )
        .order_by(QuestionSet.id.desc())
        .all()
    )


def get_set(db: Session, set_id: int) -> QuestionSet:
    s = db.get(QuestionSet, set_id)
    if s is None:
        raise ExamBankError("SET_NOT_FOUND")
    return s


def assert_can_mutate_set(
    qs: QuestionSet,
    *,
    teacher_id: int | None,
    role: str,
) -> None:
    if role == ROLE_ADMIN:
        return
    if qs.is_system_preset:
        raise ExamBankError("PRESET_READONLY")
    if qs.teacher_id != teacher_id:
        raise ExamBankError("SET_FORBIDDEN")


def delete_set(
    db: Session,
    *,
    set_id: int,
    teacher_id: int | None,
    role: str,
) -> None:
    qs = get_set(db, set_id)
    if qs.is_system_preset:
        raise ExamBankError("PRESET_NOT_DELETABLE")
    if role != ROLE_ADMIN and qs.teacher_id != teacher_id:
        raise ExamBankError("SET_FORBIDDEN")

    db.query(QuestionSetItem).filter(QuestionSetItem.question_set_id == set_id).delete()
    db.delete(qs)
    db.flush()


def import_questions(
    db: Session,
    *,
    set_id: int,
    question_ids: list[int],
    teacher_id: int | None,
    role: str,
) -> list[QuestionSetItem]:
    qs = get_set(db, set_id)
    assert_can_mutate_set(qs, teacher_id=teacher_id, role=role)

    existing = {
        row.question_id
        for row in db.query(QuestionSetItem).filter(QuestionSetItem.question_set_id == set_id).all()
    }
    created: list[QuestionSetItem] = []
    sort_base = len(existing)
    for i, qid in enumerate(question_ids):
        if db.get(Question, qid) is None:
            raise ExamBankError("QUESTION_NOT_FOUND", f"question_id={qid}")
        if qid in existing:
            continue
        item = QuestionSetItem(question_set_id=set_id, question_id=qid, sort_order=sort_base + i)
        db.add(item)
        created.append(item)
        existing.add(qid)
        # Incremental vector upsert (Doc 24 §8.4); never fail bank import on Chroma errors
        try:
            from app.services import question_vector_service as qvs

            q = db.get(Question, qid)
            if q is not None:
                qvs.upsert_question_chunks(q, db=db)
        except Exception as exc:  # noqa: BLE001
            logger.warning("vector upsert after bank import failed qid=%s: %s", qid, exc)
    db.flush()
    return created


def list_set_questions(
    db: Session,
    *,
    set_id: int,
    teacher_id: int | None,
    role: str,
) -> list[Question]:
    qs = get_set(db, set_id)
    if role != ROLE_ADMIN and not qs.is_system_preset and qs.teacher_id != teacher_id:
        raise ExamBankError("SET_FORBIDDEN")
    items = (
        db.query(QuestionSetItem)
        .filter(QuestionSetItem.question_set_id == set_id)
        .order_by(QuestionSetItem.sort_order, QuestionSetItem.id)
        .all()
    )
    out: list[Question] = []
    for item in items:
        q = db.get(Question, item.question_id)
        if q is not None:
            out.append(q)
    return out


def unlink_question(
    db: Session,
    *,
    set_id: int,
    question_id: int,
    teacher_id: int | None,
    role: str,
) -> None:
    qs = get_set(db, set_id)
    assert_can_mutate_set(qs, teacher_id=teacher_id, role=role)
    item = (
        db.query(QuestionSetItem)
        .filter(
            QuestionSetItem.question_set_id == set_id,
            QuestionSetItem.question_id == question_id,
        )
        .one_or_none()
    )
    if item is None:
        raise ExamBankError("ITEM_NOT_FOUND")
    db.delete(item)
    db.flush()


def set_to_dict(qs: QuestionSet) -> dict:
    return {
        "id": qs.id,
        "name": qs.name,
        "teacher_id": qs.teacher_id,
        "region": qs.region,
        "year": qs.year,
        "description": qs.description,
        "source_note": qs.source_note,
        "is_system_preset": qs.is_system_preset,
        "created_at": qs.created_at.isoformat() if qs.created_at else None,
    }
