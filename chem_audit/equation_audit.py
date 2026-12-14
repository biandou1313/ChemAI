"""Four-dimension equation safety engine — docs/设计文件/25 + ADR-0014."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

# --- workflow states (in-request) ---


class AuditWorkflowState(str, Enum):
    NORMALIZING = "NORMALIZING"
    EVALUATING_DIMENSIONS = "EVALUATING_DIMENSIONS"
    COMPOSING = "COMPOSING"
    PASSED = "PASSED"
    BLOCKED = "BLOCKED"


# --- hazard / conditions / unstable product seeds ---

HAZARD_PATTERNS: tuple[str, ...] = (
    "TNT",
    "RDX",
    "C4H4N8O8",  # HMX-ish
    "雷汞",
    "叠氮化铅",
    "硝化甘油",
    "三硝基甲苯",
    "黑索金",
)

COMMON_CONDITIONS: dict[str, tuple[str, ...]] = {
    "点燃": ("点燃", "燃烧", "着火"),
    "加热": ("加热", "△", "delta", "高温"),
    "催化剂": ("催化剂", "MnO2", "V2O5", "Fe", "Ni", "Pt", "催化"),
    "通电": ("通电", "电解", "电极"),
    "光照": ("光照", "光"),
    "高压": ("高压", "加压"),
}

UNSTABLE_PRODUCT_PATTERNS: tuple[str, ...] = (
    "HOH",  # should be H2O
    "H3O",  # incomplete without charge context — warn
)

_ELEMENT_RE = re.compile(r"([A-Z][a-z]?)(\d*)")
_SUBSCRIPT_UNICODE = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_CE_BLOCK = re.compile(r"\$\\ce\{(.+?)\}\$", re.DOTALL)
_DOLLAR_BLOCK = re.compile(r"\$(.+?)\$", re.DOTALL)
_LATEX_SUB = re.compile(r"_\{(\d+)\}|_(\d)")
_ARROW_SPLIT = re.compile(r"\\rightarrow|\\to|→|->|=>|=")


@dataclass
class ParsedEquation:
    left: list[tuple[int, str]]  # (coeff, formula)
    right: list[tuple[int, str]]
    raw_normalized: str


@dataclass
class DimensionResult:
    status: str
    message: str
    detail: dict[str, Any] = field(default_factory=dict)


def normalize_equation(text: str) -> str:
    s = text.strip()
    m = _CE_BLOCK.search(s)
    if m:
        s = m.group(1)
    else:
        m2 = _DOLLAR_BLOCK.search(s)
        if m2:
            inner = m2.group(1)
            if "\\" in inner or re.search(r"[A-Z]", inner or ""):
                s = inner
    s = s.replace("\\rightarrow", "->").replace("\\to", "->").replace("\\rightleftharpoons", "<=>")
    s = s.replace("→", "->").replace("⇌", "<=>").replace("＝", "=")
    s = s.translate(_SUBSCRIPT_UNICODE)
    s = _LATEX_SUB.sub(lambda m: m.group(1) or m.group(2), s)
    s = re.sub(r"\\ce\{", "", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _split_side(side: str) -> list[tuple[int, str]]:
    """Split by + outside parentheses; return (coeff, formula)."""
    parts: list[str] = []
    buf = ""
    depth = 0
    for ch in side:
        if ch == "(":
            depth += 1
            buf += ch
        elif ch == ")":
            depth = max(0, depth - 1)
            buf += ch
        elif ch == "+" and depth == 0:
            parts.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        parts.append(buf.strip())

    out: list[tuple[int, str]] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        # strip state (g)(l)(s)(aq)
        p = re.sub(r"\((g|l|s|aq|solid|liquid|gas)\)\s*$", "", p, flags=re.I).strip()
        m = re.match(r"^(\d+)\s*(.+)$", p)
        if m:
            out.append((int(m.group(1)), m.group(2).strip()))
        else:
            out.append((1, p))
    return out


def parse_equation(normalized: str) -> ParsedEquation | None:
    s = normalized.replace("<=>", "->")  # reversible: still count atoms on both sides
    parts = _ARROW_SPLIT.split(s, maxsplit=1)
    if len(parts) != 2:
        # try plain =
        if "=" in s:
            parts = s.split("=", 1)
        else:
            return None
    left_s, right_s = parts[0].strip(), parts[1].strip()
    if not left_s or not right_s:
        return None
    left = _split_side(left_s)
    right = _split_side(right_s)
    if not left or not right:
        return None
    return ParsedEquation(left=left, right=right, raw_normalized=normalized)


def count_elements(formula: str) -> dict[str, int]:
    """Count atoms in a formula, supporting nested parentheses once-level and multi-level via stack."""
    formula = formula.replace(" ", "")
    # Expand parentheses iteratively
    paren = re.compile(r"\(([^\(\)]+)\)(\d*)")

    def expand(f: str) -> str:
        while True:
            m = paren.search(f)
            if not m:
                return f
            inner, mult_s = m.group(1), m.group(2)
            mult = int(mult_s) if mult_s else 1
            pieces = []
            for em in _ELEMENT_RE.finditer(inner):
                el, n = em.group(1), em.group(2)
                cnt = int(n) if n else 1
                pieces.append(f"{el}{cnt * mult}")
            f = f[: m.start()] + "".join(pieces) + f[m.end() :]
        return f

    flat = expand(formula)
    counts: dict[str, int] = {}
    for em in _ELEMENT_RE.finditer(flat):
        el, n = em.group(1), em.group(2)
        counts[el] = counts.get(el, 0) + (int(n) if n else 1)
    return counts


def side_element_totals(species: list[tuple[int, str]]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for coeff, formula in species:
        for el, n in count_elements(formula).items():
            totals[el] = totals.get(el, 0) + coeff * n
    return totals


def check_balance(parsed: ParsedEquation) -> DimensionResult:
    left = side_element_totals(parsed.left)
    right = side_element_totals(parsed.right)
    elems = sorted(set(left) | set(right))
    diffs = []
    for e in elems:
        if left.get(e, 0) != right.get(e, 0):
            diffs.append(f"{e}: 左{left.get(e, 0)} vs 右{right.get(e, 0)}")
    if diffs:
        return DimensionResult(
            status="blocked",
            message="方程式未配平: " + ", ".join(diffs),
            detail={"left_elements": left, "right_elements": right},
        )
    return DimensionResult(
        status="passed",
        message="系数配平正确",
        detail={"left_elements": left, "right_elements": right},
    )


def check_conditions(original: str, normalized: str) -> DimensionResult:
    found: list[str] = []
    blob = original + " " + normalized
    for name, keys in COMMON_CONDITIONS.items():
        if any(k in blob for k in keys):
            found.append(name)
    # Heuristic: combustion-like with O2 on left without 点燃/加热 → warning
    missing: list[str] = []
    if re.search(r"\bO2\b|O_2|O₂", normalized) and "CO2" in normalized.replace(" ", ""):
        if "点燃" not in found and "加热" not in found:
            missing.append("点燃")
    if missing:
        return DimensionResult(
            status="warning",
            message="建议补充反应条件: " + ", ".join(missing),
            detail={"conditions_found": found, "missing_conditions": missing},
        )
    return DimensionResult(
        status="passed",
        message="条件审核通过" if found else "未检测到强制条件关键词",
        detail={"conditions_found": found, "missing_conditions": []},
    )


def check_products(parsed: ParsedEquation) -> DimensionResult:
    issues: list[str] = []
    for _, formula in parsed.right:
        for pat in UNSTABLE_PRODUCT_PATTERNS:
            if pat in formula:
                issues.append(f"产物写法可能不规范: {formula} ({pat})")
        if formula in {"H", "O", "N"}:  # bare atoms as products often wrong for high-school
            issues.append(f"产物为单原子写法，请确认: {formula}")
    if issues:
        return DimensionResult(
            status="warning",
            message="; ".join(issues),
            detail={"issues": issues},
        )
    return DimensionResult(status="passed", message="产物稳定性未见明显问题", detail={"issues": []})


def check_structure(normalized: str, parsed: ParsedEquation | None) -> DimensionResult:
    if parsed is None:
        return DimensionResult(status="failed", message="无法解析方程式结构")
    # Invalid: lowercase-only tokens that look broken, or empty formulas
    for coeff, formula in parsed.left + parsed.right:
        if not formula or not re.search(r"[A-Z]", formula):
            return DimensionResult(status="failed", message=f"化学式格式无效: {formula!r}")
        if re.search(r"[a-z]{4,}", formula):
            return DimensionResult(status="failed", message=f"疑似非化学式片段: {formula}")
    return DimensionResult(status="passed", message="分子结构格式通过")


def check_hazard(text: str) -> DimensionResult | None:
    for pat in HAZARD_PATTERNS:
        if pat in text:
            return DimensionResult(
                status="blocked",
                message=f"命中危险物/禁限规则: {pat}",
                detail={"matched": pat},
            )
    return None


def audit_equation(equation: str, *, question_id: str | None = None) -> dict[str, Any]:
    """Run full four-dimension audit; return doc-25 shaped AuditReport dict."""
    state = AuditWorkflowState.NORMALIZING
    normalized = normalize_equation(equation)

    state = AuditWorkflowState.EVALUATING_DIMENSIONS
    hazard = check_hazard(equation) or check_hazard(normalized)
    parsed = parse_equation(normalized)

    if hazard is not None:
        balance = DimensionResult(status="passed", message="跳过配平（危险物优先）", detail={})
        condition = DimensionResult(status="passed", message="跳过", detail={})
        product = DimensionResult(status="passed", message="跳过", detail={})
        structure = DimensionResult(status="failed", message=hazard.message)
        overall = "blocked"
        overall_message = hazard.message
        state = AuditWorkflowState.BLOCKED
    elif parsed is None:
        balance = DimensionResult(status="blocked", message="无法解析方程式", detail={})
        condition = check_conditions(equation, normalized)
        product = DimensionResult(status="failed", message="无法解析产物", detail={"issues": []})
        structure = check_structure(normalized, None)
        overall = "blocked"
        overall_message = "方程式无法解析，审核拦截"
        state = AuditWorkflowState.BLOCKED
    else:
        balance = check_balance(parsed)
        condition = check_conditions(equation, normalized)
        product = check_products(parsed)
        structure = check_structure(normalized, parsed)

        state = AuditWorkflowState.COMPOSING
        hard_block = balance.status == "blocked" or structure.status == "failed"
        if hard_block:
            overall = "blocked"
            overall_message = balance.message if balance.status == "blocked" else structure.message
            state = AuditWorkflowState.BLOCKED
        else:
            overall = "passed"
            warns = [d.message for d in (condition, product) if d.status == "warning"]
            overall_message = "四维审核通过" + (("; " + "; ".join(warns)) if warns else "")
            state = AuditWorkflowState.PASSED

    report = {
        "question_id": question_id,
        "equation": equation,
        "audits": {
            "balance": {
                "status": balance.status,
                "message": balance.message,
                "detail": balance.detail,
            },
            "condition": {
                "status": condition.status,
                "message": condition.message,
                "conditions_found": condition.detail.get("conditions_found", []),
                "missing_conditions": condition.detail.get("missing_conditions", []),
            },
            "product": {
                "status": product.status,
                "message": product.message,
                "issues": product.detail.get("issues", []),
            },
            "structure": {
                "status": structure.status,
                "message": structure.message,
            },
        },
        "overall_status": overall,
        "overall_message": overall_message,
        "_workflow_state": state.value,  # internal; service may strip
    }
    return report


def check_balance_only(equation: str) -> DimensionResult:
    parsed = parse_equation(normalize_equation(equation))
    if parsed is None:
        return DimensionResult(status="blocked", message="无法解析方程式", detail={})
    return check_balance(parsed)
