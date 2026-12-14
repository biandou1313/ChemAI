from chem_audit.equation_audit import audit_equation, check_balance_only


def test_balance_passed_and_blocked():
    assert check_balance_only("2H2 + O2 -> 2H2O").status == "passed"
    assert check_balance_only("H2 + O2 -> H2O").status == "blocked"


def test_warning_does_not_block_overall():
    # combustion without 点燃 → condition warning, but balanced
    r = audit_equation("CH4 + 2O2 -> CO2 + 2H2O")
    assert r["audits"]["balance"]["status"] == "passed"
    assert r["overall_status"] == "passed"
    # may warn on conditions
    assert r["audits"]["condition"]["status"] in {"passed", "warning"}


def test_hazard_blocks():
    r = audit_equation("something 硝化甘油 explosion")
    assert r["overall_status"] == "blocked"


def test_unparseable_not_passed():
    r = audit_equation("not an equation at all")
    assert r["overall_status"] != "passed"


def test_report_shape():
    r = audit_equation("2H2 + O2 -> 2H2O", question_id="q_test")
    assert set(r["audits"]) == {"balance", "condition", "product", "structure"}
    assert r["overall_status"] in {"passed", "blocked"}
    assert "equation" in r and "overall_message" in r
    assert r["question_id"] == "q_test"
