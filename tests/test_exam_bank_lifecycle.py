"""Exam-bank + exam lifecycle API integration."""

from __future__ import annotations

from app.auth.security import create_access_token, hash_password
from app.domain.identity.models import (
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
    Student,
    Teacher,
)
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import Question, QuestionSet, QuestionSetItem


def _seed(db):
    school = School(name="一中")
    db.add(school)
    db.flush()
    grade = Grade(school_id=school.id, name="高一")
    db.add(grade)
    db.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db.add(clazz)
    db.flush()
    teacher = Teacher(school_id=school.id, name="张", status=STATUS_APPROVED)
    db.add(teacher)
    db.flush()
    acc = Account(
        username="t_bank",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db.add(acc)
    db.commit()
    return school, clazz, teacher, acc


def _teacher_headers(client, username="t_bank", password="pass1234"):
    login = client.post("/api/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_exam_bank_requires_auth(client):
    assert client.get("/api/exam-bank/exam-sets").status_code == 401


def test_student_forbidden_exam_bank(client, db_session):
    school, clazz, _, _ = _seed(db_session)
    student = Student(class_id=clazz.id, name="小明", bind_code="222222", status=STATUS_APPROVED)
    db_session.add(student)
    db_session.flush()
    acc = Account(
        username="stu_bank",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db_session.add(acc)
    db_session.commit()
    token = create_access_token(user_id=acc.id, role=ROLE_STUDENT)
    r = client.post(
        "/api/exam-bank/exam-sets",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "x"},
    )
    assert r.status_code == 403


def test_question_create_defaults_pending(client, db_session):
    _seed(db_session)
    h = _teacher_headers(client)
    r = client.post("/api/question", headers=h, json={"stem": "写出水的化学式"})
    assert r.status_code == 201
    assert r.json()["audit_status"] == "pending"


def test_apply_audit_and_publish_gate(client, db_session):
    school, clazz, teacher, _ = _seed(db_session)
    db_session.add(Student(class_id=clazz.id, name="甲", bind_code="333333", status=STATUS_APPROVED))
    db_session.add(Student(class_id=clazz.id, name="乙", bind_code="444444", status=STATUS_APPROVED))
    db_session.commit()
    h = _teacher_headers(client)

    q = client.post("/api/question", headers=h, json={"stem": "2H2+O2", "answer": "2H2O"}).json()
    qid = q["id"]

    # pending cannot publish
    exam = client.post(
        "/api/exam",
        headers=h,
        json={"class_id": clazz.id, "title": "单元测"},
    ).json()
    eid = exam["id"]
    assert exam["status"] == "Draft"
    client.post(f"/api/exam/{eid}/questions", headers=h, json={"question_ids": [qid]})
    bad = client.post(f"/api/exam/{eid}/publish", headers=h)
    assert bad.status_code == 400
    assert bad.json()["detail"]["code"] == "PUBLISH_GATE_FAILED"

    # audit passed then publish
    aud = client.post(
        f"/api/question/{qid}/audit",
        headers=h,
        json={"equation": "2H2 + O2 -> 2H2O"},
    )
    assert aud.status_code == 200
    assert aud.json()["audit_status"] == "passed"

    ok = client.post(f"/api/exam/{eid}/publish", headers=h)
    assert ok.status_code == 200
    body = ok.json()
    assert body["status"] == "Published"
    assert body["question_count"] == 1
    assert body["participant_count"] == 2
    assert body["published_at"]

    # frozen
    frozen = client.post(f"/api/exam/{eid}/questions", headers=h, json={"question_ids": [qid]})
    assert frozen.status_code == 400


def test_set_import_delete_keeps_questions(client, db_session):
    _seed(db_session)
    h = _teacher_headers(client)
    qid = client.post("/api/question", headers=h, json={"stem": "题干"}).json()["id"]
    s = client.post("/api/exam-bank/exam-sets", headers=h, json={"name": "我的集"}).json()
    sid = s["id"]
    imp = client.post(
        f"/api/exam-bank/exam-sets/{sid}/import-questions",
        headers=h,
        json={"question_ids": [qid]},
    )
    assert imp.status_code == 200
    assert qid in imp.json()["imported"]

    # idempotent duplicate
    imp2 = client.post(
        f"/api/exam-bank/exam-sets/{sid}/import-questions",
        headers=h,
        json={"question_ids": [qid]},
    )
    assert imp2.json()["imported"] == []

    d = client.delete(f"/api/exam-bank/exam-sets/{sid}", headers=h)
    assert d.status_code == 204
    still = client.get(f"/api/question/{qid}", headers=h)
    assert still.status_code == 200


def test_preset_not_deletable(client, db_session):
    school, _, teacher, _ = _seed(db_session)
    preset = QuestionSet(name="系统预设", teacher_id=None, is_system_preset=True)
    db_session.add(preset)
    db_session.commit()
    h = _teacher_headers(client)
    r = client.delete(f"/api/exam-bank/exam-sets/{preset.id}", headers=h)
    assert r.status_code == 403


def test_attach_conflict_atomic(client, db_session):
    school, clazz, teacher, _ = _seed(db_session)
    h = _teacher_headers(client)
    qid = client.post("/api/question", headers=h, json={"stem": "冲突题"}).json()["id"]
    e1 = client.post("/api/exam", headers=h, json={"class_id": clazz.id, "name": "A"}).json()["id"]
    e2 = client.post("/api/exam", headers=h, json={"class_id": clazz.id, "title": "B"}).json()["id"]
    assert client.post(f"/api/exam/{e1}/questions", headers=h, json={"question_ids": [qid]}).status_code == 200
    conflict = client.post(f"/api/exam/{e2}/questions", headers=h, json={"question_ids": [qid]})
    assert conflict.status_code == 400
    assert conflict.json()["detail"]["code"] == "QUESTION_ALREADY_ON_EXAM"


def test_delete_draft_detaches(client, db_session):
    _, clazz, _, _ = _seed(db_session)
    h = _teacher_headers(client)
    qid = client.post("/api/question", headers=h, json={"stem": "可卸"}).json()["id"]
    eid = client.post("/api/exam", headers=h, json={"class_id": clazz.id, "title": "草稿"}).json()["id"]
    client.post(f"/api/exam/{eid}/questions", headers=h, json={"question_ids": [qid]})
    assert client.delete(f"/api/exam/{eid}", headers=h).status_code == 204
    q = client.get(f"/api/question/{qid}", headers=h).json()
    assert q["exam_id"] is None


def test_non_owner_cannot_publish(client, db_session):
    school, clazz, _, _ = _seed(db_session)
    h1 = _teacher_headers(client)
    qid = client.post("/api/question", headers=h1, json={"stem": "x"}).json()["id"]
    client.post(
        f"/api/question/{qid}/audit",
        headers=h1,
        json={"equation": "2H2 + O2 -> 2H2O"},
    )
    eid = client.post("/api/exam", headers=h1, json={"class_id": clazz.id, "title": "他的"}).json()["id"]
    client.post(f"/api/exam/{eid}/questions", headers=h1, json={"question_ids": [qid]})

    t2 = Teacher(school_id=school.id, name="李", status=STATUS_APPROVED)
    db_session.add(t2)
    db_session.flush()
    acc2 = Account(
        username="t_other",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=t2.id,
    )
    db_session.add(acc2)
    db_session.commit()
    h2 = _teacher_headers(client, username="t_other")
    r = client.post(f"/api/exam/{eid}/publish", headers=h2)
    assert r.status_code == 403


def test_list_set_questions(client, db_session):
    _seed(db_session)
    h = _teacher_headers(client)
    qid = client.post("/api/question", headers=h, json={"stem": "列成员"}).json()["id"]
    sid = client.post("/api/exam-bank/exam-sets", headers=h, json={"name": "集"}).json()["id"]
    client.post(
        f"/api/exam-bank/exam-sets/{sid}/import-questions",
        headers=h,
        json={"question_ids": [qid]},
    )
    r = client.get(f"/api/exam-bank/exam-sets/{sid}/questions", headers=h)
    assert r.status_code == 200
    ids = [x["id"] for x in r.json()["items"]]
    assert qid in ids


def test_e2e_set_to_exam_publish(client, db_session):
    _, clazz, _, _ = _seed(db_session)
    h = _teacher_headers(client)
    qid = client.post("/api/question", headers=h, json={"stem": "闭环"}).json()["id"]
    client.post(
        f"/api/question/{qid}/audit",
        headers=h,
        json={"equation": "2H2 + O2 -> 2H2O"},
    )
    sid = client.post("/api/exam-bank/exam-sets", headers=h, json={"name": "集"}).json()["id"]
    client.post(
        f"/api/exam-bank/exam-sets/{sid}/import-questions",
        headers=h,
        json={"question_ids": [qid]},
    )
    eid = client.post("/api/exam", headers=h, json={"class_id": clazz.id, "title": "卷"}).json()["id"]
    att = client.post(f"/api/exam/{eid}/questions", headers=h, json={"set_id": sid})
    assert att.status_code == 200
    assert qid in att.json()["attached"]
    pub = client.post(f"/api/exam/{eid}/publish", headers=h)
    assert pub.status_code == 200
    assert pub.json()["status"] == "Published"
