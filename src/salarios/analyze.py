"""E2: remuneração por setor e faixa de carreira, com intervalos por bootstrap, e o veredito da H1 e da H2.

Uso: uv run python -m salarios.analyze 2025

Lê data/interim/rais_<ano>_base.csv (saída da E1) e grava:
- resultados/e2_celulas_<ano>.csv: n, quartis e intervalo da mediana de cada setor e faixa;
- docs/e2_<ano>.md: tabelas, vereditos e testes de sensibilidade;
- docs/figuras/curvas_<ano>.svg: mediana por idade em cada setor.

As regras de decisão são as de docs/hipoteses.md (com as emendas 1 e 2). Nada aqui escolhe regra
olhando resultado: os parâmetros vêm de config/regras.yaml, fechado no commit da E1.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from itertools import combinations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from salarios.prepare import DOCS, ROOT, fmt, load, load_config, md_table, prepare  # noqa: E402

SEED = 20251124
N_BOOT = 10_000
H1_ORDER = ["petroleo", "mineracao", "servicos_tecnicos"]
H1_BAND = "3-7"
H2_TOP, H2_BASE = "12+", "3-7"
RESULTS = ROOT / "resultados"
FIGURES = DOCS / "figuras"


@dataclass
class Cell:
    n: int
    p25: float
    p50: float
    p75: float
    lo: float
    hi: float
    boot: np.ndarray  # medianas reamostradas, para razões entre faixas


def bootstrap_median(
    values: np.ndarray, rng: np.random.Generator, n_boot: int = N_BOOT
) -> np.ndarray:
    """Medianas de n_boot reamostras com reposição, do mesmo tamanho da amostra."""
    values = np.asarray(values, dtype=float)
    out = np.empty(n_boot)
    # Em blocos, para não montar uma matriz de 10 mil × n de uma vez com n grande.
    step = max(1, 2_000_000 // max(len(values), 1))
    for start in range(0, n_boot, step):
        size = min(step, n_boot - start)
        idx = rng.integers(0, len(values), size=(size, len(values)))
        out[start : start + size] = np.median(values[idx], axis=1)
    return out


def describe(values: np.ndarray, rng: np.random.Generator) -> Cell:
    boot = bootstrap_median(values, rng)
    p25, p50, p75 = np.percentile(values, [25, 50, 75])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return Cell(len(values), p25, p50, p75, lo, hi, boot)


def overlap(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def ordered_verdict(
    intervals: dict[str, tuple[float, float]], order: list[str]
) -> tuple[str, list[tuple[str, str, str]]]:
    """Regra das hipóteses: pares com intervalos sobrepostos empatam; a ordem prevista se confirma se
    vale em todos os pares que não empataram, e se rejeita se algum par não empatado vier invertido.

    Devolve o veredito geral e, para cada par (a antes de b na ordem prevista), "a > b", "a < b" ou
    "empate"."""
    pairs = []
    for a, b in combinations(order, 2):
        ia, ib = intervals[a], intervals[b]
        if overlap(ia, ib):
            result = "empate"
        elif ia[0] > ib[1]:
            result = "a > b"
        else:
            result = "a < b"
        pairs.append((a, b, result))
    results = [r for _, _, r in pairs]
    if "a < b" in results:
        verdict = "rejeitada"
    elif all(r == "empate" for r in results):
        verdict = "inconclusiva (tudo empatado)"
    elif "empate" in results:
        verdict = "confirmada em parte (ordem certa nos pares que não empataram)"
    else:
        verdict = "confirmada"
    return verdict, pairs


def cells_table(
    base: pd.DataFrame, bands: list[str], minimum: int, seed: int = SEED
) -> dict[tuple[str, str], Cell]:
    rng = np.random.default_rng(seed)
    cells = {}
    for (sector, band), group in base.groupby(["sector", "band"]):
        if len(group) >= minimum:
            cells[(sector, band)] = describe(group["pay"].to_numpy(), rng)
    return cells


def money(x: float) -> str:
    return "R$ " + f"{x:,.0f}".replace(",", ".")


def money_k(x: float) -> str:
    return f"{x / 1000:,.1f}".replace(".", ",") + " mil"


def h1_section(cells: dict, names: dict, label: str) -> tuple[str, str]:
    present = [s for s in H1_ORDER if (s, H1_BAND) in cells]
    if len(present) < len(H1_ORDER):
        return "sem amostra", f"{label}: algum setor da H1 ficou abaixo do mínimo."
    intervals = {s: (cells[(s, H1_BAND)].lo, cells[(s, H1_BAND)].hi) for s in H1_ORDER}
    verdict, pairs = ordered_verdict(intervals, H1_ORDER)
    rows = []
    for a, b, r in pairs:
        text = {
            "a > b": f"{names[a]} > {names[b]}",
            "a < b": f"{names[a]} < {names[b]} (invertido)",
            "empate": "empate",
        }[r]
        rows.append([f"{names[a]} × {names[b]}", text])
    return verdict, md_table(["par", "resultado"], rows)


def h2_ratios(cells: dict) -> dict[str, tuple[float, float, float]]:
    out = {}
    for s in H1_ORDER:
        top, base = cells.get((s, H2_TOP)), cells.get((s, H2_BASE))
        if top is None or base is None:
            continue
        ratio = top.boot / base.boot
        out[s] = (top.p50 / base.p50, *np.percentile(ratio, [2.5, 97.5]))
    return out


def h2_verdict(ratios: dict) -> str:
    if set(ratios) != set(H1_ORDER):
        return "sem amostra"
    p = ratios["petroleo"]
    others = [ratios[s] for s in H1_ORDER[1:]]
    if any(p[2] < o[1] for o in others):
        return "rejeitada"
    if all(p[1] > o[2] for o in others):
        return "confirmada"
    return "inconclusiva (intervalos sobrepostos)"


def age_curves(base: pd.DataFrame, names: dict, year: str, minimum: int) -> None:
    rng = np.random.default_rng(SEED)
    edges = list(range(23, 68, 5))  # 23-27, 28-32, ..., 63-67
    labels = [f"{a}–{a + 4}" for a in edges[:-1]]
    centers = [a + 2 for a in edges[:-1]]
    sectors = ["petroleo", "mineracao", "servicos_tecnicos", "publico"]
    colors = {
        "petroleo": "#1f4e79",
        "mineracao": "#b5651d",
        "servicos_tecnicos": "#3a7d44",
        "publico": "#7f7f7f",
    }
    fig, ax = plt.subplots(figsize=(8, 4.8))
    records = []
    for s in sectors:
        sub = base[base["sector"] == s]
        xs, ys, los, his = [], [], [], []
        for c, lo_age in zip(centers, edges[:-1], strict=True):
            v = sub.loc[sub["age"].between(lo_age, lo_age + 4), "pay"].to_numpy()
            if len(v) < minimum:
                continue
            boot = bootstrap_median(v, rng, 2_000)
            xs.append(c)
            ys.append(np.median(v) / 1000)
            lo, hi = np.percentile(boot, [2.5, 97.5]) / 1000
            los.append(lo)
            his.append(hi)
            records.append(
                {
                    "setor": s,
                    "idade": labels[centers.index(c)],
                    "n": len(v),
                    "p50": round(float(np.median(v)), 2),
                    "ic95_inf": round(float(lo * 1000), 2),
                    "ic95_sup": round(float(hi * 1000), 2),
                }
            )
        ax.plot(xs, ys, marker="o", color=colors[s], label=names[s], linewidth=2)
        ax.fill_between(xs, los, his, color=colors[s], alpha=0.15, linewidth=0)
    ax.set_xticks(centers, labels)
    ax.set_xlabel("idade")
    ax.set_ylabel("remuneração média mensal, mediana (R$ mil)")
    ax.set_title(f"Geólogos e geofísicos por setor, RAIS {year}", loc="left")
    ax.grid(axis="y", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.text(
        0.01,
        0.01,
        f"Faixa sombreada: intervalo de 95% da mediana. Grupos com menos de "
        f"{minimum} vínculos omitidos. Fonte: RAIS/MTE, microdados públicos.",
        fontsize=7,
        color="#555",
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"curvas_{year}.svg")
    fig.savefig(FIGURES / f"curvas_{year}.png", dpi=150)
    plt.close(fig)
    RESULTS.mkdir(exist_ok=True)
    pd.DataFrame(records).to_csv(RESULTS / f"e2_curvas_{year}.csv", index=False)


def save_verdict(key: str, text: str) -> None:
    """Guarda o veredito de uma hipótese em resultados/vereditos.json, para o relatório e o site."""
    path = RESULTS / "vereditos.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data[key] = text
    RESULTS.mkdir(exist_ok=True)
    text_out = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path.write_text(text_out, encoding="utf-8", newline="\n")


def sensitivity(
    df: pd.DataFrame, rules: dict, sectors: dict, base: pd.DataFrame
) -> list[list[str]]:
    """Refaz o teste da H1 trocando uma escolha de cada vez."""
    names = sectors["nomes"]
    minimum = rules["celula_minima"]
    bands = [b["nome"] for b in rules["faixas"]]
    variants = []
    dec = base.copy()
    dec = dec[dec["pay_dec"] > 0]  # 79 servidores sem valor de dezembro na RAIS pública
    dec["pay"] = dec["pay_dec"]
    variants.append(("remuneração de dezembro (sem os 79 vazios)", dec))
    ocean, _ = prepare(df, rules, sectors, rules["cbo_principal"] + rules["cbo_sensibilidade"])
    variants.append(("com oceanógrafo", ocean))
    geo = base[base["cbo"] == "213405"]
    variants.append(("só geólogo (213405)", geo))
    shifted = base.copy()
    shifted["band"] = [_band(a, 25, rules["faixas"]) for a in shifted["age"]]
    variants.append(("formatura aos 25 anos", shifted))
    rows = []
    for label, data in variants:
        cells = cells_table(data, bands, minimum)
        verdict, _ = h1_section(cells, names, label)
        medians = " · ".join(
            f"{money_k(cells[(s, H1_BAND)].p50)}" if (s, H1_BAND) in cells else "—"
            for s in H1_ORDER
        )
        rows.append([label, medians, verdict])
    return rows


def _band(age: float, graduation: int, bands: list[dict]) -> str | None:
    from salarios.prepare import career_band

    return career_band(age, graduation, bands)


def main(year: str) -> None:
    rules, sectors = load_config()
    names = sectors["nomes"]
    bands = [b["nome"] for b in rules["faixas"]]
    minimum = rules["celula_minima"]
    df = load(year)
    base, _ = prepare(df, rules, sectors, rules["cbo_principal"])
    cells = cells_table(base, bands, minimum)

    RESULTS.mkdir(exist_ok=True)
    records = [
        {
            "setor": s,
            "faixa": b,
            "n": c.n,
            "p25": round(c.p25, 2),
            "p50": round(c.p50, 2),
            "p75": round(c.p75, 2),
            "ic95_inf": round(c.lo, 2),
            "ic95_sup": round(c.hi, 2),
        }
        for (s, b), c in sorted(cells.items())
    ]
    pd.DataFrame(records).to_csv(RESULTS / f"e2_celulas_{year}.csv", index=False)

    order = [s for s in names if any((s, b) in cells for b in bands)]
    rows = []
    for s in order:
        row = [names[s]]
        for b in bands:
            c = cells.get((s, b))
            row.append(
                f"{money_k(c.p50)} ({money_k(c.lo)}–{money_k(c.hi)}) · n={fmt(c.n)}" if c else "—"
            )
        rows.append(row)

    quart_rows = []
    for s in order:
        for b in bands:
            c = cells.get((s, b))
            if c:
                quart_rows.append(
                    [
                        names[s],
                        b,
                        fmt(c.n),
                        money(c.p25),
                        money(c.p50),
                        money(c.p75),
                        f"{c.p75 / c.p25:.2f}".replace(".", ","),
                    ]
                )

    verdict, pair_table = h1_section(cells, names, "principal")
    ratios = h2_ratios(cells)
    h2 = h2_verdict(ratios)
    save_verdict("H1", verdict)
    save_verdict("H2", h2)
    ratio_rows = [
        [names[s], f"{r:.2f}".replace(".", ","), f"{lo:.2f}–{hi:.2f}".replace(".", ",")]
        for s, (r, lo, hi) in ratios.items()
    ]

    overall = describe(base["pay"].to_numpy(), np.random.default_rng(SEED))
    sens_rows = sensitivity(df, rules, sectors, base)
    age_curves(base, names, year, minimum)

    descriptive = []
    for b in ["7-12", "12+"]:
        present = [s for s in names if (s, b) in cells]
        ranked = sorted(present, key=lambda s: -cells[(s, b)].p50)
        descriptive.append(
            f"- **{b} anos:** "
            + " > ".join(f"{names[s]} ({money_k(cells[(s, b)].p50)})" for s in ranked)
        )

    text = "\n".join(
        [
            f"# E2 — remuneração por setor e carreira, RAIS {year}",
            "",
            f"Gerado por `uv run python -m salarios.analyze {year}`. Medida: remuneração média mensal",
            "nominal do vínculo (total do ano dividido pelos meses trabalhados), com adicionais. Bootstrap",
            f"de {fmt(N_BOOT)} reamostras, semente {SEED}. Regras de decisão em `docs/hipoteses.md`.",
            "",
            f"Base inteira: {fmt(overall.n)} vínculos, mediana {money(overall.p50)} "
            f"(P25 {money(overall.p25)}, P75 {money(overall.p75)}).",
            "",
            "## Mediana por setor e faixa de carreira",
            f"Mediana (intervalo de 95%) e número de vínculos. Células com menos de {minimum} vínculos",
            "ficam em branco.",
            "",
            md_table(["setor", *bands], rows),
            "",
            "## H1: petróleo > mineração > serviços de geologia e engenharia, na faixa de 3 a 7 anos",
            f"**Veredito: {verdict}.**",
            "",
            pair_table,
            "",
            "Leitura descritiva das outras faixas (sem teste, emenda 1), da maior para a menor mediana:",
            "",
            *descriptive,
            "",
            "## H2: a remuneração cresce mais com a carreira em petróleo",
            f"Razão entre a mediana da faixa {H2_TOP} e a da faixa {H2_BASE}, com intervalo de 95%.",
            f"**Veredito: {h2}.**",
            "",
            md_table(["setor", "razão", "intervalo de 95%"], ratio_rows),
            "",
            "## Quartis e dispersão",
            "P75/P25 mede a desigualdade dentro da célula: 2,00 quer dizer que o quarto mais bem pago",
            "ganha ao menos o dobro do quarto menos pago.",
            "",
            md_table(["setor", "faixa", "n", "P25", "P50", "P75", "P75/P25"], quart_rows),
            "",
            "## Sensibilidade da H1",
            "Cada linha troca uma escolha da E1 e refaz o teste. Medianas de petróleo · mineração ·",
            "serviços na faixa de 3 a 7 anos.",
            "",
            md_table(["variação", "medianas", "veredito"], sens_rows),
            "",
            f"## Figura\n![Curvas de carreira](figuras/curvas_{year}.svg)",
            "",
        ]
    )
    (DOCS / f"e2_{year}.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
