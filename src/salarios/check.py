"""Conferência da E0: o que o recorte extraído contém, antes de qualquer análise de salário.

Uso: uv run python -m salarios.check 2025

Conta vínculos por código CBO, por vínculo ativo em 31/12, por tipo de vínculo e por UF, e confere
que o total de linhas lidas bate com a soma por arquivo. Não calcula nenhuma estatística de
remuneração por setor: isso fica para depois da E1, como manda o registro das hipóteses.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INTERIM = ROOT / "data" / "interim"
DOCS = ROOT / "docs"

COLUMNS = {
    "CBO 2002 Ocupação - Código": "cbo",
    "Ind Vínculo Ativo 31/12 - Código": "active_dec31",
    "Tipo Vínculo - Código": "contract_type",
    "Município Trab - Código": "work_municipality",
    "Município - Código": "municipality",
    "CNAE 2.0 Classe - Código": "cnae_class",
}


def load(year: str) -> pd.DataFrame:
    path = INTERIM / f"rais_{year}_recorte.csv"
    df = pd.read_csv(path, sep=";", dtype=str, usecols=[*COLUMNS, "arquivo_origem"])
    return df.rename(columns=COLUMNS)


def table(series: pd.Series, name: str) -> str:
    counts = series.value_counts().sort_index()
    lines = [f"| {name} | vínculos |", "|---|---:|"]
    lines += [f"| {key} | {value:,} |".replace(",", ".") for key, value in counts.items()]
    return "\n".join(lines)


def main(year: str) -> None:
    df = load(year)
    tally = pd.read_csv(INTERIM / f"rais_{year}_contagem.csv")
    read = int(tally.loc[tally["medida"] == "linhas", "n"].sum())
    kept = int(tally.loc[tally["medida"].str.startswith("cbo_"), "n"].sum())
    if kept != len(df):
        raise SystemExit(f"contagem ({kept}) diferente das linhas do recorte ({len(df)})")

    df["family"] = df["cbo"].str[:4]
    df["uf"] = df["municipality"].str[:2]
    geo = df[df["family"] == "2134"]

    report = [
        f"# Conferência da RAIS {year} (E0)",
        "",
        "Gerado por `uv run python -m salarios.check " + year + "`. Só contagens: nenhuma",
        "remuneração por setor é calculada antes da E1.",
        "",
        f"- Vínculos lidos nos arquivos de vínculos: **{read:,}**".replace(",", "."),
        f"- No recorte (famílias de `config/recorte.yaml`): **{kept:,}**".replace(",", "."),
        f"- Família 2134: **{len(geo):,}**".replace(",", "."),
        "",
        "## Por família",
        table(df["family"], "família CBO"),
        "",
        "## Família 2134 por código",
        table(geo["cbo"], "CBO"),
        "",
        "## Família 2134: vínculo ativo em 31/12 (1 = sim)",
        table(geo["active_dec31"], "ativo"),
        "",
        "## Família 2134 por tipo de vínculo",
        table(geo["contract_type"], "tipo"),
        "",
        "## Família 2134 por UF (código IBGE)",
        table(geo["uf"], "UF"),
        "",
    ]
    out = DOCS / f"conferencia_{year}.md"
    out.write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
