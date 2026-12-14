"""Auth API integration + parent bind + OCR 401."""

from app.auth.security import create_access_token, hash_password, parse_access_token
from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_PARENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    STATUS_PENDING,
    Account,
    Parent,
    Student,
    Teacher,
    TeacherApplication,
)
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import ExamRecord


def _seed_school(db_session):
    school = School(name="一中")
    db_session.add(school)
    db_session.flush()
    grade = Grade(school_id=school.id, name="高一")
    db_session.add(grade)
    db_session.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db_session.add(clazz)
    db_session.flush()
    return school, clazz


def test_login_refresh_register(client, db_session):
    school, _ = _seed_school(db_session)
    teacher = Teacher(school_id=school.id, name="张", status=STATUS_APPROVED)
    db_session.add(teacher)
    db_session.flush()
    db_session.add(
        Account(
            username="teacher1",
            password_hash=hash_password("pass1234"),
            role=ROLE_TEACHER,
            teacher_id=teacher.id,
        )
    )
    db_session.commit()

    r = client.post("/api/auth/login", json={"username": "teacher1", "password": "pass1234"})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body and "refresh_token" in body
    claims = parse_access_token(body["access_token"])
    assert claims["role"] == ROLE_TEACHER
    assert claims["school_id"] == school.id

    r2 = client.post("/api/auth/refresh", json={"refresh_token": body["refresh_token"]})
    assert r2.status_code == 200
    assert "access_token" in r2.json()


def test_parent_login_no_school_id(client, db_session):
    parent = Parent(name="家长甲")
    db_session.add(parent)
    db_session.flush()
    db_session.add(
        Account(
            username="parent1",
            password_hash=hash_password("pass1234"),
            role=ROLE_PARENT,
            parent_id=parent.id,
        )
    )
    db_session.commit()
    r = client.post("/api/parent/login", json={"username": "parent1", "password": "pass1234"})
    assert r.status_code == 200
    claims = parse_access_token(r.json()["access_token"])
    assert claims["role"] == ROLE_PARENT
    assert "school_id" not in claims


def test_parent_bind_and_child_scope(client, db_session):
    school, clazz = _seed_school(db_session)
    student = Student(class_id=clazz.id, name="小明", bind_code="654321")
    parent = Parent(name="家长乙")
    db_session.add_all([student, parent])
    db_session.flush()
    db_session.add(
        Account(
            username="parent2",
            password_hash=hash_password("pass1234"),
            role=ROLE_PARENT,
            parent_id=parent.id,
        )
    )
    db_session.commit()

    login = client.post("/api/parent/login", json={"username": "parent2", "password": "pass1234"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    denied = client.get(f"/api/parent/child/{student.id}", headers=headers)
    assert denied.status_code == 403

    bound = client.post(
        "/api/parent/bind",
        headers=headers,
        json={"student_id": student.id, "bind_code": "654321"},
    )
    assert bound.status_code == 200

    ok = client.get(f"/api/parent/child/{student.id}", headers=headers)
    assert ok.status_code == 200
    assert ok.json()["data"]["name"] == "小明"


def test_approve_teacher_application(client, db_session):
    school, _ = _seed_school(db_session)
    admin_teacher = Teacher(school_id=school.id, name="校长", status=STATUS_APPROVED, role="admin")
    db_session.add(admin_teacher)
    db_session.flush()
    admin = Account(
        username="admin1",
        password_hash=hash_password("pass1234"),
        role=ROLE_ADMIN,
        teacher_id=admin_teacher.id,
    )
    app = TeacherApplication(
        name="新老师",
        phone="13800138000",
        school_name="一中",
        status=STATUS_PENDING,
    )
    db_session.add_all([admin, app])
    db_session.commit()

    login = client.post("/api/auth/login", json={"username": "admin1", "password": "pass1234"})
    token = login.json()["access_token"]
    r = client.post(
        f"/api/teacher-applications/{app.id}/approve",
        headers={"Authorization": f"Bearer {token}"},
        json={"school_id": school.id},
    )
    assert r.status_code == 200
    assert r.json()["data"]["username"] == "t_13800138000"


def test_ocr_requires_auth(client):
    r = client.get("/api/ocr/ping")
    assert r.status_code == 401


def test_ocr_forbidden_for_student_token(client, db_session):
    school, clazz = _seed_school(db_session)
    student = Student(class_id=clazz.id, name="小红", bind_code="000001")
    db_session.add(student)
    db_session.flush()
    account = Account(
        username="stu1",
        password_hash=hash_password("pass1234"),
        role="student",
        student_id=student.id,
    )
    db_session.add(account)
    db_session.commit()
    token = create_access_token(user_id=account.id, role="student")
    r = client.get("/api/ocr/ping", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_openapi_lists_auth(client):
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]
    assert "/api/auth/login" in paths
    assert "/api/auth/refresh" in paths
    assert "/api/parent/login" in paths


def test_smoke_teaching_row(client, db_session):
    school, clazz = _seed_school(db_session)
    exam = ExamRecord(class_id=clazz.id, title="smoke")
    db_session.add(exam)
    db_session.commit()
    assert exam.id is not None
