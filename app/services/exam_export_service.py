"""Exam Word export (Doc 24 §10.1)."""

from __future__ import annotations

import json
from io import BytesIO
from typing import Any, Sequence

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# Section order + labels (Doc 24)
SECTION_ORDER = (
    ("choice", "一、选择题"),
    ("fill", "二、填空题"),
    ("calc", "三、计算题"),
    ("experiment", "四、实验题"),
    ("inference", "五、推断题"),
)

TYPE_ALIASES = {
    "choice": "choice",
    "single_choice": "choice",
    "multiple_choice": "choice",
    "选择题": "choice",
    "fill": "fill",
    "fill_blank": "fill",
    "填空题": "fill",
    "calc": "calc",
    "calculation": "calc",
    "计算题": "calc",
    "experiment": "experiment",
    "实验题": "experiment",
    "inference": "inference",
    "推断题": "inference",
    "unknown": "fill",
}

TEACHER_MARKER = "（含答案版）"
SEAL_LINE = "姓名：__________    班级：__________    得分：__________"


class ExamExportError(Exception):
    def __init__(self, code: str, message: str = ""):
        self.code = code
        self.message = message or code
        super().__init__(self.message)


def normalize_question_type(raw: str | None, *, has_options: bool = False) -> str:
    if raw:
        key = TYPE_ALIASES.get(raw.strip().lower()) or TYPE_ALIASES.get(raw.strip())
        if key:
            return key
    if has_options:
        return "choice"
    return "fill"


def _set_run_font(run, *, size_pt: float = 11, bold: bool = False, color: RGBColor | None = None, name: str = "SimSun"):
    run.bold = bold
    run.font.size = Pt(size_pt)
    if color is not None:
        run.font.color.rgb = color
    run.font.name = name
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), name)


def _parse_options(options_json: str | None) -> list[str]:
    if not options_json:
        return []
    try:
        data = json.loads(options_json)
    except json.JSONDecodeError:
        return [options_json]
    if isinstance(data, list):
        return [str(x) for x in data]
    if isinstance(data, dict):
        return [f"{k}. {v}" for k, v in data.items()]
    return [str(data)]


def question_dict_from_orm(q: Any) -> dict[str, Any]:
    """Map ORM Question (or duck-typed) to export dict."""
    options_json = getattr(q, "options_json", None)
    qtype = getattr(q, "question_type", None) or getattr(q, "type", None)
    return {
        "id": getattr(q, "id", None),
        "stem": getattr(q, "stem", "") or "",
        "answer": getattr(q, "answer", None),
        "analysis": getattr(q, "analysis", None),
        "options": _parse_options(options_json),
        "options_json": options_json,
        "type": normalize_question_type(qtype, has_options=bool(options_json)),
    }


def export_exam_to_docx(
    questions: Sequence[dict[str, Any]],
    exam_name: str,
    school_name: str = "",
    with_answers: bool = False,
) -> BytesIO:
    """Build A4 Word paper; returns BytesIO ready for download."""
    if not questions:
        raise ExamExportError("EMPTY_EXAM", "exam has no questions")

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.0)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(exam_name or "试卷")
    _set_run_font(run, size_pt=16, bold=True)

    if school_name:
        school_p = doc.add_paragraph()
        school_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_run_font(school_p.add_run(school_name), size_pt=11)

    # Seal / info line
    seal = doc.add_paragraph()
    seal.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_run_font(seal.add_run(SEAL_LINE), size_pt=11)

    if with_answers:
        marker = doc.add_paragraph()
        marker.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_run_font(marker.add_run(TEACHER_MARKER), size_pt=11, bold=True, color=RGBColor(0xCC, 0x00, 0x00))

    # Group by type
    grouped: dict[str, list[dict[str, Any]]] = {k: [] for k, _ in SECTION_ORDER}
    for q in questions:
        qtype = normalize_question_type(
            q.get("type") or q.get("question_type"),
            has_options=bool(q.get("options") or q.get("options_json")),
        )
        if qtype not in grouped:
            qtype = "fill"
        # Ensure options list
        item = dict(q)
        if "options" not in item and item.get("options_json"):
            item["options"] = _parse_options(item.get("options_json"))
        item["type"] = qtype
        grouped[qtype].append(item)

    for type_key, heading in SECTION_ORDER:
        items = grouped.get(type_key) or []
        if not items:
            continue
        h = doc.add_paragraph()
        _set_run_font(h.add_run(heading), size_pt=12, bold=True)

        for i, item in enumerate(items, start=1):
            stem_p = doc.add_paragraph()
            _set_run_font(stem_p.add_run(f"{i}. {item.get('stem') or ''}"), size_pt=11)

            if type_key == "choice":
                options = item.get("options") or _parse_options(item.get("options_json"))
                for opt in options:
                    op = doc.add_paragraph()
                    op.paragraph_format.left_indent = Cm(0.75)
                    _set_run_font(op.add_run(str(opt)), size_pt=11)
            elif type_key in {"calc", "experiment", "inference"}:
                blank = doc.add_paragraph()
                _set_run_font(blank.add_run("答题区：_______________________________"), size_pt=11)

            if with_answers:
                ans = item.get("answer")
                if ans:
                    ap = doc.add_paragraph()
                    _set_run_font(
                        ap.add_run(f"【答案】{ans}"),
                        size_pt=11,
                        color=RGBColor(0xCC, 0x00, 0x00),
                    )
                analysis = item.get("analysis")
                if analysis:
                    gp = doc.add_paragraph()
                    _set_run_font(
                        gp.add_run(f"【解析】{analysis}"),
                        size_pt=11,
                        color=RGBColor(0x00, 0x80, 0x00),
                    )

    if with_answers:
        foot = doc.add_paragraph()
        foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_run_font(foot.add_run(TEACHER_MARKER), size_pt=10, color=RGBColor(0xCC, 0x00, 0x00))

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf
