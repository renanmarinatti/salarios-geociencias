"""E1: aplica as regras de qualidade, o setor e a faixa de carreira ao recorte da RAIS.

Uso: uv run python -m salarios.prepare 2025

Lê data/interim/rais_<ano>_recorte.csv e as regras em config/, e grava:
- data/interim/rais_<ano>_base.csv: um vínculo por linha, com setor, faixa e remuneração;
- docs/e1_<ano>.md: o funil (quantos vínculos cada filtro tirou) e a contagem de vínculos por setor
  e faixa.

Não calcula nenhuma estatística de remuneração por setor. As regras precisam estar fechadas antes
disso, como manda o registro das hipóteses.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
INTERIM = ROOT / "data" / "interim"
CONFIG = ROOT / "config"
DOCS = ROOT / "docs"

COLUMNS = {
    "CBO 2002 Ocupação - Código": "cbo",
    "CNAE 2.0 Subclasse - Codigo": "cnae",
    "Natureza Jurídica - Código": "legal_nature",
    "Ind Vínculo Ativo 31/12 - Código": "active_dec31",
    "Tipo Vínculo - Código": "contract_type",
    "Qtd Hora Contr": "hours",
    "Tempo Emprego": "tenure_months",
    "Idade": "age",
    "Vl Rem Média Nom": "pay_mean",
    "Vl Rem Dezembro Nom": "pay_dec",
    "Escolaridade Após 2005 - Código": "education",
    "Sexo - Código": "sex",
    "Município - Código": "municipality",
    "Tamanho Estabelecimento - Código": "firm_size",
}
PAY_COLUMNS = {"Vl Rem Média Nom": "pay_mean", "Vl Rem Dezembro Nom": "pay_dec"}


def load_config() -> tuple[dict, dict]:
    rules = yaml.safe_load((CONFIG / "regras.yaml").read_text(encoding="utf-8"))
    sectors = yaml.safe_load((CONFIG / "setores.yaml").read_text(encoding="utf-8"))
    return rules, sectors


def assign_sector(cnae: str, legal_nature: str, rules: list[dict]) -> str:
    """Primeira regra que casa, olhando prefixos de CNAE e de natureza jurídica."""
    for rule in rules:
        cnae_ok = any(cnae.startswith(p) for p in rule.get("cnae", [""]))
        nature_ok = any(legal_nature.startswith(p) for p in rule.get("natureza", [""]))
        if cnae_ok and nature_ok:
            return rule["setor"]
    raise ValueError(f"nenhuma regra casou: CNAE {cnae}, natureza {legal_nature}")


def career_band(age: float, graduation_age: int, bands: list[dict]) -> str | None:
    years = max(age - graduation_age, 0)
    for band in bands:
        if band["min"] <= years < band["max"]:
            return band["nome"]
    return None


def load(year: str) -> pd.DataFrame:
    df = pd.read_csv(
        INTERIM / f"rais_{year}_recorte.csv", sep=";", dtype=str, usecols=list(COLUMNS)
    )
    df = df.rename(columns=COLUMNS)
    for column in ["hours", "tenure_months", "age", "pay_mean", "pay_dec"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["cnae"] = df["cnae"].str.strip().str.zfill(7)
    df["uf"] = df["municipality"].str[:2]
    return df


def apply_filters(df: pd.DataFrame, rules: dict) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Aplica os filtros em ordem e devolve o funil: (etapa, vínculos que sobraram)."""
    f = rules["filtros"]
    pay_floor = f["remuneracao_min_sm"] * rules["salario_minimo"]
    pay = PAY_COLUMNS[rules["remuneracao"]]
    steps = [
        (
            "ativo em 31/12",
            lambda d: d["active_dec31"] == "1" if f["ativo_31_12"] else d.index == d.index,
        ),
        (
            f"{f['tempo_emprego_min']} meses ou mais no vínculo",
            lambda d: d["tenure_months"] >= f["tempo_emprego_min"],
        ),
        (
            f"jornada de {f['horas_min']} a {f['horas_max']} h",
            lambda d: d["hours"].between(f["horas_min"], f["horas_max"]),
        ),
        ("CLT ou estatutário", lambda d: d["contract_type"].isin(f["tipos_vinculo"])),
        (f"remuneração de {f['remuneracao_min_sm']} SM ou mais", lambda d: d[pay] >= pay_floor),
    ]
    funnel = [("recorte principal", len(df))]
    for name, keep in steps:
        df = df[keep(df)]
        funnel.append((name, len(df)))
    return df, funnel


def prepare(
    df: pd.DataFrame, rules: dict, sectors: dict, cbo: list[str]
) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    base = df[df["cbo"].isin(cbo)].copy()
    base, funnel = apply_filters(base, rules)
    base["sector"] = [
        assign_sector(c, n, sectors["regras"])
        for c, n in zip(base["cnae"], base["legal_nature"], strict=True)
    ]
    base["band"] = [career_band(a, rules["idade_formatura"], rules["faixas"]) for a in base["age"]]
    base["pay"] = base[PAY_COLUMNS[rules["remuneracao"]]]
    return base, funnel


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(header) + " |",
        "|" + "|".join(["---"] + ["---:"] * (len(header) - 1)) + "|",
    ]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def fmt(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def report(
    year: str, base: pd.DataFrame, funnel: list, sens: list, rules: dict, sectors: dict
) -> str:
    names = sectors["nomes"]
    bands = [b["nome"] for b in rules["faixas"]]
    minimum = rules["celula_minima"]
    counts = base.pivot_table(
        index="sector", columns="band", values="pay", aggfunc="size", fill_value=0
    ).reindex(columns=bands, fill_value=0)
    order = [s for s in names if s in counts.index]
    rows = []
    for sector in order:
        cells = [fmt(int(n)) + ("" if n >= minimum else " *") for n in counts.loc[sector, bands]]
        rows.append([names[sector], *cells, fmt(int(counts.loc[sector].sum()))])
    total = [fmt(int(counts[b].sum())) for b in bands]
    rows.append(["**Total**", *total, f"**{fmt(len(base))}**"])

    by_code = base["cbo"].value_counts()
    return "\n".join(
        [
            f"# E1 — base de {year}: funil e células",
            "",
            f"Gerado por `uv run python -m salarios.prepare {year}`, com as regras de",
            "`config/regras.yaml` e `config/setores.yaml`. **Só contagens:** nenhuma remuneração por",
            "setor é calculada aqui.",
            "",
            "## Funil do recorte principal",
            md_table(["etapa", "vínculos"], [[name, fmt(n)] for name, n in funnel]),
            "",
            "Com o oceanógrafo (sensibilidade), a base final teria "
            + fmt(sens[-1][1])
            + " vínculos.",
            "",
            "## Vínculos por setor e faixa de carreira",
            f"Anos de carreira = idade − {rules['idade_formatura']}. Células com menos de {minimum}",
            "vínculos, marcadas com *, ficam fora do teste da H1.",
            "",
            md_table(["setor", *bands, "total"], rows),
            "",
            "## Base final por código CBO",
            md_table(["CBO", "vínculos"], [[code, fmt(int(n))] for code, n in by_code.items()]),
            "",
        ]
    )


def main(year: str) -> None:
    rules, sectors = load_config()
    df = load(year)
    base, funnel = prepare(df, rules, sectors, rules["cbo_principal"])
    _, sens = prepare(df, rules, sectors, rules["cbo_principal"] + rules["cbo_sensibilidade"])
    keep = [
        "cbo",
        "cnae",
        "legal_nature",
        "sector",
        "band",
        "age",
        "tenure_months",
        "hours",
        "contract_type",
        "education",
        "sex",
        "uf",
        "firm_size",
        "pay_mean",
        "pay_dec",
        "pay",
    ]
    base[keep].to_csv(INTERIM / f"rais_{year}_base.csv", sep=";", index=False)
    text = report(year, base, funnel, sens, rules, sectors)
    (DOCS / f"e1_{year}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
