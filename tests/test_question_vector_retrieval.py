"""Question vector retrieval — config, embed, index, two-layer search, HTTP."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from app.auth.security import create_access_token, hash_password
from app.core.config import Settings, get_settings
from app.domain.identity.models import (
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
    Student,
    Teacher,
)
from app.domain.org.models import Class, Grade, School
from app.domain.teaching.models import KnowledgePoint, Question
from app.services import question_vector_service as qvs


@pytest.fixture()
def vector_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    get_settings.cache_clear()
    qvs.reset_vector_store_singleton()
    monkeypatch.setenv("VECTOR_TEST_MODE", "true")
    monkeypatch.setenv("CHROMA_DB_PATH", str(tmp_path / "chroma"))
    monkeypatch.setenv("CHROMA_EMBED_DIM", "1024")
    s = Settings(
        vector_test_mode=True,
        chroma_db_path=str(tmp_path / "chroma"),
        chroma_embed_dim=1024,
        dashscope_api_key=None,
    )
    yield s
    qvs.reset_vector_store_singleton()
    get_settings.cache_clear()


def test_settings_chroma_defaults():
    get_settings.cache_clear()
    s = Settings()
    assert s.chroma_db_path == "data/chroma"
    assert s.chroma_collection == "exam_questions"
    assert s.chroma_embed_model == "text-embedding-v3"
    assert s.chroma_embed_dim == 1024
    assert s.vector_test_mode is False


def test_md5_embed_dimension_and_deterministic(vector_settings: Settings):
    a = qvs.md5_pseudo_vector("乙醇的溶解性", dim=vector_settings.chroma_embed_dim)
    b = qvs.md5_pseudo_vector("乙醇的溶解性", dim=vector_settings.chroma_embed_dim)
    c = qvs.md5_pseudo_vector("其他考点", dim=vector_settings.chroma_embed_dim)
    assert len(a) == 1024
    assert a == b
    assert a != c
    vecs = qvs.embed_texts(["hello"], vector_settings)
    assert len(vecs) == 1 and len(vecs[0]) == 1024


def test_chunk_ids_multi_kp(vector_settings: Settings):
    doc = qvs.QuestionIndexDoc(
        question_id=42,
        stem="关于乙醇…",
        answer="A",
        knowledge_points=["乙醇的溶解性", "次氯酸钠的氧化性"],
        difficulty="medium",
        source="manual",
        question_type="choice",
    )
    chunks = qvs.docs_to_chunks(doc)
    assert [c[0] for c in chunks] == ["42::kp-0", "42::kp-1"]
    assert "考点：乙醇的溶解性" in chunks[0][1]
    assert qvs.strip_chunk_id("42::kp-1") == "42"


def test_empty_kp_single_chunk(vector_settings: Settings):
    doc = qvs.QuestionIndexDoc(question_id=7, stem="水的化学式", knowledge_points=[])
    chunks = qvs.docs_to_chunks(doc)
    assert len(chunks) == 1
    assert chunks[0][0] == "7::kp-0"


def test_upsert_and_smart_rebuild_skip(vector_settings: Settings):
    store = qvs.QuestionVectorStore(vector_settings)
    docs = [
        qvs.QuestionIndexDoc(
            question_id=1,
            stem="题1 氧化还原",
            knowledge_points=["氧化还原反应"],
            difficulty="hard",
        ),
        qvs.QuestionIndexDoc(
            question_id=2,
            stem="题2 离子反应",
            knowledge_points=["离子反应", "电解质溶液"],
            difficulty="medium",
        ),
    ]
    r1 = qvs.build_index_from_questions(docs, store=store, settings=vector_settings, force=True)
    assert r1["rebuilt"] is True
    assert store.count() == 3  # 1 + 2 KPs

    r2 = qvs.build_index_from_questions(docs, store=store, settings=vector_settings, force=False)
    assert r2["rebuilt"] is False
    assert store.count() == 3

    # Under-count forces rebuild
    store.reset_collection()
    qvs.upsert_question_chunks(docs[0], store=store, settings=vector_settings)
    assert store.count() == 1
    r3 = qvs.build_index_from_questions(docs, store=store, settings=vector_settings, force=False)
    assert r3["rebuilt"] is True
    assert store.count() == 3


def test_incremental_upsert_fixture_appears(vector_settings: Settings):
    store = qvs.QuestionVectorStore(vector_settings)
    doc = qvs.QuestionIndexDoc(
        question_id="nat_2020_t1",
        stem="乙醇与水互溶",
        answer="互溶",
        knowledge_points=["乙醇的溶解性", "次氯酸钠的氧化性"],
    )
    ids = qvs.upsert_question_chunks(doc, store=store, settings=vector_settings)
    assert ids == ["nat_2020_t1::kp-0", "nat_2020_t1::kp-1"]
    assert store.count() == 2


def test_retrieve_two_layer_and_id_collapse(vector_settings: Settings):
    store = qvs.QuestionVectorStore(vector_settings)
    docs = [
        qvs.QuestionIndexDoc(
            question_id=10,
            stem="乙醇溶解性考查",
            knowledge_points=["乙醇的溶解性"],
            difficulty="easy",
        ),
        qvs.QuestionIndexDoc(
            question_id=11,
            stem="氧化还原电子转移",
            knowledge_points=["氧化还原反应"],
            difficulty="hard",
        ),
        qvs.QuestionIndexDoc(
            question_id=12,
            stem="乙醇与次氯酸钠",
            knowledge_points=["乙醇的溶解性", "次氯酸钠的氧化性"],
            difficulty="medium",
        ),
    ]
    qvs.build_index_from_questions(docs, store=store, settings=vector_settings, force=True)
    hits = qvs.retrieve_similar(
        knowledge_points=["乙醇的溶解性"],
        corpus=docs,
        limit=5,
        store=store,
        settings=vector_settings,
    )
    assert hits
    ids = [h.question_id for h in hits]
    assert "10" in ids or "12" in ids
    assert all("::kp-" not in h.question_id for h in hits)


def test_retrieve_chroma_failure_degrades(vector_settings: Settings, monkeypatch: pytest.MonkeyPatch):
    docs = [
        qvs.QuestionIndexDoc(question_id=1, stem="a", knowledge_points=["离子反应"]),
        qvs.QuestionIndexDoc(question_id=2, stem="b", knowledge_points=["氧化还原反应"]),
    ]

    class BoomStore(qvs.QuestionVectorStore):
        def query(self, **kwargs):  # type: ignore[no-untyped-def]
            raise RuntimeError("chroma down")

    store = BoomStore(vector_settings)
    hits = qvs.retrieve_similar(
        knowledge_points=["离子反应"],
        corpus=docs,
        limit=2,
        store=store,
        settings=vector_settings,
    )
    assert hits
    assert hits[0].question_id == "1"


def _seed_teacher(db):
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
        username="t_vec",
        password_hash=hash_password("pass1234"),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db.add(acc)
    db.commit()
    return school, clazz, teacher, acc


def test_similar_http_auth(client, db_session, monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    # Point app settings at temp chroma + test mode (shared with route singleton)
    monkeypatch.setenv("VECTOR_TEST_MODE", "true")
    monkeypatch.setenv("CHROMA_DB_PATH", str(tmp_path / "chroma_http"))
    get_settings.cache_clear()
    qvs.reset_vector_store_singleton()

    assert client.get("/api/question/similar").status_code == 401

    school, clazz, _, _ = _seed_teacher(db_session)
    student = Student(class_id=clazz.id, name="小明", bind_code="333333", status=STATUS_APPROVED)
    db_session.add(student)
    db_session.flush()
    stu_acc = Account(
        username="stu_vec",
        password_hash=hash_password("pass1234"),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db_session.add(stu_acc)
    kp = KnowledgePoint(name="氧化还原反应")
    db_session.add(kp)
    db_session.flush()
    q = Question(stem="电子转移", knowledge_point_id=kp.id, difficulty="hard", source="manual", audit_status="passed")
    db_session.add(q)
    db_session.commit()

    # Index into the same singleton the HTTP route uses
    qvs.upsert_question_chunks(qvs.question_to_index_doc(db_session, q))

    stu_token = create_access_token(user_id=stu_acc.id, role=ROLE_STUDENT)
    r_stu = client.get(
        "/api/question/similar",
        params={"kp": "氧化还原反应"},
        headers={"Authorization": f"Bearer {stu_token}"},
    )
    assert r_stu.status_code == 403

    login = client.post("/api/auth/login", json={"username": "t_vec", "password": "pass1234"})
    assert login.status_code == 200
    h = {"Authorization": f"Bearer {login.json()['access_token']}"}
    r = client.get("/api/question/similar", params={"kp": "氧化还原反应", "limit": 3}, headers=h)
    assert r.status_code == 200, r.text
    body = r.json()
    assert "items" in body


def test_upsert_search_integration(vector_settings: Settings):
    store = qvs.QuestionVectorStore(vector_settings)
    docs = [
        qvs.QuestionIndexDoc(
            question_id=100,
            stem="勒夏特列原理应用",
            knowledge_points=["勒夏特列原理", "化学平衡"],
        ),
        qvs.QuestionIndexDoc(
            question_id=101,
            stem="阿伏伽德罗常数",
            knowledge_points=["阿伏伽德罗常数"],
        ),
    ]
    qvs.build_index_from_questions(docs, store=store, settings=vector_settings, force=True)
    hits = qvs.retrieve_similar(
        knowledge_points=["化学平衡"],
        corpus=docs,
        limit=3,
        store=store,
        settings=vector_settings,
    )
    assert any(h.question_id == "100" for h in hits)

    class Boom(qvs.QuestionVectorStore):
        def query(self, **kwargs):  # type: ignore[no-untyped-def]
            raise RuntimeError("fail")

    degraded = qvs.retrieve_similar(
        knowledge_points=["化学平衡"],
        corpus=docs,
        limit=3,
        store=Boom(vector_settings),
        settings=vector_settings,
    )
    assert any(h.question_id == "100" for h in degraded)
