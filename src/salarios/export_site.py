"""Junta os resultados num JSON para a página do site.

Uso: uv run python -m salarios.export_site <destino.json>

O destino usual é content/dados/salarios-geociencias.json, no repositório do site.

O site não recalcula nada: lê este arquivo. Os números saem de resultados/, gerados pelos módulos de
cada etapa, e o JSON leva o commit de origem para conferência.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from salarios.analyze import RESULTS
from salarios.prepare import ROOT, load_config


def records(name: str) -> list[dict]:
    path = RESULTS / name
    if not path.exists():
        return []
    df = pd.read_csv(path, dtype={"cbo": str})
    return df.astype(object).where(df.notna(), None).to_dict(orient="records")


def main(dest: str) -> None:
    _, sectors = load_config()
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    data = {
        "origem": {
            "repositorio": "salarios-geociencias",
            "commit": commit,
            "fonte": "RAIS/MTE, microdados públicos de vínculos (PDET)",
        },
        "setores": sectors["nomes"],
        "vereditos": json.loads((RESULTS / "vereditos.json").read_text(encoding="utf-8")),
        "celulas": records("e2_celulas_2025.csv"),
        "curvas": records("e2_curvas_2025.csv"),
        "ocupacoes": records("e4_ocupacoes_2025.csv"),
        "serie": records("e3_serie.csv"),
    }
    out = Path(dest)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False, default=str)
    out.write_text(text + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(text):,} caracteres, commit {commit}")


if __name__ == "__main__":
    main(sys.argv[1])
