"""E3: série de 2010 a 2025 — empregos e remuneração real por setor, contra Brent e minério (H3).

Uso: uv run python -m salarios.series_report 2010 2025

Lê os recortes de cada ano (data/interim/rais_<ano>_recorte.csv), aplica as mesmas regras da E1 com o
salário mínimo de cada ano, deflaciona pelo IPCA e testa a H3 como descrita na emenda 2 de
docs/hipoteses.md. Grava resultados/e3_serie.csv, docs/e3_serie.md e docs/figuras/serie.svg.
"""

from __future__ import annotations

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from salarios.analyze import FIGURES, RESULTS, money_k, save_verdict  # noqa: E402
from salarios.collect import RAW  # noqa: E402
from salarios.prepare import (  # noqa: E402
    DOCS,
    INTERIM,
    apply_filters,
    assign_sector,
    career_band,
    fmt,
    load_config,
    md_table,
)

# Salário mínimo nacional vigente em dezembro de cada ano (R$).
MINIMUM_WAGE = {
    2010: 510,
    2011: 545,
    2012: 622,
    2013: 678,
    2014: 724,
    2015: 788,
    2016: 880,
    2017: 937,
    2018: 954,
    2019: 998,
    2020: 1045,
    2021: 1100,
    2022: 1212,
    2023: 1320,
    2024: 1412,
    2025: 1518,
}

# O nome das colunas mudou ao longo dos anos. Para cada campo, os nomes possíveis, do mais novo ao
# mais antigo. A comparação ignora maiúsculas e acentos mal decodificados.
FIELDS = {
    "cbo": ["CBO 2002 Ocupação - Código", "CBO Ocupação 2002"],
    "cnae": ["CNAE 2.0 Subclasse - Codigo", "CNAE 2.0 Subclasse - Código", "CNAE 2.0 Subclasse"],
    "legal_nature": ["Natureza Jurídica - Código", "Natureza Jurídica"],
    "active_dec31": ["Ind Vínculo Ativo 31/12 - Código", "Vínculo Ativo 31/12"],
    "contract_type": ["Tipo Vínculo - Código", "Tipo Vínculo"],
    "hours": ["Qtd Hora Contr"],
    "tenure_months": ["Tempo Emprego"],
    "age": ["Idade"],
    "pay_mean": ["Vl Rem Média Nom", "Vl Remun Média Nom"],
    "sex": ["Sexo - Código", "Sexo Trabalhador"],
}
NUMERIC = ["hours", "tenure_months", "age", "pay_mean"]
H3_SECTORS = ["petroleo", "mineracao", "servicos_tecnicos"]


def normalize(header: list[str]) -> dict[str, str]:
    """Mapeia as colunas de um ano para os nomes internos."""
    found = {}
    for field, candidates in FIELDS.items():
        for name in candidates:
            if name in header:
                found[name] = field
                break
        else:
            raise KeyError(f"campo {field} não encontrado; colunas: {header}")
    return found


def to_number(series: pd.Series) -> pd.Series:
    """Anos antigos usam vírgula decimal e zeros à esquerda ("0000012000,50")."""
    text = series.astype(str).str.strip()
    if text.str.contains(",", regex=False).any():
        text = text.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(text, errors="coerce")


def load_year(year: int) -> pd.DataFrame:
    path = INTERIM / f"rais_{year}_recorte.csv"
    header = pd.read_csv(path, sep=";", nrows=0).columns.tolist()
    mapping = normalize(header)
    df = pd.read_csv(path, sep=";", dtype=str, usecols=list(mapping)).rename(columns=mapping)
    for column in df.columns:
        df[column] = df[column].str.strip()
    for column in NUMERIC:
        df[column] = to_number(df[column])
    df["cnae"] = df["cnae"].str.zfill(7)
    df["year"] = year
    return df


def ipca_annual() -> pd.Series:
    """Média anual do número-índice do IPCA."""
    rows = json.loads((RAW / "externos" / "ipca_1737.json").read_text(encoding="utf-8"))[1:]
    s = pd.Series({r["D3C"]: float(r["V"]) for r in rows if r["V"] not in ("...", "-")})
    years = s.index.str[:4].astype(int)
    return s.groupby(years).mean()


def commodities() -> pd.DataFrame:
    raw = pd.read_excel(
        RAW / "externos" / "CMO-Historical-Data-Annual.xlsx",
        sheet_name="Annual Prices (Nominal)",
        header=None,
    )
    names = raw.iloc[6].tolist()
    data = raw.iloc[8:].copy()
    data.columns = ["year", *names[1:]]
    data = data[pd.to_numeric(data["year"], errors="coerce").notna()]
    data["year"] = data["year"].astype(int)
    out = data.set_index("year")[["Crude oil, Brent", "Iron ore, cfr spot"]]
    out.columns = ["brent", "iron_ore"]
    return out.apply(pd.to_numeric, errors="coerce")


def prepare_year(df: pd.DataFrame, year: int, rules: dict, sectors: dict) -> pd.DataFrame:
    year_rules = {**rules, "salario_minimo": MINIMUM_WAGE[year], "remuneracao": "Vl Rem Média Nom"}
    base = df[df["cbo"].isin(rules["cbo_principal"])].copy()
    base["pay_dec"] = np.nan
    base, _ = apply_filters(base, year_rules)
    base["sector"] = [
        assign_sector(c, n, sectors["regras"])
        for c, n in zip(base["cnae"], base["legal_nature"], strict=True)
    ]
    base["band"] = [career_band(a, rules["idade_formatura"], rules["faixas"]) for a in base["age"]]
    return base


def pearson_ci(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Correlação de Pearson com intervalo de 95% pela transformação de Fisher."""
    r = float(np.corrcoef(x, y)[0, 1])
    z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
    return r, float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))


def h3(series: pd.DataFrame, prices: pd.DataFrame) -> tuple[str, list[list[str]], list[list[str]]]:
    counts = series.pivot(index="year", columns="sector", values="n")
    dlog = np.log(counts[H3_SECTORS]).diff().dropna()
    volatility = dlog.std()
    vol_rows = [[s, f"{volatility[s]:.3f}".replace(".", ",")] for s in H3_SECTORS]
    part1 = volatility.idxmax() == "petroleo"

    price_dlog = np.log(prices).diff()
    corr_rows = []
    best = {}
    for sector, price in [("petroleo", "brent"), ("mineracao", "iron_ore")]:
        for lag in (0, 1):
            p = price_dlog[price].shift(lag).reindex(dlog.index)
            ok = p.notna()
            r, lo, hi = pearson_ci(dlog.loc[ok, sector].to_numpy(), p[ok].to_numpy())
            corr_rows.append(
                [
                    sector,
                    price,
                    str(lag),
                    str(int(ok.sum())),
                    f"{r:.2f}".replace(".", ","),
                    f"{lo:.2f} a {hi:.2f}".replace(".", ","),
                ]
            )
            if sector == "petroleo" and (sector not in best or r > best[sector][0]):
                best[sector] = (r, lo, hi)
    part2 = best["petroleo"][1] > 0
    if part1 and part2:
        verdict = "confirmada (como indício: 15 variações anuais)"
    elif part1 or part2:
        # A emenda 2 exige as duas partes; com uma só, a hipótese não se confirma.
        verdict = (
            "não confirmada: só uma das duas partes vale ("
            + (
                "petróleo é o mais instável, mas não acompanha o Brent"
                if part1
                else "petróleo acompanha o Brent com um ano de defasagem, mas não é o setor mais instável"
            )
            + ")"
        )
    else:
        verdict = "rejeitada"
    return verdict, vol_rows, corr_rows


def figure(series: pd.DataFrame, prices: pd.DataFrame, names: dict) -> None:
    colors = {
        "petroleo": "#1f4e79",
        "mineracao": "#b5651d",
        "servicos_tecnicos": "#3a7d44",
        "publico": "#7f7f7f",
    }
    fig, (top, mid, bottom) = plt.subplots(3, 1, figsize=(8, 9), sharex=True)
    for s, color in colors.items():
        sub = series[series["sector"] == s]
        top.plot(sub["year"], sub["n"], marker="o", color=color, label=names[s], linewidth=2)
        mid.plot(sub["year"], sub["median_real"] / 1000, marker="o", color=color, linewidth=2)
    top.set_ylabel("vínculos")
    top.legend(frameon=False, fontsize=8, ncols=2)
    top.set_title("Geólogos e geofísicos por setor, RAIS 2010–2025", loc="left")
    mid.set_ylabel("mediana real (R$ mil de 2025)")
    years = series["year"].unique()
    p = prices.reindex(years)
    bottom.plot(years, p["brent"], color="#1f4e79", marker="s", label="Brent (US$/barril)")
    bottom.plot(years, p["iron_ore"], color="#b5651d", marker="s", label="Minério de ferro (US$/t)")
    bottom.set_ylabel("preço médio anual")
    bottom.legend(frameon=False, fontsize=8)
    for ax in (top, mid, bottom):
        ax.grid(axis="y", alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.01,
        0.005,
        "Fonte: RAIS/MTE (microdados públicos), IPCA/IBGE, Banco Mundial (Pink "
        "Sheet). Mesmas regras de qualidade em todos os anos.",
        fontsize=7,
        color="#555",
    )
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "serie.svg")
    fig.savefig(FIGURES / "serie.png", dpi=150)
    plt.close(fig)


def main(first: int, last: int) -> None:
    rules, sectors = load_config()
    names = sectors["nomes"]
    ipca = ipca_annual()
    prices = commodities()
    rows, funnel, mixed = [], [], []
    for year in range(first, last + 1):
        base = prepare_year(load_year(year), year, rules, sectors)
        factor = ipca[last] / ipca[year]
        funnel.append([str(year), fmt(len(base))])
        # Composição da faixa de 3 a 7 anos em petróleo: economia mista (2038) é a Petrobras.
        oil = base[(base["sector"] == "petroleo") & (base["band"] == "3-7")]
        is_mixed = oil["legal_nature"] == "2038"
        mixed.append(
            [
                str(year),
                f"{fmt(int(is_mixed.sum()))} de {fmt(len(oil))}",
                money_k(oil.loc[is_mixed, "pay_mean"].median() * factor)
                if is_mixed.sum() >= 30
                else "—",
                money_k(oil.loc[~is_mixed, "pay_mean"].median() * factor)
                if (~is_mixed).sum() >= 30
                else "—",
            ]
        )
        for sector, group in base.groupby("sector"):
            mid = group.loc[group["band"] == "3-7", "pay_mean"]
            rows.append(
                {
                    "year": year,
                    "sector": sector,
                    "n": len(group),
                    "median_real": group["pay_mean"].median() * factor,
                    "median_real_3_7": mid.median() * factor if len(mid) >= 30 else np.nan,
                    "n_3_7": len(mid),
                }
            )
    series = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    series.round(2).to_csv(RESULTS / "e3_serie.csv", index=False)
    verdict, vol_rows, corr_rows = h3(series, prices)
    save_verdict("H3", verdict)
    figure(series, prices, names)

    counts = series.pivot(index="year", columns="sector", values="n").fillna(0).astype(int)
    real = series.pivot(index="year", columns="sector", values="median_real")
    order = [s for s in names if s in counts.columns]
    count_rows = [[str(y), *(fmt(int(counts.loc[y, s])) for s in order)] for y in counts.index]
    real_rows = [
        [str(y), *(money_k(real.loc[y, s]) if pd.notna(real.loc[y, s]) else "—" for s in order)]
        for y in real.index
    ]
    early = series.pivot(index="year", columns="sector", values="median_real_3_7")
    early_n = series.pivot(index="year", columns="sector", values="n_3_7").fillna(0).astype(int)
    early_rows = [
        [
            str(y),
            *(
                f"{money_k(early.loc[y, s])} (n={fmt(int(early_n.loc[y, s]))})"
                if pd.notna(early.loc[y, s])
                else f"— (n={fmt(int(early_n.loc[y, s]))})"
                for s in H3_SECTORS
            ),
        ]
        for y in early.index
    ]
    label = {s: names[s] for s in names} | {"brent": "Brent", "iron_ore": "minério de ferro"}
    corr_rows = [[label[a], label[b], *rest] for a, b, *rest in corr_rows]
    vol_rows = [[label[a], v] for a, v in vol_rows]

    text = "\n".join(
        [
            f"# E3 — série de {first} a {last}: emprego, remuneração real e ciclo (H3)",
            "",
            f"Gerado por `uv run python -m salarios.series_report {first} {last}`. Mesmas regras da E1 em",
            "todos os anos, com o salário mínimo de cada ano. Valores reais em reais de "
            f"{last}, pela média anual do IPCA.",
            "",
            "## H3: petróleo é o setor mais instável e acompanha o Brent",
            f"**Veredito: {verdict}.**",
            "",
            "Instabilidade: desvio padrão da variação anual do logaritmo dos vínculos.",
            "",
            md_table(["setor", "instabilidade"], vol_rows),
            "",
            "Correlação entre a variação anual dos vínculos e a do preço (defasagem em anos: o preço do",
            "ano anterior contra o emprego do ano).",
            "",
            md_table(["setor", "preço", "defasagem", "anos", "r", "intervalo de 95%"], corr_rows),
            "",
            "## Vínculos por setor e ano",
            md_table(["ano", *(names[s] for s in order)], count_rows),
            "",
            f"## Mediana real da remuneração, todas as faixas (R$ de {last})",
            "A mediana de todas as faixas mistura a mudança de salário com a mudança de idade do setor.",
            "",
            md_table(["ano", *(names[s] for s in order)], real_rows),
            "",
            "## Faixa de 3 a 7 anos ao longo do tempo (leitura sem teste)",
            f"Mediana real (R$ de {last}) e vínculos da faixa da H1, em cada ano. Não foi registrada",
            "como hipótese; é descritiva. Em branco: menos de 30 vínculos.",
            "",
            md_table(["ano", *(names[s] for s in H3_SECTORS)], early_rows),
            "",
            "Quem está nessa faixa em petróleo, por tipo de empresa (economia mista é a Petrobras),",
            f"com a mediana real em R$ de {last}:",
            "",
            md_table(
                ["ano", "economia mista", "mediana na economia mista", "mediana nas demais"], mixed
            ),
            "",
            "## Vínculos na base final por ano",
            md_table(["ano", "vínculos"], funnel),
            "",
            "![Série](figuras/serie.svg)",
            "",
        ]
    )
    (DOCS / "e3_serie.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
