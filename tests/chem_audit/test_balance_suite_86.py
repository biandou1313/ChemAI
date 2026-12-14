"""86-case coefficient balance red-line suite (doc 25 §9.3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from chem_audit.equation_audit import check_balance_only

CASES_PATH = Path(__file__).with_name("balance_cases_86.json")
CASES = json.loads(CASES_PATH.read_text(encoding="utf-8"))


def test_suite_has_exactly_86_cases():
    assert len(CASES) == 86
    cats = {c["category"] for c in CASES}
    assert cats >= {
        "combo",
        "decomp",
        "disp",
        "metathesis",
        "redox",
        "organic",
        "ionic",
        "electrode",
        "industrial",
    }


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_balance_case(case):
    result = check_balance_only(case["equation"])
    assert result.status == case["expect_balance"], f"{case['id']}: {result.message}"
