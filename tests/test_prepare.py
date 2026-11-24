import pandas as pd
import pytest

from salarios.prepare import apply_filters, assign_sector, career_band, load_config

RULES, SECTORS = load_config()


@pytest.mark.parametrize(
    ("cnae", "nature", "expected"),
    [
        ("1921700", "2038", "petroleo"),  # sede da Petrobras, registrada como refino
        ("0600001", "2062", "petroleo"),  # operadora privada
        ("7210000", "2038", "petroleo"),  # pesquisa em economia mista (premissa: Petrobras)
        ("7210000", "2011", "publico"),  # pesquisa em empresa pública (premissa: SGB)
        ("7210000", "3999", "academia"),  # instituto de pesquisa privado
        ("0910600", "2062", "petroleo"),  # apoio à extração de petróleo
        ("0990401", "2062", "mineracao"),  # apoio à extração de minério de ferro
        ("0710301", "2046", "mineracao"),
        ("8532500", "1104", "academia"),  # universidade federal: ensino vem antes de público
        ("8411600", "1244", "publico"),
        ("3600601", "1031", "publico"),  # autarquia de água: natureza pública vence a CNAE
        ("3600601", "2038", "agua_saneamento"),  # companhia estadual de saneamento
        ("7119702", "2062", "servicos_tecnicos"),
        ("4312600", "2062", "servicos_tecnicos"),
        ("4399105", "2062", "agua_saneamento"),  # poço de água, antes da regra geral da divisão 43
        ("4211101", "2062", "infraestrutura"),
        ("6462000", "2046", "outros"),
    ],
)
def test_assign_sector(cnae, nature, expected):
    assert assign_sector(cnae, nature, SECTORS["regras"]) == expected


@pytest.mark.parametrize(
    ("age", "band"),
    [
        (20, "0-3"),
        (25, "0-3"),
        (26, "3-7"),
        (29, "3-7"),
        (30, "7-12"),
        (34, "7-12"),
        (35, "12+"),
        (70, "12+"),
    ],
)
def test_career_band(age, band):
    assert career_band(age, RULES["idade_formatura"], RULES["faixas"]) == band


def test_filters_remove_each_problem_once():
    base = dict(
        active_dec31="1",
        tenure_months=24.0,
        hours=40.0,
        contract_type="10",
        pay_mean=15000.0,
        pay_dec=15000.0,
    )
    rows = [
        base,
        {**base, "active_dec31": "0"},
        {**base, "tenure_months": 2.0},
        {**base, "hours": 20.0},
        {**base, "hours": 99.0},
        {**base, "contract_type": "50"},
        {**base, "pay_mean": 900.0},
    ]
    kept, funnel = apply_filters(pd.DataFrame(rows), RULES)
    assert len(kept) == 1
    assert [n for _, n in funnel] == [7, 6, 5, 3, 2, 1]
