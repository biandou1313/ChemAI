"""POST /api/question/audit auth + smoke."""

from app.auth.security import create_access_token, hash_password
from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
    Student,
    Teacher,
)
from app.domain.org.models import Class, Grade, School


def _seed_school(db):
    school = School(name="一中")
    db.add(school)
    db.flush()
    grade = Grade(school_id=school.id, name="高一")
    db.add(grade)
    db.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db.add(clazz)
    db.flush()
    return school, clazz


def test_audit_requires_auth(client):
    r = client.post("/api/question/audit", json={"equation": "2H2 + O2 -> 2H2O"})
    assert r.status_code == 401


def test_student_forbidden(client, db_session):
    school, clazz = _seed_school(db_session)
    student = Student(class_id=clazz.id, name="小明", bind_code="111111")
    db_session.add(student)
    db_session.flush()
    acc = Account(
        username="stu_audit",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db_session.add(acc)
    db_session.commit()
    token = create_access_token(user_id=acc.id, role=ROLE_STUDENT)
    r = client.post(
        "/api/question/audit",
        headers={"Authorization": f"Bearer {token}"},
        json={"equation": "2H2 + O2 -> 2H2O"},
    )
    assert r.status_code == 403


def test_teacher_audit_passed_and_blocked(client, db_session):
    school, _ = _seed_school(db_session)
    teacher = Teacher(school_id=school.id, name="张", status=STATUS_APPROVED)
    db_session.add(teacher)
    db_session.flush()
    acc = Account(
        username="t_audit",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db_session.add(acc)
    db_session.commit()

    login = client.post("/api/auth/login", json={"username": "t_audit", "password": "pass1234"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    ok = client.post("/api/question/audit", headers=headers, json={"equation": "2H2 + O2 -> 2H2O"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["overall_status"] == "passed"
    assert set(body["audits"]) == {"balance", "condition", "product", "structure"}

    bad = client.post("/api/question/audit", headers=headers, json={"equation": "H2 + O2 -> H2O"})
    assert bad.status_code == 200
    assert bad.json()["overall_status"] == "blocked"
    assert bad.json()["audits"]["balance"]["status"] == "blocked"
