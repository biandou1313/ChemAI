from app.services.equation_audit_service import audit_equation_report


def test_service_strips_internal_workflow():
    r = audit_equation_report("2H2 + O2 -> 2H2O")
    assert "_workflow_state" not in r
    assert r["overall_status"] == "passed"


def test_service_blocked_unbalanced():
    r = audit_equation_report("Fe + O2 -> Fe2O3")
    assert r["overall_status"] == "blocked"
    assert r["audits"]["balance"]["status"] == "blocked"


def test_warning_still_passed():
    r = audit_equation_report("CH4 + 2O2 -> CO2 + 2H2O")
    assert r["overall_status"] == "passed"
