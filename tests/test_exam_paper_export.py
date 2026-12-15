"""Exam Word export — service layout + authenticated download API."""

from __future__ import annotations

import io
import json

from docx import Document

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
from app.domain.teaching.models import ExamRecord, Question
from app.services.exam_export_service import (
    TEACHER_MARKER,
    export_exam_to_docx,
    question_dict_from_orm,
)


def _docx_text(buf: io.BytesIO) -> str:
    buf.seek(0)
    doc = Document(buf)
    return "\n".join(p.text for p in doc.paragraphs)


def test_export_student_omits_answers():
    questions = [
        {
            "stem": "氧化还原中电子怎样转移？",
            "type": "choice",
            "options": ["A. 得电子", "B. 失电子"],
            "answer": "A",
            "analysis": "氧化剂得电子",
        },
        {"stem": "写出水的化学式___", "type": "fill", "answer": "H2O", "analysis": "常识"},
    ]
    buf = export_exam_to_docx(questions, "月考一", school_name="一中", with_answers=False)
    text = _docx_text(buf)
    assert "月考一" in text
    assert "姓名：" in text
    assert "一、选择题" in text
    assert "二、填空题" in text
    assert "【答案】" not in text
    assert "【解析】" not in text
    assert TEACHER_MARKER not in text


def test_export_teacher_includes_answers_and_marker():
    questions = [
        {"stem": "填空", "type": "fill", "answer": "42", "analysis": "解析内容"},
    ]
    buf = export_exam_to_docx(questions, "练习", with_answers=True)
    text = _docx_text(buf)
    assert "【答案】42" in text
    assert "【解析】解析内容" in text
    assert TEACHER_MARKER in text


def test_mixed_types_section_headings():
    questions = [
        {"stem": "选择", "type": "choice", "options": ["A", "B"], "answer": "A"},
        {"stem": "填空___", "type": "fill", "answer": "x"},
        {"stem": "计算题干", "type": "calc", "answer": "1"},
    ]
    text = _docx_text(export_exam_to_docx(questions, "混合卷", with_answers=False))
    assert "一、选择题" in text
    assert "二、填空题" in text
    assert "三、计算题" in text


def _seed_two_teachers(db):
    school = School(name="一中")
    db.add(school)
    db.flush()
    grade = Grade(school_id=school.id, name="高一")
    db.add(grade)
    db.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db.add(clazz)
    db.flush()
    t1 = Teacher(school_id=school.id, name="张", status=STATUS_APPROVED)
    t2 = Teacher(school_id=school.id, name="李", status=STATUS_APPROVED)
    db.add_all([t1, t2])
    db.flush()
    a1 = Account(username="t_exp1", password_hash=hash_password("pass1234"), role=ROLE_TEACHER, teacher_id=t1.id)
    a2 = Account(username="t_exp2", password_hash=hash_password("pass1234"), role=ROLE_TEACHER, teacher_id=t2.id)
    db.add_all([a1, a2])
    db.commit()
    return school, clazz, t1, t2, a1, a2


def _login(client, username: str) -> dict:
    r = client.post("/api/auth/login", json={"username": username, "password": "pass1234"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_export_requires_auth(client):
    assert client.get("/api/question/export/1").status_code == 401


def test_export_bad_format_and_empty(client, db_session):
    school, clazz, t1, _, _, _ = _seed_two_teachers(db_session)
    exam = ExamRecord(class_id=clazz.id, teacher_id=t1.id, title="空卷", status="Draft")
    db_session.add(exam)
    db_session.commit()
    h = _login(client, "t_exp1")

    bad = client.get(f"/api/question/export/{exam.id}", params={"format": "pdf"}, headers=h)
    assert bad.status_code == 400

    empty = client.get(f"/api/question/export/{exam.id}", params={"format": "docx"}, headers=h)
    assert empty.status_code == 400
    assert empty.json()["detail"]["code"] == "EMPTY_EXAM"


def test_export_owner_and_non_owner(client, db_session):
    school, clazz, t1, t2, _, _ = _seed_two_teachers(db_session)
    exam = ExamRecord(class_id=clazz.id, teacher_id=t1.id, title="月考", status="Draft", question_count=2)
    db_session.add(exam)
    db_session.flush()
    q1 = Question(
        exam_id=exam.id,
        stem="单选题干",
        options_json=json.dumps(["A. 1", "B. 2"], ensure_ascii=False),
        answer="A",
        analysis="选A",
        difficulty="easy",
        source="manual",
        audit_status="passed",
    )
    q2 = Question(
        exam_id=exam.id,
        stem="填空___",
        answer="H2O",
        analysis="水",
        difficulty="easy",
        source="manual",
        audit_status="passed",
    )
    db_session.add_all([q1, q2])
    db_session.commit()

    # student 403
    student = Student(class_id=clazz.id, name="小明", bind_code="444444", status=STATUS_APPROVED)
    db_session.add(student)
    db_session.flush()
    stu = Account(
        username="stu_exp",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db_session.add(stu)
    db_session.commit()
    stu_h = {"Authorization": f"Bearer {create_access_token(user_id=stu.id, role=ROLE_STUDENT)}"}
    assert client.get(f"/api/question/export/{exam.id}", headers=stu_h).status_code == 403

    # non-owner 403
    h2 = _login(client, "t_exp2")
    assert client.get(f"/api/question/export/{exam.id}", headers=h2).status_code == 403

    # owner student mode
    h1 = _login(client, "t_exp1")
    r = client.get(
        f"/api/question/export/{exam.id}",
        params={"format": "docx", "with_answers": "false"},
        headers=h1,
    )
    assert r.status_code == 200, r.text
    assert "wordprocessingml" in r.headers.get("content-type", "")
    student_text = _docx_text(io.BytesIO(r.content))
    assert "一、选择题" in student_text
    assert "二、填空题" in student_text
    assert "【答案】" not in student_text

    # owner teacher mode
    r2 = client.get(
        f"/api/question/export/{exam.id}",
        params={"format": "docx", "with_answers": "true"},
        headers=h1,
    )
    assert r2.status_code == 200
    teacher_text = _docx_text(io.BytesIO(r2.content))
    assert "【答案】" in teacher_text
    assert TEACHER_MARKER in teacher_text


def test_question_dict_from_orm_infers_choice():
    q = Question(stem="x", options_json='["A","B"]', answer="A")
    d = question_dict_from_orm(q)
    assert d["type"] == "choice"
    assert d["options"] == ["A", "B"]
