import csv
import io
from collections import Counter

from salarios.extract import LineFilter

HEADER = '"Idade","CBO 2002 Ocupação - Código","Vl Rem Média Nom"\n'
ROWS = [
    '30,"213405",12000.50\n',  # geólogo: entra
    '41,"214205",9000.00\n',  # engenheiro civil: entra (vizinha)
    '25,"411010",2500.00\n',  # assistente administrativo: fica de fora
    '52,"213415",25000.00\n',  # geofísico: entra
]


def run(chunks: list[bytes]) -> tuple[list[list[str]], Counter, list[list[str]]]:
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";", lineterminator="\n")
    counts: Counter = Counter()
    header: list[list[str]] = []
    f = LineFilter("teste.7z/arq.txt", ("2134", "2142"), writer, counts, header)
    for chunk in chunks:
        f.write(chunk)
    f.close()
    rows = list(csv.reader(io.StringIO(out.getvalue()), delimiter=";"))
    return rows, counts, header


def test_keeps_only_families_and_counts_all_lines():
    data = (HEADER + "".join(ROWS)).encode("latin-1")
    rows, counts, header = run([data])
    assert header[0] == ["Idade", "CBO 2002 Ocupação - Código", "Vl Rem Média Nom"]
    assert [r[1] for r in rows] == ["213405", "214205", "213415"]
    assert rows[0][-1] == "teste.7z/arq.txt"
    assert counts[("teste.7z/arq.txt", "linhas")] == 4
    assert counts[("teste.7z/arq.txt", "cbo_2134")] == 2


def test_lines_split_across_chunks_are_rebuilt():
    data = (HEADER + "".join(ROWS)).encode("latin-1")
    chunks = [data[i : i + 7] for i in range(0, len(data), 7)]
    assert run(chunks)[0] == run([data])[0]


def test_last_line_without_newline_is_kept():
    data = (HEADER + "".join(ROWS)).rstrip("\n").encode("latin-1")
    rows, _, _ = run([data])
    assert rows[-1][1] == "213415"


def test_code_inside_another_field_does_not_pass():
    # "2134" aparece na remuneração, mas a CBO é de outra família.
    data = (HEADER + '33,"411010",2134.00\n').encode("latin-1")
    rows, counts, _ = run([data])
    assert rows == []
    assert counts[("teste.7z/arq.txt", "linhas")] == 1


def test_old_layout_semicolon_and_cbo_name():
    header = "Idade;CBO Ocupação 2002;Vl Remun Média Nom\n"
    rows = "30;213405;0000012000,50\n25;411010;0000002500,00\n"
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";", lineterminator="\n")
    counts: Counter = Counter()
    head: list[list[str]] = []
    f = LineFilter("SP2010.7z/SP2010.txt", ("2134",), writer, counts, head)
    f.write((header + rows).encode("latin-1"))
    f.close()
    kept = list(csv.reader(io.StringIO(out.getvalue()), delimiter=";"))
    assert [r[1] for r in kept] == ["213405"]
    assert kept[0][2] == "0000012000,50"


def test_establishment_files_are_recognized():
    from salarios.collect import is_establishments

    assert is_establishments("RAIS_ESTAB_PUB.7z")
    assert is_establishments("ESTB2017.7z")
    assert not is_establishments("ES2017.7z")
    assert not is_establishments("RAIS_VINC_PUB_SP.7z")
