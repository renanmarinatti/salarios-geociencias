import numpy as np
import pandas as pd
import pytest

from salarios.series_report import normalize, pearson_ci, to_number


def test_normalize_old_and_new_headers():
    old = [
        "CBO Ocupação 2002",
        "CNAE 2.0 Subclasse",
        "Natureza Jurídica",
        "Vínculo Ativo 31/12",
        "Tipo Vínculo",
        "Qtd Hora Contr",
        "Tempo Emprego",
        "Idade",
        "Vl Remun Média Nom",
        "Sexo Trabalhador",
        "Tipo Estab",
    ]
    mapping = normalize(old)
    assert mapping["Vl Remun Média Nom"] == "pay_mean"
    assert mapping["CBO Ocupação 2002"] == "cbo"
    assert "Tipo Estab" not in mapping


def test_normalize_missing_field_raises():
    with pytest.raises(KeyError):
        normalize(["Idade"])


def test_to_number_comma_and_dot():
    assert to_number(pd.Series(["0000012000,50", "  44"])).tolist() == [12000.5, 44.0]
    assert to_number(pd.Series(["12000.50", "6.5"])).tolist() == [12000.5, 6.5]


def test_pearson_ci_brackets_r():
    rng = np.random.default_rng(0)
    x = rng.normal(size=15)
    r, lo, hi = pearson_ci(x, x + rng.normal(scale=0.5, size=15))
    assert lo < r < hi and r > 0.5
