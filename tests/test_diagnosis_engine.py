"""Barrier diagnosis: rules, fusion, LLM stub, batch API, override."""

from __future__ import annotations

import json
import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.auth.security import create_access_token, hash_password
from app.domain.identity.models import (
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
    Parent,
    Student,
    Teacher,
)
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import DiagnosisOverrideLog, ExamRecord, Question, StudentAnswer
from app.services import diagnosis_service as dx
from app.services.diagnosis_service import (
    StubLlmClassifier,
    extract_json_object,
    fuse_confidence,
    parse_llm_payload,
    preclassify_text,
    set_llm_classifier_override,
)


@pytest.fixture(autouse=True)
def _reset_llm_override():
    set_llm_classifier_override(None)
    yield
    set_llm_classifier_override(None)


def _seed_org(db):
    school = School(name="诊断中学")
    db.add(school)
    db.flush()
    grade = Grade(school_id=school.id, name="高一")
    db.add(grade)
    db.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db.add(clazz)
    db.flush()
    teacher = Teacher(school_id=school.id, name="王老师", status=STATUS_APPROVED)
    db.add(teacher)
    db.flush()
    t_acc = Account(
        username="t_diag",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db.add(t_acc)
    student = Student(class_id=clazz.id, name="小红", bind_code="111111", status=STATUS_APPROVED)
    db.add(student)
    db.flush()
    s_acc = Account(
        username="s_diag",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db.add(s_acc)
    parent = Parent(name="家长", phone="13800001111")
    db.add(parent)
    db.flush()
    p_acc = Account(
        username="p_diag",
        password_hash=hash_password("pass1234"),
        role=ROLE_PARENT,
        parent_id=parent.id,
    )
    db.add(p_acc)
    db.commit()
    return school, clazz, teacher, student, t_acc, s_acc, p_acc


def _teacher_headers(client, username="t_diag", password="pass1234"):
    login = client.post("/api/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


# --- 2.1 Rule Preclassify ---


def test_preclassify_concept_reading_expression_and_uncertain():
    assert preclassify_text("我对这个概念不理解").barrier_type == "concept"
    assert preclassify_text("审题时看错了陷阱").barrier_type == "reading"
    assert preclassify_text("方程式写错了忘写单位").barrier_type == "expression"
    u = preclassify_text("随便写点无关内容 xyz")
    assert u.uncertain is True
    assert u.barrier_type is None


# --- 2.2 LLM parse ---


def test_parse_llm_json_and_reject_illegal():
    raw = '前言 {"barrier_type":"reading","confidence":0.9,"reasoning":"x","suggestion":"y"} 后缀'
    data = extract_json_object(raw)
    result = parse_llm_payload(data)
    assert result.barrier_type == "reading"
    assert result.confidence == 0.9
    with pytest.raises(dx.DiagnosisServiceError) as ei:
        parse_llm_payload({"barrier_type": "unknown", "confidence": 0.5})
    assert ei.value.code == "LLM_BARRIER_ILLEGAL"


# --- 2.3 Fusion ---


def test_fusion_agree_raises_and_conflict_needs_review():
    rule = dx.RuleHint(barrier_type="concept", confidence=0.6, uncertain=False)
    llm = dx.LlmResult(barrier_type="concept", confidence=0.75)
    fused = fuse_confidence(rule, llm)
    assert fused.barrier_type == "concept"
    assert fused.confidence >= 0.85
    assert fused.conflict is False

    conflict_llm = dx.LlmResult(barrier_type="reading", confidence=0.9)
    fused2 = fuse_confidence(rule, conflict_llm)
    assert fused2.barrier_type == "reading"
    assert fused2.needs_review is True
    assert fused2.conflict is True
    assert fused2.confidence < 0.7


# --- 3.1 Aggregate ---


def test_aggregate_profile_sums_to_one(db_session):
    _, clazz, _, student, *_ = _seed_org(db_session)
    exam = ExamRecord(class_id=clazz.id, title="测", status="Published")
    db_session.add(exam)
    db_session.flush()
    q = Question(exam_id=exam.id, stem="题", answer="A")
    db_session.add(q)
    db_session.flush()
    db_session.add_all(
        [
            StudentAnswer(
                student_id=student.id,
                question_id=q.id,
                exam_id=exam.id,
                content="错",
                is_correct=False,
                barrier_type="concept",
            ),
            StudentAnswer(
                student_id=student.id,
                question_id=q.id,
                exam_id=exam.id,
                content="错2",
                is_correct=False,
                barrier_type="reading",
            ),
        ]
    )
    db_session.commit()
    profile = dx.aggregate_student_profile(db_session, student.id)
    db_session.commit()
    assert set(profile) == {"concept", "reading", "expression"}
    assert abs(sum(profile.values()) - 1.0) < 0.02
    db_session.refresh(student)
    assert student.barrier_last_updated is not None
    stored = json.loads(student.barrier_profile_json)
    assert abs(sum(stored.values()) - 1.0) < 0.02


# --- 3.2 Override ---


def test_override_authoritative(db_session):
    _, clazz, teacher, student, *_ = _seed_org(db_session)
    student.barrier_profile_json = json.dumps({"concept": 0.5, "reading": 0.5, "expression": 0.0})
    db_session.commit()
    out = dx.override_student_barrier(
        db_session,
        student_id=student.id,
        teacher_id=teacher.id,
        barrier_type="expression",
        reason="当天生病",
        school_id=teacher.school_id,
        role=ROLE_TEACHER,
    )
    assert out["new_barrier"]["expression"] == 1.0
    assert out["new_barrier"]["concept"] == 0.0
    logs = db_session.query(DiagnosisOverrideLog).filter_by(student_id=student.id).all()
    assert len(logs) == 1
    assert logs[0].reason == "当天生病"


# --- HTTP + batch ---


def test_diagnosis_requires_auth(client):
    assert client.post("/api/diagnosis/run-llm/1").status_code == 401
    assert client.get("/api/diagnosis/barrier/1/1").status_code == 401


def test_student_forbidden_run_and_parent_forbidden_override(client, db_session):
    _, clazz, _, student, _, s_acc, p_acc = _seed_org(db_session)
    exam = ExamRecord(class_id=clazz.id, title="测", status="Published")
    db_session.add(exam)
    db_session.commit()

    s_token = create_access_token(user_id=s_acc.id, role=ROLE_STUDENT)
    r = client.post(
        f"/api/diagnosis/run-llm/{exam.id}",
        headers={"Authorization": f"Bearer {s_token}"},
    )
    assert r.status_code == 403

    p_token = create_access_token(user_id=p_acc.id, role=ROLE_PARENT)
    r2 = client.put(
        f"/api/diagnosis/override/{student.id}",
        headers={"Authorization": f"Bearer {p_token}"},
        json={"barrier_type": "concept", "reason": "x"},
    )
    assert r2.status_code == 403


def test_student_cannot_read_other_class_barrier(client, db_session):
    from app.domain.org.models import Class, Grade

    _, clazz, teacher, _, _, s_acc, _ = _seed_org(db_session)
    grade = db_session.get(Grade, clazz.grade_id)
    other = Class(grade_id=grade.id, name="2班")
    db_session.add(other)
    db_session.flush()
    exam = ExamRecord(class_id=other.id, teacher_id=teacher.id, title="外班", status="Published")
    db_session.add(exam)
    db_session.commit()

    s_token = create_access_token(user_id=s_acc.id, role=ROLE_STUDENT)
    r = client.get(
        f"/api/diagnosis/barrier/{other.id}/{exam.id}",
        headers={"Authorization": f"Bearer {s_token}"},
    )
    assert r.status_code == 403


def test_http_llm_requires_key_outside_test_mode():
    from app.core.config import Settings

    clf = dx.HttpLlmClassifier(Settings(diagnosis_test_mode=False, diagnosis_llm_api_key=None))
    with pytest.raises(dx.DiagnosisServiceError) as ei:
        clf.classify(stem="t", student_answer="a", correct_answer="b", history=[])
    assert ei.value.code == "LLM_UNAVAILABLE"


def test_run_llm_fusion_get_override_flow(client, db_session):
    os.environ["DIAGNOSIS_TEST_MODE"] = "1"
    from app.core.config import get_settings

    get_settings.cache_clear()

    school, clazz, teacher, student, *_ = _seed_org(db_session)
    exam = ExamRecord(class_id=clazz.id, teacher_id=teacher.id, title="单元测", status="Published")
    db_session.add(exam)
    db_session.flush()
    q1 = Question(exam_id=exam.id, stem="关于概念原理", answer="D")
    q2 = Question(exam_id=exam.id, stem="计算题", answer="2")
    db_session.add_all([q1, q2])
    db_session.flush()
    # rule hint concept; stub LLM forced to reading → conflict + needs_review
    a1 = StudentAnswer(
        student_id=student.id,
        question_id=q1.id,
        exam_id=exam.id,
        content="不理解概念",
        is_correct=False,
        barrier_type=None,
    )
    a2 = StudentAnswer(
        student_id=student.id,
        question_id=q2.id,
        exam_id=exam.id,
        content="方程式写错了",
        is_correct=False,
        barrier_type=None,
    )
    db_session.add_all([a1, a2])
    db_session.commit()

    set_llm_classifier_override(StubLlmClassifier(force_type="reading", force_confidence=0.9))
    h = _teacher_headers(client)

    run = client.post(f"/api/diagnosis/run-llm/{exam.id}", headers=h)
    assert run.status_code == 200, run.text
    body = run.json()
    assert body["analyzed_count"] == 2
    assert body["failed_count"] == 0
    assert any(i.get("needs_review") for i in body["items"])
    assert all(i["barrier_type"] == "reading" for i in body["items"])

    get_r = client.get(f"/api/diagnosis/barrier/{clazz.id}/{exam.id}", headers=h)
    assert get_r.status_code == 200, get_r.text
    dist = get_r.json()
    assert dist["class_id"] == str(clazz.id)
    assert "class_barrier_distribution" in dist
    stu_row = dist["students"][0]
    assert set(stu_row["barrier_type"]) == {"concept", "reading", "expression"}
    assert abs(sum(stu_row["barrier_type"].values()) - 1.0) < 0.02

    ov = client.put(
        f"/api/diagnosis/override/{student.id}",
        headers=h,
        json={"barrier_type": "expression", "reason": "复核后改表述障碍"},
    )
    assert ov.status_code == 200, ov.text
    assert ov.json()["new_barrier"]["expression"] == 1.0

    db_session.expire_all()
    student2 = db_session.get(Student, student.id)
    assert json.loads(student2.barrier_profile_json)["expression"] == 1.0

    get_after = client.get(f"/api/diagnosis/barrier/{clazz.id}/{exam.id}", headers=h)
    assert get_after.status_code == 200, get_after.text
    after_row = get_after.json()["students"][0]
    assert after_row["barrier_type"]["expression"] == 1.0
    assert after_row["dominant_barrier"] == "expression"
    assert after_row["needs_review"] is False

    get_settings.cache_clear()
    os.environ.pop("DIAGNOSIS_TEST_MODE", None)


def test_alembic_upgrade_downgrade_sqlite(tmp_path, monkeypatch):
    """Verify 0004 migrates on empty SQLite (upgrade then downgrade)."""
    from alembic import command
    from alembic.config import Config

    from app.core.config import get_settings

    db_path = tmp_path / "mig.db"
    url = f"sqlite:///{db_path.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()
    cfg = Config("alembic.ini")
    try:
        command.upgrade(cfg, "head")
        engine = create_engine(url)
        with engine.connect() as conn:
            cols = {r[1] for r in conn.execute(text("PRAGMA table_info(students)")).fetchall()}
            assert "barrier_last_updated" in cols
            tables = {
                r[0] for r in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()
            }
            assert "diagnosis_override_logs" in tables
        command.downgrade(cfg, "0003_exam_bank_lifecycle")
        with engine.connect() as conn:
            cols = {r[1] for r in conn.execute(text("PRAGMA table_info(students)")).fetchall()}
            assert "barrier_last_updated" not in cols
            tables = {
                r[0] for r in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()
            }
            assert "diagnosis_override_logs" not in tables
    finally:
        get_settings.cache_clear()
