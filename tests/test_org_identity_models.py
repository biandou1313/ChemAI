"""Org hierarchy + identity 1:1 links."""

from app.auth.security import hash_password
from app.domain.identity.models import (
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
    Parent,
    Student,
    StudentParentBinding,
    Teacher,
)
from app.domain.org.models import Class, Grade, School, TeacherClassSubject


def test_school_grade_class_hierarchy(db_session):
    school = School(name="一中")
    db_session.add(school)
    db_session.flush()
    grade = Grade(school_id=school.id, name="高一")
    db_session.add(grade)
    db_session.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db_session.add(clazz)
    db_session.commit()

    assert clazz.grade.school_id == school.id
    assert grade.school.name == "一中"


def test_account_teacher_one_to_one(db_session):
    school = School(name="一中")
    db_session.add(school)
    db_session.flush()
    teacher = Teacher(school_id=school.id, name="张老师", status=STATUS_APPROVED)
    db_session.add(teacher)
    db_session.flush()
    account = Account(
        username="t1",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db_session.add(account)
    db_session.commit()
    db_session.refresh(account)
    assert account.teacher.id == teacher.id
    assert teacher.account.id == account.id


def test_account_student_parent_links(db_session):
    school = School(name="一中")
    db_session.add(school)
    db_session.flush()
    grade = Grade(school_id=school.id, name="高一")
    db_session.add(grade)
    db_session.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    db_session.add(clazz)
    db_session.flush()
    student = Student(class_id=clazz.id, name="小明", bind_code="123456")
    parent = Parent(name="家长")
    db_session.add_all([student, parent])
    db_session.flush()
    sa = Account(
        username="s1",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    pa = Account(
        username="p1",
        password_hash=hash_password("pass1234"),
        role=ROLE_PARENT,
        parent_id=parent.id,
    )
    db_session.add_all([sa, pa])
    binding = StudentParentBinding(student_id=student.id, parent_id=parent.id)
    db_session.add(binding)
    db_session.commit()
    assert sa.student.name == "小明"
    assert pa.parent.name == "家长"
    assert binding.is_active is True


def test_teacher_class_subject(db_session):
    school = School(name="一中")
    db_session.add(school)
    db_session.flush()
    teacher = Teacher(school_id=school.id, name="李老师", status=STATUS_APPROVED)
    grade = Grade(school_id=school.id, name="高二")
    db_session.add_all([teacher, grade])
    db_session.flush()
    clazz = Class(grade_id=grade.id, name="2班")
    db_session.add(clazz)
    db_session.flush()
    link = TeacherClassSubject(teacher_id=teacher.id, class_id=clazz.id, is_head_teacher=True)
    db_session.add(link)
    db_session.commit()
    assert link.teacher.name == "李老师"
    assert link.class_.name == "2班"
