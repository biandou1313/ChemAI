"""Question vector indexing + two-layer similar-question retrieval (Doc 24 §8)."""

from __future__ import annotations

import hashlib
import logging
import math
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

import httpx
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.domain.teaching.models import KnowledgePoint, Question

logger = logging.getLogger(__name__)

COLLECTION_NAME = "exam_questions"
DEFAULT_EMBED_DIM = 1024


@dataclass
class QuestionIndexDoc:
    """Minimal question payload for indexing / keyword ranking."""

    question_id: int | str
    stem: str
    answer: str | None = None
    knowledge_points: list[str] = field(default_factory=list)
    difficulty: str = "medium"
    source: str = "manual"
    question_type: str = "unknown"
    region: str | None = None
    year: int | None = None
    number: str | None = None


@dataclass
class SimilarHit:
    question_id: str
    score: float
    stem: str | None = None
    knowledge_points: list[str] = field(default_factory=list)
    difficulty: str | None = None
    source: str | None = None


# ---------------------------------------------------------------------------
# Embedders
# ---------------------------------------------------------------------------


def md5_pseudo_vector(text: str, dim: int = DEFAULT_EMBED_DIM) -> list[float]:
    """Deterministic offline embedding for tests (Doc 24 MD5 fallback)."""
    seed = hashlib.md5(text.encode("utf-8")).digest()
    values: list[float] = []
    while len(values) < dim:
        seed = hashlib.md5(seed).digest()
        for b in seed:
            values.append((b / 127.5) - 1.0)
            if len(values) >= dim:
                break
    return _l2_normalize(values[:dim])


def _l2_normalize(values: Sequence[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / norm for v in values]


def embed_texts(texts: Sequence[str], settings: Settings | None = None) -> list[list[float]]:
    """Embed texts via DashScope, or MD5 when test mode / key missing / API fails."""
    s = settings or get_settings()
    dim = s.chroma_embed_dim or DEFAULT_EMBED_DIM
    if s.vector_test_mode or not s.dashscope_api_key:
        return [md5_pseudo_vector(t, dim) for t in texts]
    try:
        return _dashscope_embed(list(texts), api_key=s.dashscope_api_key, model=s.chroma_embed_model, dim=dim)
    except Exception as exc:  # noqa: BLE001 — degrade to MD5
        logger.warning("DashScope embed failed; using MD5 fallback: %s", exc)
        return [md5_pseudo_vector(t, dim) for t in texts]


def _dashscope_embed(texts: list[str], *, api_key: str, model: str, dim: int) -> list[list[float]]:
    url = "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {
        "model": model,
        "input": {"texts": texts},
        "parameters": {"dimension": dim, "text_type": "document"},
    }
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(url, headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()
    embeddings = data.get("output", {}).get("embeddings") or []
    # DashScope returns [{"text_index": i, "embedding": [...]}, ...]
    by_index = {item["text_index"]: item["embedding"] for item in embeddings}
    out: list[list[float]] = []
    for i in range(len(texts)):
        vec = by_index.get(i)
        if vec is None or len(vec) != dim:
            raise RuntimeError(f"missing/invalid embedding at index {i}")
        out.append(list(vec))
    return out


# ---------------------------------------------------------------------------
# Chunk id + embed text
# ---------------------------------------------------------------------------


def chunk_id(question_id: int | str, kp_index: int) -> str:
    return f"{question_id}::kp-{kp_index}"


def strip_chunk_id(raw_id: str) -> str:
    """Collapse `{qid}::kp-n` → question id string."""
    if "::kp-" in raw_id:
        return raw_id.rsplit("::kp-", 1)[0]
    return raw_id


def build_embed_text(
    *,
    knowledge_point: str,
    question_type: str,
    difficulty: str,
    source_label: str,
    stem: str,
    answer: str | None,
) -> str:
    stem_excerpt = (stem or "")[:500]
    answer_part = answer or ""
    return (
        f"考点：{knowledge_point}。题型：{question_type}。难度：{difficulty}。"
        f"来源：{source_label}。题目：{stem_excerpt}。答案：{answer_part}"
    )


def source_label_for(doc: QuestionIndexDoc) -> str:
    parts = [p for p in [doc.region, str(doc.year) if doc.year else None, doc.number] if p]
    if parts:
        return "".join(parts) if doc.region and doc.year else "+".join(parts)
    return doc.source or "manual"


def resolve_kps(doc: QuestionIndexDoc) -> list[str]:
    kps = [k for k in (doc.knowledge_points or []) if k]
    return kps if kps else [""]  # empty KP → single stem-only chunk ::kp-0


def docs_to_chunks(doc: QuestionIndexDoc) -> list[tuple[str, str, dict[str, Any]]]:
    """Return (id, embed_text, metadata) per KP."""
    kps = resolve_kps(doc)
    src = source_label_for(doc)
    chunks: list[tuple[str, str, dict[str, Any]]] = []
    for i, kp in enumerate(kps):
        text = build_embed_text(
            knowledge_point=kp or "(无)",
            question_type=doc.question_type or "unknown",
            difficulty=doc.difficulty or "medium",
            source_label=src,
            stem=doc.stem,
            answer=doc.answer,
        )
        meta = {
            "question_id": str(doc.question_id),
            "kp_index": i,
            "knowledge_point": kp,
            "difficulty": doc.difficulty or "medium",
            "source": doc.source or "manual",
            "stem": (doc.stem or "")[:200],
        }
        chunks.append((chunk_id(doc.question_id, i), text, meta))
    return chunks


def question_to_index_doc(db: Session, question: Question, kps: list[str] | None = None) -> QuestionIndexDoc:
    kp_names = list(kps) if kps is not None else []
    if not kp_names and question.knowledge_point_id is not None:
        kp = db.get(KnowledgePoint, question.knowledge_point_id)
        if kp is not None:
            kp_names = [kp.name]
    qtype = "choice" if question.options_json else "unknown"
    return QuestionIndexDoc(
        question_id=question.id,
        stem=question.stem,
        answer=question.answer,
        knowledge_points=kp_names,
        difficulty=question.difficulty or "medium",
        source=question.source or "manual",
        question_type=qtype,
    )


# ---------------------------------------------------------------------------
# Chroma client
# ---------------------------------------------------------------------------


class QuestionVectorStore:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self._client = None
        self._collection = None

    @property
    def collection_name(self) -> str:
        return self.settings.chroma_collection or COLLECTION_NAME

    def _ensure(self):
        if self._collection is not None:
            return
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        path = self.settings.chroma_db_path
        self._client = chromadb.PersistentClient(
            path=path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def reset_collection(self) -> None:
        self._ensure()
        assert self._client is not None
        try:
            self._client.delete_collection(self.collection_name)
        except Exception:  # noqa: BLE001
            pass
        self._collection = None
        self._ensure()

    def count(self) -> int:
        self._ensure()
        assert self._collection is not None
        return int(self._collection.count())

    def sample_dimension(self) -> int | None:
        self._ensure()
        assert self._collection is not None
        if self._collection.count() == 0:
            return None
        peek = self._collection.peek(limit=1)
        embeddings = peek.get("embeddings") or []
        if not embeddings or embeddings[0] is None:
            return None
        return len(embeddings[0])

    def upsert_chunks(self, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict]) -> None:
        self._ensure()
        assert self._collection is not None
        self._collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def query(
        self,
        *,
        query_embedding: list[float],
        n_results: int,
        where: dict | None = None,
    ) -> dict:
        self._ensure()
        assert self._collection is not None
        kwargs: dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": max(1, n_results),
            "include": ["distances", "metadatas", "documents"],
        }
        if where:
            kwargs["where"] = where
        return self._collection.query(**kwargs)


_store: QuestionVectorStore | None = None


def get_vector_store(settings: Settings | None = None) -> QuestionVectorStore:
    """Return a store. When `settings` is omitted, reuse a process singleton bound to get_settings()."""
    global _store
    if settings is not None:
        return QuestionVectorStore(settings)
    if _store is None:
        _store = QuestionVectorStore(get_settings())
    return _store


def reset_vector_store_singleton() -> None:
    global _store
    _store = None


# ---------------------------------------------------------------------------
# Upsert / rebuild
# ---------------------------------------------------------------------------


def upsert_question_chunks(
    question: Question | QuestionIndexDoc,
    kps: list[str] | None = None,
    *,
    db: Session | None = None,
    store: QuestionVectorStore | None = None,
    settings: Settings | None = None,
) -> list[str]:
    """Incremental upsert of KP chunks for one question. Returns chunk ids."""
    s = settings or get_settings()
    vs = store or get_vector_store(s)
    if isinstance(question, Question):
        if db is None:
            raise ValueError("db is required when upserting an ORM Question")
        doc = question_to_index_doc(db, question, kps=kps)
    else:
        doc = question
        if kps is not None:
            doc = QuestionIndexDoc(
                question_id=doc.question_id,
                stem=doc.stem,
                answer=doc.answer,
                knowledge_points=list(kps),
                difficulty=doc.difficulty,
                source=doc.source,
                question_type=doc.question_type,
                region=doc.region,
                year=doc.year,
                number=doc.number,
            )

    chunks = docs_to_chunks(doc)
    ids = [c[0] for c in chunks]
    texts = [c[1] for c in chunks]
    metas = [c[2] for c in chunks]
    embeddings = embed_texts(texts, s)
    vs.upsert_chunks(ids, embeddings, texts, metas)
    return ids


def expected_vector_count(docs: Sequence[QuestionIndexDoc]) -> int:
    return sum(len(resolve_kps(d)) for d in docs)


def should_skip_rebuild(store: QuestionVectorStore, *, expected_count: int, embed_dim: int) -> bool:
    """Skip wipe when non-empty, dim matches, and count meets expected threshold."""
    count = store.count()
    if count == 0:
        return False
    dim = store.sample_dimension()
    if dim is None or dim != embed_dim:
        return False
    if count < expected_count:
        return False
    return True


def build_index_from_questions(
    docs: Iterable[QuestionIndexDoc],
    *,
    store: QuestionVectorStore | None = None,
    settings: Settings | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Smart rebuild: skip when healthy; otherwise clear and re-upsert all."""
    s = settings or get_settings()
    vs = store or get_vector_store(s)
    doc_list = list(docs)
    expected = expected_vector_count(doc_list)
    dim = s.chroma_embed_dim or DEFAULT_EMBED_DIM

    if not force and should_skip_rebuild(vs, expected_count=expected, embed_dim=dim):
        return {"rebuilt": False, "count": vs.count(), "expected": expected}

    # Dimension mismatch or empty / under-count → wipe
    existing_dim = vs.sample_dimension()
    if force or vs.count() == 0 or (existing_dim is not None and existing_dim != dim) or vs.count() < expected:
        vs.reset_collection()

    for doc in doc_list:
        upsert_question_chunks(doc, store=vs, settings=s)
    return {"rebuilt": True, "count": vs.count(), "expected": expected}


def build_index_from_exam_bank(
    db: Session,
    *,
    store: QuestionVectorStore | None = None,
    settings: Settings | None = None,
    force: bool = False,
) -> dict[str, Any]:
    questions = db.query(Question).all()
    docs = [question_to_index_doc(db, q) for q in questions]
    return build_index_from_questions(docs, store=store, settings=settings, force=force)


# ---------------------------------------------------------------------------
# Two-layer retrieval
# ---------------------------------------------------------------------------


def _keyword_rank(
    docs: Sequence[QuestionIndexDoc],
    *,
    knowledge_points: Sequence[str],
    difficulty: str | None,
    top_n: int = 20,
) -> list[QuestionIndexDoc]:
    target = {k.strip() for k in knowledge_points if k and k.strip()}
    scored: list[tuple[tuple[float, int], QuestionIndexDoc]] = []
    for doc in docs:
        doc_kps = {k for k in doc.knowledge_points if k}
        if not target:
            overlap = 0.0
        else:
            overlap = float(len(target & doc_kps))
            # exact name bonus
            overlap += 0.5 * float(len(target & doc_kps))
        diff_match = 1 if difficulty and doc.difficulty == difficulty else 0
        scored.append(((-overlap, -diff_match), doc))
    scored.sort(key=lambda x: x[0])
    # If no KP overlap at all, still return docs for full-collection fallback path
    if target:
        positive = [d for key, d in scored if key[0] < 0]
        if positive:
            return positive[:top_n]
        return []
    return [d for _, d in scored[:top_n]]


def retrieve_similar(
    *,
    knowledge_points: Sequence[str],
    corpus: Sequence[QuestionIndexDoc],
    difficulty: str | None = None,
    query_text: str | None = None,
    limit: int = 5,
    store: QuestionVectorStore | None = None,
    settings: Settings | None = None,
) -> list[SimilarHit]:
    """Keyword Top-20 → Chroma refine; degrade to keyword-only if Chroma fails."""
    s = settings or get_settings()
    vs = store or get_vector_store(s)
    limit = max(1, limit)

    candidates = _keyword_rank(corpus, knowledge_points=knowledge_points, difficulty=difficulty, top_n=20)
    keyword_hits = _keyword_hits_from_docs(candidates or list(corpus)[:20], knowledge_points, limit)

    try:
        q_parts = list(knowledge_points)
        if query_text:
            q_parts.append(query_text)
        if not q_parts:
            q_parts = ["化学"]
        query_embed = embed_texts([" ".join(q_parts)], s)[0]

        where = None
        n_results = limit
        if candidates:
            cand_ids = [str(d.question_id) for d in candidates]
            where = {"question_id": {"$in": cand_ids}}
            n_results = max(limit, min(len(cand_ids), 20))

        raw = vs.query(query_embedding=query_embed, n_results=n_results, where=where)
        return _collapse_chroma_results(raw, limit=limit, corpus=corpus)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Chroma retrieve failed; keyword-only degrade: %s", exc)
        return keyword_hits


def _keyword_hits_from_docs(
    docs: Sequence[QuestionIndexDoc],
    knowledge_points: Sequence[str],
    limit: int,
) -> list[SimilarHit]:
    target = {k.strip() for k in knowledge_points if k and k.strip()}
    hits: list[SimilarHit] = []
    for doc in docs[:limit]:
        doc_kps = {k for k in doc.knowledge_points if k}
        overlap = float(len(target & doc_kps)) if target else 0.0
        hits.append(
            SimilarHit(
                question_id=str(doc.question_id),
                score=overlap,
                stem=doc.stem,
                knowledge_points=list(doc.knowledge_points),
                difficulty=doc.difficulty,
                source=doc.source,
            )
        )
    return hits


def _collapse_chroma_results(raw: dict, *, limit: int, corpus: Sequence[QuestionIndexDoc]) -> list[SimilarHit]:
    ids_batches = raw.get("ids") or [[]]
    dist_batches = raw.get("distances") or [[]]
    meta_batches = raw.get("metadatas") or [[]]
    ids = ids_batches[0] if ids_batches else []
    dists = dist_batches[0] if dist_batches else []
    metas = meta_batches[0] if meta_batches else []

    by_qid: dict[str, SimilarHit] = {}
    corpus_map = {str(d.question_id): d for d in corpus}

    for i, raw_id in enumerate(ids):
        qid = strip_chunk_id(str(raw_id))
        dist = float(dists[i]) if i < len(dists) and dists[i] is not None else 1.0
        sim = 1.0 - dist
        meta = metas[i] if i < len(metas) and metas[i] else {}
        if qid in by_qid and by_qid[qid].score >= sim:
            continue
        doc = corpus_map.get(qid)
        by_qid[qid] = SimilarHit(
            question_id=qid,
            score=sim,
            stem=(doc.stem if doc else (meta.get("stem") if meta else None)),
            knowledge_points=(list(doc.knowledge_points) if doc else []),
            difficulty=(doc.difficulty if doc else meta.get("difficulty")),
            source=(doc.source if doc else meta.get("source")),
        )

    ordered = sorted(by_qid.values(), key=lambda h: h.score, reverse=True)
    return ordered[:limit]


def format_rag_context(hits: Sequence[SimilarHit], *, min_hits: int = 3, max_hits: int = 5) -> str | None:
    """Optional RAG inject helper (≥3 hits → up to 5 lines)."""
    if len(hits) < min_hits:
        return None
    lines = []
    for i, hit in enumerate(hits[:max_hits], start=1):
        ans = ""
        lines.append(f"真题{i}: {hit.stem or ''} 答案:{ans}")
    return "基于以下真题生成变种题:\n" + "\n\n".join(lines)


def load_corpus_from_db(db: Session) -> list[QuestionIndexDoc]:
    return [question_to_index_doc(db, q) for q in db.query(Question).all()]
