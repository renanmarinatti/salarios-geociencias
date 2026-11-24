"""Baixa os microdados da RAIS de um ano no FTP do PDET e registra um manifesto.

Uso: uv run python -m salarios.collect 2025

O manifesto (data/raw/manifesto.csv) guarda, para cada arquivo, a origem, o tamanho, o hash
SHA-256 e a data do download. É ele que entra no Git: os arquivos brutos se baixam de novo
com o mesmo comando, e o hash prova que são os mesmos.
"""

from __future__ import annotations

import csv
import ftplib
import hashlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

HOST = "ftp.mtps.gov.br"
BASE = "/pdet/microdados/RAIS"
# O servidor usa nomes em latin-1 ("vínculos").
ENCODING = "latin-1"
LAYOUT_DIR = f"{BASE}/Layouts/vínculos"
LAYOUT_FILE = "RAIS_vinculos_layout2020.xls"
CONNECTIONS = 8

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
MANIFEST = RAW / "manifesto.csv"
FIELDS = ["arquivo", "origem", "bytes", "sha256", "baixado_em"]


def is_establishments(name: str) -> bool:
    """Arquivo de estabelecimentos, que não tem vínculos: RAIS_ESTAB_PUB.7z (2018 em diante) ou
    ESTB2017.7z (até 2017)."""
    upper = name.upper()
    return "ESTAB" in upper or upper.startswith("ESTB")


def connect() -> ftplib.FTP:
    ftp = ftplib.FTP(HOST, encoding=ENCODING, timeout=120)
    ftp.login()
    return ftp


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def remote_files(ftp: ftplib.FTP, directory: str) -> dict[str, int]:
    """Nome e tamanho dos arquivos de uma pasta do FTP."""
    ftp.cwd(directory)
    ftp.voidcmd("TYPE I")
    return {name: ftp.size(name) or 0 for name in ftp.nlst() if "." in name}


def download(ftp: ftplib.FTP, directory: str, name: str, size: int, target: Path) -> None:
    """Baixa um arquivo, retomando de onde parou se já houver parte dele em disco."""
    target.parent.mkdir(parents=True, exist_ok=True)
    have = target.stat().st_size if target.exists() else 0
    if have == size:
        print(f"  já baixado: {name}")
        return
    if have > size:
        target.unlink()
        have = 0
    ftp.cwd(directory)
    ftp.voidcmd("TYPE I")
    print(f"  baixando {name} ({size / 1e6:,.0f} MB) a partir de {have / 1e6:,.0f} MB", flush=True)
    with target.open("ab") as handle:
        ftp.retrbinary(f"RETR {name}", handle.write, blocksize=1 << 20, rest=have or None)
    if target.stat().st_size != size:
        raise RuntimeError(f"{name}: tamanho {target.stat().st_size} diferente de {size}")


def read_manifest() -> dict[str, dict[str, str]]:
    if not MANIFEST.exists():
        return {}
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        return {row["arquivo"]: row for row in csv.DictReader(handle)}


def write_manifest(rows: dict[str, dict[str, str]]) -> None:
    with MANIFEST.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        for key in sorted(rows):
            writer.writerow(rows[key])


def fetch(job: tuple[str, str, int, Path]) -> tuple[str, str, int, Path]:
    """Baixa um arquivo numa conexão própria, com novas tentativas se a conexão cair."""
    directory, name, size, target = job
    for attempt in range(1, 6):
        try:
            ftp = connect()
            try:
                download(ftp, directory, name, size, target)
            finally:
                ftp.close()
            return job
        except (OSError, EOFError, ftplib.Error) as error:
            print(f"  {name}: tentativa {attempt} falhou ({error}); retomando", flush=True)
            time.sleep(10 * attempt)
    raise RuntimeError(f"{name}: falhou depois de 5 tentativas")


def main(year: str, with_establishments: bool = True) -> None:
    manifest = read_manifest()
    ftp = connect()
    jobs = [
        (f"{BASE}/{year}", name, size, RAW / year / name)
        for name, size in remote_files(ftp, f"{BASE}/{year}").items()
        if name.endswith(".7z") and (with_establishments or not is_establishments(name))
    ]
    layout_size = remote_files(ftp, LAYOUT_DIR)[LAYOUT_FILE]
    jobs.append((LAYOUT_DIR, LAYOUT_FILE, layout_size, RAW / "layouts" / LAYOUT_FILE))
    ftp.quit()

    # O servidor limita a velocidade por conexão (cerca de 1 MB/s). Oito conexões, uma por arquivo,
    # encurtam o download sem pesar demais num servidor público.
    with ThreadPoolExecutor(max_workers=CONNECTIONS) as pool:
        for directory, name, size, target in pool.map(fetch, jobs):
            key = target.relative_to(RAW).as_posix()
            manifest[key] = {
                "arquivo": key,
                "origem": f"ftp://{HOST}{directory}/{name}",
                "bytes": str(size),
                "sha256": sha256(target),
                "baixado_em": manifest.get(key, {}).get("baixado_em")
                or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            write_manifest(manifest)
            print(f"  concluído: {name}", flush=True)
    print(f"manifesto: {len(manifest)} arquivos")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025")
