"""Extrai dos arquivos brutos da RAIS só os vínculos das famílias CBO do recorte.

Uso: uv run python -m salarios.extract 2025

Cada arquivo regional tem milhões de linhas. Em vez de descompactar tudo em disco (dezenas de GB),
o 7z é lido em fluxo: cada pedaço descompactado é quebrado em linhas, e só as linhas do recorte são
guardadas. Saem dois arquivos em data/interim/:

- rais_<ano>_recorte.csv: os vínculos do recorte, com a coluna `arquivo_origem`;
- rais_<ano>_contagem.csv: quantas linhas cada arquivo tinha e quantas entraram no recorte,
  para conferir que nada se perdeu no caminho.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import py7zr
import yaml
from py7zr.io import Py7zIO, WriterFactory

from salarios.collect import is_establishments

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
CONFIG = ROOT / "config" / "recorte.yaml"

# Os microdados do PDET de 2025 vêm em latin-1, separados por vírgula, com aspas em alguns campos.
# Anos antigos usam ponto e vírgula; o separador é detectado no cabeçalho.
ENCODING = "latin-1"
SEP = ";"  # separador da saída


def is_cbo_column(name: str) -> bool:
    """A coluna da CBO 2002 muda de nome: "CBO Ocupação 2002" até 2017, "CBO 2002 Ocupação - Código"
    a partir de 2018."""
    return name.startswith("CBO") and "2002" in name


class LineFilter(Py7zIO):
    """Recebe pedaços descompactados e guarda só as linhas do recorte."""

    def __init__(
        self,
        source: str,
        families: tuple[str, ...],
        writer: csv.writer,
        counts: Counter,
        header_out: list[list[str]],
    ) -> None:
        self.source = source
        self.families = families
        self.writer = writer
        self.counts = counts
        self.header_out = header_out
        self.pending = b""
        self.header: list[str] | None = None
        self.cbo_index = -1
        self.delimiter = ","
        self.needles = tuple(f.encode() for f in families)
        self.written = 0

    def _handle(self, raw: bytes) -> None:
        raw = raw.rstrip(b"\r")
        if not raw:
            return
        if self.header is None:
            line = raw.decode(ENCODING)
            self.delimiter = ";" if line.count(";") > line.count(",") else ","
            reader = csv.reader([line], delimiter=self.delimiter)
            self.header = [name.strip() for name in next(reader)]
            self.cbo_index = next(i for i, name in enumerate(self.header) if is_cbo_column(name))
            if not self.header_out:
                self.header_out.append(self.header)
            elif self.header_out[0] != self.header:
                raise ValueError(f"{self.source}: cabeçalho diferente do primeiro arquivo")
            return
        self.counts[(self.source, "linhas")] += 1
        # Atalho: só vale a pena separar os campos se algum código do recorte aparece na linha.
        if not any(needle in raw for needle in self.needles):
            return
        fields = next(csv.reader([raw.decode(ENCODING)], delimiter=self.delimiter))
        cbo = fields[self.cbo_index].strip()
        if cbo.startswith(self.families):
            self.counts[(self.source, f"cbo_{cbo[:4]}")] += 1
            self.writer.writerow([*(f.strip() for f in fields), self.source])

    def write(self, s: bytes | bytearray) -> int:
        data = self.pending + bytes(s)
        lines = data.split(b"\n")
        self.pending = lines.pop()
        for raw in lines:
            self._handle(raw)
        self.written += len(s)
        return len(s)

    def close(self) -> None:
        if self.pending:
            self._handle(self.pending)
            self.pending = b""

    def read(self, size: int | None = None) -> bytes:
        return b""

    def seek(self, offset: int, whence: int = 0) -> int:
        return 0

    def flush(self) -> None:
        return None

    def size(self) -> int:
        return self.written


class FilterFactory(WriterFactory):
    def __init__(self, archive: str, **kwargs) -> None:
        self.archive = archive
        self.kwargs = kwargs

    def create(self, filename: str) -> Py7zIO:
        return LineFilter(f"{self.archive}/{filename}", **self.kwargs)


def main(year: str) -> None:
    families = tuple(yaml.safe_load(CONFIG.read_text(encoding="utf-8"))["cbo_familias"])
    # De 2018 em diante, um arquivo por região (RAIS_VINC_PUB_SP.7z); antes, um por UF (SP2010.7z).
    archives = sorted(a for a in (RAW / year).glob("*.7z") if not is_establishments(a.name))
    if not archives:
        raise SystemExit(f"nenhum arquivo de vínculos em {RAW / year}")
    INTERIM.mkdir(parents=True, exist_ok=True)
    body = INTERIM / f"rais_{year}_recorte.body.csv"
    counts: Counter = Counter()
    header: list[list[str]] = []

    with body.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=SEP, lineterminator="\n")
        for archive in archives:
            print(f"  lendo {archive.name}", flush=True)
            factory = FilterFactory(
                archive.name, families=families, writer=writer, counts=counts, header_out=header
            )
            with py7zr.SevenZipFile(archive, mode="r") as z:
                z.extract(factory=factory)

    # O cabeçalho só é conhecido depois de ler o primeiro arquivo; junta no fim.
    out = INTERIM / f"rais_{year}_recorte.csv"
    with out.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, delimiter=SEP, lineterminator="\n").writerow(
            [*header[0], "arquivo_origem"]
        )
        with body.open(encoding="utf-8") as src:
            for line in src:
                handle.write(line)
    body.unlink()

    with (INTERIM / f"rais_{year}_contagem.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["arquivo", "medida", "n"])
        for (source, measure), n in sorted(counts.items()):
            writer.writerow([source, measure, n])
    total = sum(n for (_, m), n in counts.items() if m == "linhas")
    kept = sum(n for (_, m), n in counts.items() if m.startswith("cbo_"))
    print(f"{total:,} vínculos lidos, {kept:,} no recorte -> {out.name}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
