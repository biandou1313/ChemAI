"""Teaching + OCR model FK create tests."""

from app.domain.identity.models import STATUS_APPROVED, Student, Teacher
from app.domain.ocr.models import GradingTask, StudentSubmission, UploadSession
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import (
    BarrierConfig,
    ExamRecord,
    KnowledgePoint,
    Question,
    QuestionSet,
    QuestionSetItem,
    ReviewTask,
    StudentAnswer,
    WarningLog,
)


def _org_tree(db):
    school = School(name="一中")
    db.add(school)
    db.flush()
    grade = Grade(school_id=school.id, name="高一")
    db.add(grade)
    db.flush()
    clazz = Class(grade_id=grade.id, name="1班")
    teacher = Teacher(school_id=school.id, name="张", status=STATUS_APPROVED)
    db.add_all([clazz, teacher])
    db.flush()
    student = Student(class_id=clazz.id, name="小明", bind_code="111111")
    db.add(student)
    db.flush()
    return school, clazz, teacher, student


def test_teaching_models_fk(db_session):
    _, clazz, teacher, student = _org_tree(db_session)
    kp = KnowledgePoint(name="氧化还原")
    db_session.add(kp)
    db_session.flush()
    exam = ExamRecord(class_id=clazz.id, title="月考1")
    db_session.add(exam)
    db_session.flush()
    q = Question(exam_id=exam.id, stem="写出方程式", knowledge_point_id=kp.id)
    db_session.add(q)
    db_session.flush()
    ans = StudentAnswer(student_id=student.id, question_id=q.id, exam_id=exam.id, is_correct=False)
    review = ReviewTask(student_id=student.id, question_id=q.id, level=1, status="pending")
    warn = WarningLog(student_id=student.id, warning_type="inactivity", level="info")
    cfg = BarrierConfig(teacher_id=teacher.id)
    qset = QuestionSet(name="真题2024")
    db_session.add_all([ans, review, warn, cfg, qset])
    db_session.flush()
    item = QuestionSetItem(question_set_id=qset.id, question_id=q.id, sort_order=1)
    db_session.add(item)
    db_session.commit()
    assert ans.question_id == q.id
    assert item.question_set_id == qset.id


def test_ocr_models_links(db_session):
    _, clazz, teacher, student = _org_tree(db_session)
    exam = ExamRecord(class_id=clazz.id, title="测验")
    db_session.add(exam)
    db_session.flush()
    session = UploadSession(teacher_id=teacher.id, exam_id=exam.id, class_id=clazz.id)
    db_session.add(session)
    db_session.flush()
    sub = StudentSubmission(exam_id=exam.id, class_id=clazz.id, student_id=student.id)
    task = GradingTask(
        upload_session_id=session.id,
        exam_id=exam.id,
        class_id=clazz.id,
        student_id=student.id,
    )
    db_session.add_all([sub, task])
    db_session.commit()
    assert task.upload_session_id == session.id
    assert sub.exam_id == exam.id
