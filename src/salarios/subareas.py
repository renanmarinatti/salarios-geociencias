"""E4: subárea e especialidade (H4) com as ocupações da RAIS.

Uso: uv run python -m salarios.subareas 2025

Aplica as regras de qualidade da E1 às especialidades de engenharia da família 2142 e 2140 e às
ocupações da família 2134, e testa a H4 como descrita na emenda 3 de docs/hipoteses.md. Grava
docs/e4_<ano>.md e resultados/e4_ocupacoes_<ano>.csv.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from salarios.analyze import RESULTS, SEED, describe, money_k, ordered_verdict, save_verdict
from salarios.prepare import DOCS, apply_filters, career_band, fmt, load, load_config, md_table

OCCUPATIONS = {
    "214230": "Eng. civil de geotecnia",
    "214225": "Eng. civil de ferrovias e metrovias",
    "214255": "Eng. civil de rodovias",
    "214005": "Eng. ambiental",
    "214205": "Eng. civil (geral)",
    "214705": "Eng. de minas",
    "213405": "Geólogo",
    "213410": "Geólogo de engenharia",
    "213415": "Geofísico",
    "213425": "Hidrogeólogo",
}
H4A = (["214230", "214005"], "3-7")
H4B = (["214230", "214225", "214255"], "12+")


def build(year: str) -> tuple[pd.DataFrame, dict]:
    rules, _ = load_config()
    df = load(year)
    base, _ = apply_filters(df[df["cbo"].isin(OCCUPATIONS)].copy(), rules)
    base["band"] = [career_band(a, rules["idade_formatura"], rules["faixas"]) for a in base["age"]]
    base["pay"] = base["pay_mean"]
    return base, rules


def test(base: pd.DataFrame, codes: list[str], band: str, minimum: int, rng) -> tuple[str, list]:
    cells = {}
    for code in codes:
        values = base.loc[(base["cbo"] == code) & (base["band"] == band), "pay"].to_numpy()
        if len(values) < minimum:
            return f"sem amostra ({OCCUPATIONS[code]}: {len(values)})", []
        cells[code] = describe(values, rng)
    verdict, pairs = ordered_verdict({c: (cells[c].lo, cells[c].hi) for c in codes}, codes)
    rows = [
        [
            OCCUPATIONS[c],
            fmt(cells[c].n),
            money_k(cells[c].p50),
            f"{money_k(cells[c].lo)}–{money_k(cells[c].hi)}",
        ]
        for c in codes
    ]
    return verdict, rows


def main(year: str) -> None:
    base, rules = build(year)
    minimum = rules["celula_minima"]
    bands = [b["nome"] for b in rules["faixas"]]
    rng = np.random.default_rng(SEED)

    h4a, rows_a = test(base, *H4A, minimum, rng)
    h4b, rows_b = test(base, *H4B, minimum, rng)
    save_verdict("H4a", h4a)
    save_verdict("H4b", h4b)

    table, records = [], []
    for code, name in OCCUPATIONS.items():
        row = [f"{name} ({code})"]
        for band in bands:
            values = base.loc[(base["cbo"] == code) & (base["band"] == band), "pay"].to_numpy()
            if len(values) < minimum:
                row.append("—")
                continue
            c = describe(values, rng)
            row.append(f"{money_k(c.p50)} ({money_k(c.lo)}–{money_k(c.hi)}) · n={fmt(c.n)}")
            records.append(
                {
                    "cbo": code,
                    "ocupacao": name,
                    "faixa": band,
                    "n": c.n,
                    "p25": round(c.p25, 2),
                    "p50": round(c.p50, 2),
                    "p75": round(c.p75, 2),
                    "ic95_inf": round(c.lo, 2),
                    "ic95_sup": round(c.hi, 2),
                }
            )
        table.append(row)
    RESULTS.mkdir(exist_ok=True)
    pd.DataFrame(records).to_csv(RESULTS / f"e4_ocupacoes_{year}.csv", index=False)

    med = {(r["cbo"], r["faixa"]): r["p50"] for r in records}
    cells = pd.read_csv(RESULTS / f"e2_celulas_{year}.csv").set_index(["setor", "faixa"])["p50"]

    def gap(a: float, b: float) -> str:
        return f"{money_k(abs(a - b))} ({abs(a / b - 1):.0%})".replace(".", ",")

    comparisons = [
        [
            "Mineração − serviços de geologia e engenharia (geólogos, 3-7)",
            gap(cells[("mineracao", "3-7")], cells[("servicos_tecnicos", "3-7")]),
        ],
        [
            "Geotecnia − ambiental (engenheiros, 3-7)",
            gap(med[("214230", "3-7")], med[("214005", "3-7")]),
        ],
        [
            "Mineração − serviços de geologia e engenharia (geólogos, 12+)",
            gap(cells[("mineracao", "12+")], cells[("servicos_tecnicos", "12+")]),
        ],
        [
            "Geotecnia − ferrovias (engenheiros, 12+)",
            gap(med[("214230", "12+")], med[("214225", "12+")]),
        ],
        [
            "Geotecnia − rodovias (engenheiros, 12+)",
            gap(med[("214230", "12+")], med[("214255", "12+")]),
        ],
    ]

    head = ["ocupação", "n", "mediana", "intervalo de 95%"]
    text = "\n".join(
        [
            f"# E4 — subárea e especialidade, RAIS {year}",
            "",
            f"Gerado por `uv run python -m salarios.subareas {year}`. Mesmas regras de qualidade da E1",
            "aplicadas a cada ocupação; o setor do empregador não entra aqui. Testes da emenda 3 de",
            "`docs/hipoteses.md`.",
            "",
            "## H4a: geotecnia > ambiental, faixa de 3 a 7 anos",
            f"**Veredito: {h4a}.**",
            "",
            md_table(head, rows_a) if rows_a else "",
            "",
            "## H4b: geotecnia > ferrovias e > rodovias, faixa de 12 anos ou mais",
            f"**Veredito: {h4b}.**",
            "",
            md_table(head, rows_b) if rows_b else "",
            "",
            "## A subárea pesa tanto quanto o setor?",
            "Leitura sem teste: o tamanho da diferença entre especialidades, ao lado da diferença entre",
            "dois setores vizinhos na H1.",
            "",
            md_table(["diferença entre medianas", "valor"], comparisons),
            "",
            "## Todas as ocupações por faixa",
            "Mediana (intervalo de 95%) e vínculos. Em branco: menos de 30 vínculos.",
            "",
            md_table(["ocupação", *bands], table),
            "",
            "## Limites",
            "- Barragens de rejeito não têm CBO própria. O engenheiro de geotecnia de uma mineradora e o de",
            "  uma empresa de fundações caem no mesmo código.",
            "- A CBO é a declarada pelo empregador. Geólogos registrados como engenheiro aparecem aqui como",
            "  engenheiros, e o contrário também.",
            "- A base de vagas tem 154 vagas de geociências e só 4 com salário: função (campo,",
            "  modelagem, dados, regulatório) não tem evidência salarial neste estudo.",
            "",
        ]
    )
    (DOCS / f"e4_{year}.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
