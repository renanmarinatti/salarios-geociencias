"""Baixa as séries externas da H3 e registra no manifesto.

Uso: uv run python -m salarios.externos

- IPCA, número-índice mensal (IBGE, SIDRA, tabela 1737, variável 2266), para deflacionar.
- Preços anuais de commodities do Banco Mundial (Pink Sheet): Brent e minério de ferro.
"""

from __future__ import annotations

import urllib.request
from datetime import UTC, datetime

from salarios.collect import MANIFEST, RAW, read_manifest, sha256, write_manifest

SOURCES = {
    "externos/ipca_1737.json": "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all?formato=json",
    # O endereço muda a cada edição mensal; esta é a de setembro de 2026.
    "externos/CMO-Historical-Data-Annual.xlsx": "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Annual.xlsx",
}


def main() -> None:
    manifest = read_manifest()
    for key, url in SOURCES.items():
        target = RAW / key
        target.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=120) as response:
            target.write_bytes(response.read())
        manifest[key] = {
            "arquivo": key,
            "origem": url,
            "bytes": str(target.stat().st_size),
            "sha256": sha256(target),
            "baixado_em": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        print(f"  {key}: {target.stat().st_size:,} bytes")
    write_manifest(manifest)
    print(f"manifesto: {MANIFEST}")


if __name__ == "__main__":
    main()
