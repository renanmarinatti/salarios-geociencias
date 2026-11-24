"""E5: o que a RAIS mostra do trabalho regulatório (ANM, licenciamento).

Uso: uv run python -m salarios.regulatorio 2025

O plano previa medir a demanda com os dados abertos da ANM (Cadastro Mineiro e SIGMINE). Em
24/11/2026 o servidor app.anm.gov.br recusou a conexão (TLS reiniciado) por terminal e por navegador,
e a etapa ficou só com a RAIS. Grava docs/e5_<ano>.md.
"""

from __future__ import annotations

import sys

from salarios.prepare import DOCS, fmt, load, load_config, md_table, prepare

GROUPS = {
    "6911": "Serviços jurídicos (6911)",
    "7020": "Consultoria em gestão (7020)",
    "7119702": "Estudos geológicos (7119-7/02)",
    "7112": "Serviços de engenharia (7112)",
    "7119701": "Cartografia, topografia e geodésia (7119-7/01)",
    "7119799": "Outros serviços técnicos (7119-7/99)",
}
# Tamanho do estabelecimento na RAIS: 1 = nenhum empregado, 2 = 1 a 4, 3 = 5 a 9, 4 = 10 a 19,
# 5 = 20 a 49, 6 = 50 a 99, 7 = 100 a 249, 8 = 250 a 499, 9 = 500 a 999, 10 = 1.000 ou mais.
SIZE = {
    "até 19 empregados": ["1", "2", "3", "4"],
    "20 a 99": ["5", "6"],
    "100 ou mais": ["7", "8", "9", "10"],
}


def money_k(x: float) -> str:
    return f"{x / 1000:,.1f}".replace(".", ",") + " mil"


def main(year: str) -> None:
    rules, sectors = load_config()
    minimum = rules["celula_minima"]
    base, _ = prepare(load(year), rules, sectors, rules["cbo_principal"])
    base["firm_size"] = base["firm_size"].astype(str).str.strip()

    rows = []
    for prefix, name in GROUPS.items():
        sub = base[base["cnae"].str.startswith(prefix)]
        med = money_k(sub["pay"].median()) if len(sub) >= minimum else "—"
        rows.append([name, fmt(len(sub)), med])

    studies = base[base["cnae"] == "7119702"]
    size_rows = []
    for label, codes in SIZE.items():
        sub = studies[studies["firm_size"].isin(codes)]
        size_rows.append(
            [label, fmt(len(sub)), money_k(sub["pay"].median()) if len(sub) >= minimum else "—"]
        )

    text = "\n".join(
        [
            f"# E5 — trabalho regulatório, RAIS {year}",
            "",
            f"Gerado por `uv run python -m salarios.regulatorio {year}`.",
            "",
            "## O que ficou de fora",
            "A demanda pelo trabalho regulatório seria medida com os dados abertos da ANM (requerimentos",
            "por ano, fase, substância e lugar). Em 24/11/2026 o servidor `app.anm.gov.br` reiniciou a",
            "conexão em todas as tentativas, por terminal e por navegador, e a página de dados.gov.br só",
            "lista os arquivos com JavaScript. Essa parte fica pendente.",
            "",
            "## Onde a RAIS enxerga geólogos que poderiam fazer esse trabalho",
            "Geólogos e geofísicos da base da E1 (com as mesmas regras), por atividade do empregador.",
            "",
            md_table(["atividade do empregador", "vínculos", "mediana"], rows),
            "",
            "Só um geólogo com carteira assinada trabalha em escritório jurídico. A consultoria regulatória,",
            'se existe com vínculo CLT, está dentro de "estudos geológicos" e de "engenharia", misturada',
            "com sondagem, geotecnia e ambiental, e a RAIS não a separa.",
            "",
            "## Estudos geológicos por porte do estabelecimento",
            "As empresas pequenas são onde se esperaria a consultoria de processos na ANM.",
            "",
            md_table(["porte", "vínculos", "mediana"], size_rows),
            "",
            "## Conclusão da etapa",
            "Evidência salarial fraca, como o plano previa: a função regulatória não aparece na RAIS, e",
            "quem a exerce como autônomo, PJ ou responsável técnico por processo nem entra na base.",
            "",
        ]
    )
    (DOCS / f"e5_{year}.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
