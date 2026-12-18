"""Barrier diagnosis — Doc 26 + ADR-0017 (Rule Preclassify → LLM → Confidence Fusion)."""

from __future__ import annotations

import json
import re
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Protocol

import httpx
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.domain.identity.models import ROLE_ADMIN, ROLE_STUDENT, Student
from app.domain.org.models import Class, Grade
from app.domain.teaching.models import DiagnosisOverrideLog, ExamRecord, Question, StudentAnswer

logger = logging.getLogger(__name__)

BARRIER_TYPES = ("concept", "reading", "expression")
BATCH_CAP_DEFAULT = 10
MAX_WORKERS_DEFAULT = 5
RULE_CONFIDENCE_MID = 0.6
JSON_EXTRACT_RE = re.compile(r"\{[\s\S]*\}")

# Doc §4.2 keyword lists (substring match, case-sensitive Chinese)
CONCEPT_KEYWORDS = (
    "概念",
    "原理",
    "定义",
    "不理解",
    "混淆",
    "分不清",
    "不知道",
    "没见过",
    "记错了",
    "没学过",
    "搞混了",
    "一直以为",
    "本质",
    "规律",
    "理解错误",
    "化学式错了",
    "方程式不会",
    "反应原理",
    "判断依据",
)
READING_KEYWORDS = (
    "看错",
    "漏看",
    "审题",
    "陷阱",
    "没注意",
    "以为是",
    "粗心",
    "看漏",
    "没看到",
    "忽略了",
    "读错",
    "没仔细",
    "理解错题意",
    "答非所问",
    "题目说的是",
    "我当成",
    "没注意到",
)
EXPRESSION_KEYWORDS = (
    "写错",
    "表述",
    "方程式",
    "计算错",
    "符号",
    "单位",
    "忘了写",
    "没写全",
    "配平错了",
    "条件写漏",
    "箭头",
    "气体符号",
    "沉淀符号",
    "有效数字",
    "没化简",
    "格式不对",
    "忘写单位",
    "少写了",
)

SYSTEM_PROMPT = (
    "你是教育心理学专家。分析学生障碍类型: "
    "concept(概念理解偏差) / reading(审题信息不全) / expression(无法规范表述)。"
    "只返回 JSON，字段: barrier_type, confidence, reasoning, suggestion。"
)


class DiagnosisServiceError(Exception):
    def __init__(self, code: str, message: str = "", *, details: dict | None = None):
        self.code = code
        self.message = message or code
        self.details = details or {}
        super().__init__(self.message)


@dataclass(frozen=True)
class RuleHint:
    barrier_type: str | None  # None => uncertain
    confidence: float | None
    uncertain: bool


@dataclass(frozen=True)
class LlmResult:
    barrier_type: str
    confidence: float
    reasoning: str = ""
    suggestion: str = ""


@dataclass(frozen=True)
class FusionResult:
    barrier_type: str
    confidence: float
    needs_review: bool
    conflict: bool


class LlmClassifier(Protocol):
    def classify(self, *, stem: str, student_answer: str, correct_answer: str, history: list[dict]) -> LlmResult:
        ...


def empty_profile() -> dict[str, float]:
    return {"concept": 0.0, "reading": 0.0, "expression": 0.0}


def parse_profile_json(raw: str | None) -> dict[str, float]:
    profile = empty_profile()
    if not raw:
        return profile
    try:
        data = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return profile
    if not isinstance(data, dict):
        return profile
    for key in BARRIER_TYPES:
        try:
            profile[key] = float(data.get(key, 0.0))
        except (TypeError, ValueError):
            profile[key] = 0.0
    return profile


def profile_to_json(profile: dict[str, float]) -> str:
    return json.dumps({k: round(float(profile.get(k, 0.0)), 2) for k in BARRIER_TYPES}, ensure_ascii=False)


def dominant_barrier(profile: dict[str, float]) -> str:
    return max(BARRIER_TYPES, key=lambda k: profile.get(k, 0.0))


def preclassify_text(text: str | None) -> RuleHint:
    """Doc §4.2 keyword Rule Preclassify — in-memory only."""
    blob = text or ""
    hits: list[tuple[str, int]] = []
    for barrier, keywords in (
        ("concept", CONCEPT_KEYWORDS),
        ("reading", READING_KEYWORDS),
        ("expression", EXPRESSION_KEYWORDS),
    ):
        count = sum(1 for kw in keywords if kw in blob)
        if count:
            hits.append((barrier, count))
    if not hits:
        return RuleHint(barrier_type=None, confidence=None, uncertain=True)
    hits.sort(key=lambda x: x[1], reverse=True)
    return RuleHint(barrier_type=hits[0][0], confidence=RULE_CONFIDENCE_MID, uncertain=False)


def extract_json_object(content: str) -> dict[str, Any]:
    match = JSON_EXTRACT_RE.search(content or "")
    if not match:
        raise DiagnosisServiceError("LLM_JSON_INVALID", "no JSON object in LLM content")
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        raise DiagnosisServiceError("LLM_JSON_INVALID", str(e)) from e
    if not isinstance(data, dict):
        raise DiagnosisServiceError("LLM_JSON_INVALID", "JSON root must be object")
    return data


def parse_llm_payload(data: dict[str, Any]) -> LlmResult:
    barrier = data.get("barrier_type")
    if barrier not in BARRIER_TYPES:
        raise DiagnosisServiceError("LLM_BARRIER_ILLEGAL", f"illegal barrier_type: {barrier!r}")
    try:
        confidence = float(data.get("confidence", 0.0))
    except (TypeError, ValueError) as e:
        raise DiagnosisServiceError("LLM_CONFIDENCE_INVALID", str(e)) from e
    confidence = max(0.0, min(1.0, confidence))
    return LlmResult(
        barrier_type=str(barrier),
        confidence=confidence,
        reasoning=str(data.get("reasoning") or ""),
        suggestion=str(data.get("suggestion") or ""),
    )


def fuse_confidence(rule: RuleHint, llm: LlmResult) -> FusionResult:
    """ADR-0017: final type follows LLM; same-type may raise; conflict lowers + needs_review."""
    conflict = bool(not rule.uncertain and rule.barrier_type is not None and rule.barrier_type != llm.barrier_type)
    if conflict:
        confidence = min(llm.confidence * 0.8, 0.69)
        needs_review = True
    elif not rule.uncertain and rule.barrier_type == llm.barrier_type:
        rule_c = rule.confidence if rule.confidence is not None else RULE_CONFIDENCE_MID
        confidence = min(1.0, max(llm.confidence, rule_c) + 0.1)
        needs_review = confidence < 0.7
    else:
        confidence = llm.confidence
        needs_review = confidence < 0.7
    if 0.7 <= confidence < 0.8:
        # adopt with attention — still surface review cue lightly via needs_review=False
        needs_review = needs_review or False
    return FusionResult(
        barrier_type=llm.barrier_type,
        confidence=round(confidence, 4),
        needs_review=needs_review or conflict,
        conflict=conflict,
    )


class StubLlmClassifier:
    """Offline classifier for pytest — keyword-biased deterministic output."""

    def __init__(self, *, force_type: str | None = None, force_confidence: float = 0.85):
        self.force_type = force_type
        self.force_confidence = force_confidence

    def classify(self, *, stem: str, student_answer: str, correct_answer: str, history: list[dict]) -> LlmResult:
        if self.force_type:
            if self.force_type not in BARRIER_TYPES:
                raise DiagnosisServiceError("LLM_BARRIER_ILLEGAL", self.force_type)
            return LlmResult(barrier_type=self.force_type, confidence=self.force_confidence, reasoning="stub")
        hint = preclassify_text(f"{stem}\n{student_answer}\n{correct_answer}")
        barrier = hint.barrier_type or "concept"
        return LlmResult(barrier_type=barrier, confidence=self.force_confidence, reasoning="stub")


class HttpLlmClassifier:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def classify(self, *, stem: str, student_answer: str, correct_answer: str, history: list[dict]) -> LlmResult:
        s = self.settings
        if s.diagnosis_test_mode:
            return StubLlmClassifier().classify(
                stem=stem,
                student_answer=student_answer,
                correct_answer=correct_answer,
                history=history,
            )
        if not s.diagnosis_llm_api_key:
            raise DiagnosisServiceError(
                "LLM_UNAVAILABLE",
                "diagnosis_llm_api_key missing; set DIAGNOSIS_TEST_MODE=1 for stub",
            )
        user = (
            f"题目: {(stem or '')[:500]}\n"
            f"学生答案: {student_answer or ''}\n"
            f"正确答案: {correct_answer or ''}\n"
            f"历史错题: {json.dumps(history[:5], ensure_ascii=False)}"
        )
        url = f"{s.diagnosis_llm_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {s.diagnosis_llm_api_key}", "Content-Type": "application/json"}
        body = {
            "model": s.diagnosis_llm_model,
            "temperature": 0.3,
            "max_tokens": 2000,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user},
            ],
        }
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, headers=headers, json=body)
                resp.raise_for_status()
                payload = resp.json()
            content = payload["choices"][0]["message"]["content"]
        except Exception as e:
            raise DiagnosisServiceError("LLM_HTTP_FAILED", str(e)) from e
        return parse_llm_payload(extract_json_object(content))


_llm_override: LlmClassifier | None = None


def set_llm_classifier_override(classifier: LlmClassifier | None) -> None:
    """Test hook — inject stub without hitting the network."""
    global _llm_override
    _llm_override = classifier


def get_llm_classifier(settings: Settings | None = None) -> LlmClassifier:
    if _llm_override is not None:
        return _llm_override
    return HttpLlmClassifier(settings)


def _assert_exam_school_scope(
    db: Session,
    exam: ExamRecord,
    *,
    school_id: int | None,
    role: str,
    student_id: int | None = None,
) -> None:
    if role == ROLE_ADMIN:
        return
    if role == ROLE_STUDENT:
        if student_id is None:
            raise DiagnosisServiceError("EXAM_FORBIDDEN", "student scope required")
        stu = db.get(Student, student_id)
        if stu is None or stu.class_id != exam.class_id:
            raise DiagnosisServiceError("EXAM_FORBIDDEN", "exam not in student class")
        return
    if school_id is None:
        raise DiagnosisServiceError("EXAM_FORBIDDEN", "school scope required")
    clazz = db.get(Class, exam.class_id)
    if clazz is None:
        raise DiagnosisServiceError("CLASS_NOT_FOUND")
    grade = db.get(Grade, clazz.grade_id)
    if grade is None or grade.school_id != school_id:
        raise DiagnosisServiceError("EXAM_FORBIDDEN", "exam not in school scope")


def _assert_class_school_scope(
    db: Session,
    class_id: int,
    *,
    school_id: int | None,
    role: str,
    student_id: int | None = None,
) -> Class:
    clazz = db.get(Class, class_id)
    if clazz is None:
        raise DiagnosisServiceError("CLASS_NOT_FOUND")
    if role == ROLE_ADMIN:
        return clazz
    if role == ROLE_STUDENT:
        if student_id is None:
            raise DiagnosisServiceError("CLASS_FORBIDDEN", "student scope required")
        stu = db.get(Student, student_id)
        if stu is None or stu.class_id != class_id:
            raise DiagnosisServiceError("CLASS_FORBIDDEN", "class not in student scope")
        return clazz
    if school_id is None:
        raise DiagnosisServiceError("CLASS_FORBIDDEN", "school scope required")
    grade = db.get(Grade, clazz.grade_id)
    if grade is None or grade.school_id != school_id:
        raise DiagnosisServiceError("CLASS_FORBIDDEN", "class not in school scope")
    return clazz


def select_undiagnosed_wrongs(db: Session, exam_id: int, *, limit: int) -> list[StudentAnswer]:
    rows = (
        db.query(StudentAnswer)
        .filter(
            StudentAnswer.exam_id == exam_id,
            StudentAnswer.is_correct.is_(False),
            StudentAnswer.barrier_type.is_(None),
        )
        .order_by(StudentAnswer.id.asc())
        .limit(limit)
        .all()
    )
    return list(rows)


def _history_for_student(db: Session, student_id: int, *, exclude_answer_id: int) -> list[dict]:
    rows = (
        db.query(StudentAnswer)
        .filter(
            StudentAnswer.student_id == student_id,
            StudentAnswer.is_correct.is_(False),
            StudentAnswer.id != exclude_answer_id,
        )
        .order_by(StudentAnswer.id.desc())
        .limit(5)
        .all()
    )
    out: list[dict] = []
    for a in rows:
        q = db.get(Question, a.question_id)
        out.append(
            {
                "stem": (q.stem if q else "")[:200],
                "student_answer": a.content or "",
                "correct_answer": (q.answer if q else "") or "",
                "barrier_type": a.barrier_type,
            }
        )
    return out


def _analyze_one(
    *,
    answer: StudentAnswer,
    question: Question | None,
    history: list[dict],
    classifier: LlmClassifier,
) -> tuple[int, FusionResult | None, str | None]:
    """Returns (answer_id, fusion|None, error|None)."""
    stem = question.stem if question else ""
    correct = (question.answer if question else "") or ""
    student_ans = answer.content or ""
    rule_text = f"{stem}\n{student_ans}\n{correct}"
    rule = preclassify_text(rule_text)
    try:
        llm = classifier.classify(
            stem=stem,
            student_answer=student_ans,
            correct_answer=correct,
            history=history,
        )
        fusion = fuse_confidence(rule, llm)
        return answer.id, fusion, None
    except DiagnosisServiceError as e:
        return answer.id, None, e.code
    except Exception as e:
        logger.exception("diagnosis analyze failed for answer %s", answer.id)
        return answer.id, None, str(e)


def run_batch_diagnosis(
    db: Session,
    *,
    exam_id: int,
    school_id: int | None,
    role: str,
    classifier: LlmClassifier | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    s = settings or get_settings()
    exam = db.get(ExamRecord, exam_id)
    if exam is None:
        raise DiagnosisServiceError("EXAM_NOT_FOUND")
    _assert_exam_school_scope(db, exam, school_id=school_id, role=role)

    cap = s.diagnosis_batch_cap or BATCH_CAP_DEFAULT
    workers = s.diagnosis_max_workers or MAX_WORKERS_DEFAULT
    answers = select_undiagnosed_wrongs(db, exam_id, limit=cap)
    clf = classifier or get_llm_classifier(s)

    # Snapshot ORM data for threads (avoid Session use off-thread)
    jobs: list[dict[str, Any]] = []
    for ans in answers:
        q = db.get(Question, ans.question_id)
        hist = _history_for_student(db, ans.student_id, exclude_answer_id=ans.id)
        jobs.append(
            {
                "answer_id": ans.id,
                "student_id": ans.student_id,
                "stem": q.stem if q else "",
                "correct": (q.answer if q else "") or "",
                "student_answer": ans.content or "",
                "history": hist,
            }
        )

    results: list[tuple[int, FusionResult | None, str | None]] = []
    if jobs:
        with ThreadPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
            futs = [
                pool.submit(
                    _analyze_one,
                    answer=StudentAnswer(
                        id=job["answer_id"],
                        student_id=job["student_id"],
                        question_id=0,
                        content=job["student_answer"],
                    ),
                    question=Question(id=0, stem=job["stem"], answer=job["correct"]),
                    history=job["history"],
                    classifier=clf,
                )
                for job in jobs
            ]
            for fut in as_completed(futs):
                results.append(fut.result())

    analyzed = 0
    failed = 0
    items: list[dict[str, Any]] = []
    touched_students: set[int] = set()
    by_id = {a.id: a for a in answers}

    for answer_id, fusion, err in results:
        ans = by_id.get(answer_id)
        if ans is None:
            failed += 1
            continue
        if fusion is None:
            failed += 1
            items.append({"answer_id": answer_id, "student_id": ans.student_id, "error": err, "needs_review": False})
            continue
        ans.barrier_type = fusion.barrier_type
        analyzed += 1
        touched_students.add(ans.student_id)
        items.append(
            {
                "answer_id": answer_id,
                "student_id": ans.student_id,
                "barrier_type": fusion.barrier_type,
                "needs_review": fusion.needs_review,
                "conflict": fusion.conflict,
            }
        )

    db.flush()
    for sid in touched_students:
        aggregate_student_profile(db, sid)

    db.commit()
    return {
        "success": True,
        "analyzed_count": analyzed,
        "failed_count": failed,
        "items": items,
    }


def aggregate_student_profile(db: Session, student_id: int) -> dict[str, float]:
    student = db.get(Student, student_id)
    if student is None:
        raise DiagnosisServiceError("STUDENT_NOT_FOUND")
    rows = (
        db.query(StudentAnswer)
        .filter(
            StudentAnswer.student_id == student_id,
            StudentAnswer.is_correct.is_(False),
            StudentAnswer.barrier_type.is_not(None),
        )
        .all()
    )
    counts = {k: 0 for k in BARRIER_TYPES}
    for a in rows:
        if a.barrier_type in counts:
            counts[a.barrier_type] += 1
    total = sum(counts.values())
    if total == 0:
        profile = empty_profile()
    else:
        profile = {k: round(counts[k] / total, 2) for k in BARRIER_TYPES}
        # fix rounding drift so sum ≈ 1.0
        drift = round(1.0 - sum(profile.values()), 2)
        if drift != 0.0:
            top = dominant_barrier(profile)
            profile[top] = round(profile[top] + drift, 2)
    student.barrier_profile_json = profile_to_json(profile)
    student.barrier_last_updated = datetime.now(timezone.utc)
    db.flush()
    return profile


def override_student_barrier(
    db: Session,
    *,
    student_id: int,
    teacher_id: int,
    barrier_type: str,
    reason: str,
    school_id: int | None,
    role: str,
) -> dict[str, Any]:
    if barrier_type not in BARRIER_TYPES:
        raise DiagnosisServiceError("BARRIER_ILLEGAL", f"illegal barrier_type: {barrier_type}")
    reason_clean = (reason or "").strip()
    if not reason_clean:
        raise DiagnosisServiceError("REASON_REQUIRED", "override reason required")

    student = db.get(Student, student_id)
    if student is None:
        raise DiagnosisServiceError("STUDENT_NOT_FOUND")
    _assert_class_school_scope(db, student.class_id, school_id=school_id, role=role)

    old = parse_profile_json(student.barrier_profile_json)
    new_profile = empty_profile()
    new_profile[barrier_type] = 1.0
    student.barrier_profile_json = profile_to_json(new_profile)
    student.barrier_last_updated = datetime.now(timezone.utc)
    log = DiagnosisOverrideLog(
        student_id=student_id,
        teacher_id=teacher_id,
        barrier_type=barrier_type,
        reason=reason_clean,
    )
    db.add(log)
    db.commit()
    return {
        "success": True,
        "message": "override applied",
        "student_id": str(student_id),
        "old_barrier": old,
        "new_barrier": new_profile,
    }


def get_class_barrier_distribution(
    db: Session,
    *,
    class_id: int,
    exam_id: int,
    school_id: int | None,
    role: str,
    student_id: int | None = None,
    needs_review_answer_ids: set[int] | None = None,
) -> dict[str, Any]:
    clazz = _assert_class_school_scope(
        db, class_id, school_id=school_id, role=role, student_id=student_id
    )
    exam = db.get(ExamRecord, exam_id)
    if exam is None:
        raise DiagnosisServiceError("EXAM_NOT_FOUND")
    if exam.class_id != class_id:
        raise DiagnosisServiceError("EXAM_CLASS_MISMATCH", "exam does not belong to class")
    _assert_exam_school_scope(
        db, exam, school_id=school_id, role=role, student_id=student_id
    )

    students = db.query(Student).filter(Student.class_id == class_id).order_by(Student.id.asc()).all()
    review_ids = needs_review_answer_ids or set()
    student_payloads: list[dict[str, Any]] = []
    class_dist = {k: 0 for k in BARRIER_TYPES}

    for stu in students:
        exam_answers = (
            db.query(StudentAnswer)
            .filter(
                StudentAnswer.student_id == stu.id,
                StudentAnswer.exam_id == exam_id,
                StudentAnswer.is_correct.is_(False),
                StudentAnswer.barrier_type.is_not(None),
            )
            .all()
        )
        has_override = (
            db.query(DiagnosisOverrideLog.id)
            .filter(DiagnosisOverrideLog.student_id == stu.id)
            .limit(1)
            .first()
            is not None
        )
        # Override is authoritative; otherwise prefer exam-scoped diagnosed wrongs.
        if has_override and stu.barrier_profile_json:
            profile = parse_profile_json(stu.barrier_profile_json)
            review_for_student: list[int] = []
        elif exam_answers:
            counts = {k: 0 for k in BARRIER_TYPES}
            for a in exam_answers:
                if a.barrier_type in counts:
                    counts[a.barrier_type] += 1
            total = sum(counts.values()) or 1
            profile = {k: round(counts[k] / total, 2) for k in BARRIER_TYPES}
            review_for_student = [a.id for a in exam_answers if a.id in review_ids]
        else:
            profile = parse_profile_json(stu.barrier_profile_json)
            review_for_student = []

        dom = dominant_barrier(profile)
        if any(profile[k] > 0 for k in BARRIER_TYPES):
            class_dist[dom] += 1

        student_payloads.append(
            {
                "student_id": str(stu.id),
                "student_name": stu.name,
                "barrier_type": profile,
                "dominant_barrier": dom,
                "weak_knowledge_points": [],
                "needs_review": bool(review_for_student),
            }
        )

    return {
        "class_id": str(class_id),
        "exam_record_id": str(exam_id),
        "students": student_payloads,
        "class_barrier_distribution": class_dist,
    }
