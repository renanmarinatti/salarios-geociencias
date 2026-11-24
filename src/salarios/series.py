"""Baixa e extrai uma série de anos da RAIS, apagando os brutos de cada ano depois da extração.

Uso: uv run python -m salarios.series 2010 2024

Um ano tem de 1,5 a 3,8 GB comprimidos; quinze anos não cabem com folga no disco. Por isso cada
ano é baixado, filtrado em data/interim/ e apagado. O manifesto guarda o hash de cada arquivo, que
prova qual versão foi lida mesmo sem o arquivo em disco. O download de um ano corre enquanto o
anterior é extraído.
"""

from __future__ import annotations

import queue
import shutil
import sys
import threading

from salarios import collect, extract

DONE = object()


def downloader(years: list[str], ready: queue.Queue) -> None:
    for year in years:
        try:
            collect.main(year, with_establishments=False)
            ready.put(year)
        except Exception as error:  # noqa: BLE001 - o erro segue para a thread principal
            ready.put(error)
            return
    ready.put(DONE)


def main(first: int, last: int) -> None:
    years = [
        str(y)
        for y in range(last, first - 1, -1)
        if not (extract.INTERIM / f"rais_{y}_recorte.csv").exists()
    ]
    # No máximo um ano baixado à frente do que está sendo extraído.
    ready: queue.Queue = queue.Queue(maxsize=1)
    threading.Thread(target=downloader, args=(years, ready), daemon=True).start()
    while (item := ready.get()) is not DONE:
        if isinstance(item, Exception):
            raise item
        print(f"extraindo {item}", flush=True)
        extract.main(item)
        shutil.rmtree(collect.RAW / item)
        print(f"ano {item} concluído; brutos apagados", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
