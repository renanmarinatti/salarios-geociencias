"""Baixa e extrai uma série de anos da RAIS, apagando os brutos de cada ano depois da extração.

Uso: uv run python -m salarios.series 2010 2024

Um ano tem de 1,5 a 3,8 GB comprimidos; quinze anos não cabem com folga no disco. Por isso cada
ano é baixado, filtrado em data/interim/ e apagado. O manifesto guarda o hash de cada arquivo, que
prova qual versão foi lida mesmo sem o arquivo em disco.

O servidor limita a velocidade por conexão, e o arquivo maior de cada ano (SP) sozinho levaria
mais de 15 minutos. Por isso os arquivos de até três anos entram numa fila única, baixada por oito
conexões, e cada ano é extraído assim que todos os seus arquivos chegam.
"""

from __future__ import annotations

import shutil
import sys
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import UTC, datetime

from salarios import collect, extract

WINDOW = 3  # anos em disco ao mesmo tempo


def year_jobs(year: str) -> list[tuple[str, str, int, object]]:
    ftp = collect.connect()
    try:
        directory = f"{collect.BASE}/{year}"
        files = collect.remote_files(ftp, directory)
    finally:
        ftp.quit()
    return [
        (directory, name, size, collect.RAW / year / name)
        for name, size in files.items()
        if name.endswith(".7z") and not collect.is_establishments(name)
    ]


def record(manifest: dict, job: tuple) -> None:
    directory, name, size, target = job
    key = target.relative_to(collect.RAW).as_posix()
    manifest[key] = {
        "arquivo": key,
        "origem": f"ftp://{collect.HOST}{directory}/{name}",
        "bytes": str(size),
        "sha256": collect.sha256(target),
        "baixado_em": manifest.get(key, {}).get("baixado_em")
        or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    collect.write_manifest(manifest)


def main(first: int, last: int) -> None:
    years = [
        str(y)
        for y in range(last, first - 1, -1)
        if not (extract.INTERIM / f"rais_{y}_recorte.csv").exists()
    ]
    manifest = collect.read_manifest()
    pending: dict[str, int] = {}  # ano -> arquivos que faltam
    futures = {}
    queue = list(years)
    with ThreadPoolExecutor(max_workers=collect.CONNECTIONS) as pool:
        while queue or futures:
            while queue and len(pending) < WINDOW:
                year = queue.pop(0)
                jobs = year_jobs(year)
                pending[year] = len(jobs)
                print(f"ano {year}: {len(jobs)} arquivos na fila", flush=True)
                for job in jobs:
                    futures[pool.submit(collect.fetch, job)] = year
            done, _ = wait(futures, return_when=FIRST_COMPLETED)
            for future in done:
                year = futures.pop(future)
                job = future.result()
                record(manifest, job)
                print(f"  concluído: {year}/{job[1]}", flush=True)
                pending[year] -= 1
                if pending[year] == 0:
                    # Extrai na thread principal; os downloads dos outros anos continuam.
                    del pending[year]
                    print(f"extraindo {year}", flush=True)
                    extract.main(year)
                    shutil.rmtree(collect.RAW / year)
                    print(f"ano {year} concluído; brutos apagados", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
