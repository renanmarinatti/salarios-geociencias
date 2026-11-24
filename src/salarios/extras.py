"""E6: recortes extras, só descritivos (sem hipótese registrada).

Uso: uv run python -m salarios.extras 2025

- Diferença entre mulheres e homens dentro de cada setor e faixa, com intervalo por bootstrap da razão
  entre as medianas.
- Mediana por polo (município do estabelecimento).

Grava docs/e6_<ano>.md.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from salarios.analyze import SEED, bootstrap_median, money_k
from salarios.prepare import DOCS, fmt, load, load_config, md_table, prepare

# Código IBGE de 6 dígitos, como vem na RAIS.
POLES = {
    "330455": "Rio de Janeiro (RJ)",
    "330240": "Macaé (RJ)",
    "310620": "Belo Horizonte (MG)",
    "314480": "Nova Lima (MG)",
    "313170": "Itabira (MG)",
    "314000": "Mariana (MG)",
    "150553": "Parauapebas (PA)",
    "150215": "Canaã dos Carajás (PA)",
    "355030": "São Paulo (SP)",
    "292740": "Salvador (BA)",
    "530010": "Brasília (DF)",
    "520870": "Goiânia (GO)",
}
FEMALE, MALE = "2", "1"


def sex_gap(base: pd.DataFrame, names: dict, minimum: int) -> list[list[str]]:
    rng = np.random.default_rng(SEED)
    rows = []
    for (sector, band), group in base.groupby(["sector", "band"]):
        women = group.loc[group["sex"] == FEMALE, "pay"].to_numpy()
        men = group.loc[group["sex"] == MALE, "pay"].to_numpy()
        if len(women) < minimum or len(men) < minimum:
            continue
        ratio = bootstrap_median(women, rng) / bootstrap_median(men, rng)
        lo, hi = np.percentile(ratio, [2.5, 97.5])
        point = np.median(women) / np.median(men)
        rows.append(
            (
                list(names).index(sector),
                band,
                [
                    names[sector],
                    band,
                    f"{fmt(len(women))} / {fmt(len(men))}",
                    money_k(np.median(women)),
                    money_k(np.median(men)),
                    f"{point:.0%}",
                    f"{lo:.0%}–{hi:.0%}",
                ],
            )
        )
    return [r for *_, r in sorted(rows, key=lambda x: (x[0], x[1]))]


def poles(base: pd.DataFrame, names: dict, minimum: int) -> list[list[str]]:
    rows = []
    for code, name in POLES.items():
        sub = base[base["municipality"] == code]
        if len(sub) < minimum:
            continue
        top = sub["sector"].value_counts()
        main = f"{names[top.index[0]]} ({top.iloc[0] / len(sub):.0%})"
        senior = sub.loc[sub["band"] == "12+", "pay"]
        rows.append(
            [
                name,
                fmt(len(sub)),
                money_k(sub["pay"].median()),
                money_k(senior.median()) if len(senior) >= minimum else "—",
                main,
            ]
        )
    return sorted(rows, key=lambda r: -int(r[1].replace(".", "")))


def main(year: str) -> None:
    rules, sectors = load_config()
    names = sectors["nomes"]
    minimum = rules["celula_minima"]
    df = load(year)
    base, _ = prepare(df, rules, sectors, rules["cbo_principal"])
    base["municipality"] = base["municipality"].str.strip()
    women_share = (base["sex"] == FEMALE).mean()

    text = "\n".join(
        [
            f"# E6 — recortes extras, RAIS {year}",
            "",
            f"Gerado por `uv run python -m salarios.extras {year}`. Só descritivo: nenhuma hipótese foi",
            "registrada para estes recortes, então nada aqui é teste.",
            "",
            "## Mulheres e homens",
            f"Mulheres são {women_share:.0%} da base. Razão entre a mediana delas e a deles, dentro do mesmo",
            f"setor e da mesma faixa de carreira, com intervalo de 95% por bootstrap. Só células com {minimum}",
            "ou mais vínculos de cada sexo.",
            "",
            md_table(
                [
                    "setor",
                    "faixa",
                    "mulheres / homens",
                    "mediana delas",
                    "mediana deles",
                    "razão",
                    "intervalo de 95%",
                ],
                sex_gap(base, names, minimum),
            ),
            "",
            "A razão não controla cargo, jornada efetiva nem adicionais: mostra a diferença, não a causa.",
            "",
            "## Polos",
            "Município do estabelecimento. A sede de uma empresa concentra vínculos de quem trabalha em",
            "outro lugar (a da Petrobras, no Rio, é o caso maior). Não existe índice oficial de preços por",
            "município, então a correção por custo de vida prevista no plano não foi feita.",
            "",
            md_table(
                ["polo", "vínculos", "mediana", "mediana 12+", "setor principal"],
                poles(base, names, minimum),
            ),
            "",
        ]
    )
    (DOCS / f"e6_{year}.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
