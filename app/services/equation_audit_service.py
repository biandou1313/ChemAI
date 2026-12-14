"""Orchestrate chem_audit for HTTP / tools."""

from __future__ import annotations

from typing import Any

from chem_audit.equation_audit import audit_equation as _audit


def audit_equation_report(equation: str, *, question_id: str | None = None) -> dict[str, Any]:
    report = _audit(equation, question_id=question_id)
    report.pop("_workflow_state", None)
    return report
