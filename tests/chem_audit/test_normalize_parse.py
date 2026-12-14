from chem_audit.equation_audit import normalize_equation, parse_equation


def test_normalize_arrows_and_subscripts():
    assert "->" in normalize_equation("2H2 + O2 → 2H2O")
    assert parse_equation(normalize_equation("2H2 + O2 = 2H2O")) is not None
    n = normalize_equation(r"$2H_2 + O_2 \rightarrow 2H_2O$")
    assert "H2" in n.replace(" ", "")
    assert "->" in n
    n2 = normalize_equation("2H₂ + O₂ → 2H₂O")
    assert "H2" in n2


def test_parse_sides():
    p = parse_equation(normalize_equation("2H2 + O2 -> 2H2O"))
    assert p is not None
    assert p.left == [(2, "H2"), (1, "O2")]
    assert p.right == [(2, "H2O")]


def test_parse_with_parens():
    p = parse_equation(normalize_equation("Ca(OH)2 + CO2 -> CaCO3 + H2O"))
    assert p is not None
    assert any(f == "Ca(OH)2" for _, f in p.left)
