# Salários em geociências

Quanto ganham geólogos no Brasil por setor, função e tempo de carreira, com microdados públicos da
RAIS (Ministério do Trabalho e Emprego, via PDET).

Em construção. A hipótese foi registrada antes de ver os dados, em `docs/hipoteses.md`.

## Reproduzir

```bash
uv sync
uv run python -m salarios.collect 2025   # baixa a RAIS 2025 do FTP do PDET (~3,8 GB)
uv run python -m salarios.extract 2025   # lê os .7z em fluxo e guarda só as famílias CBO do recorte
uv run python -m salarios.check 2025     # contagens de conferência (docs/conferencia_2025.md)
uv run pytest
```

O que a RAIS traz, o recorte e os achados da primeira etapa estão em `docs/dados.md`.

## Proveniência
Microdados públicos e não identificados da RAIS, baixados de
`ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`. O manifesto com hash de cada arquivo fica em
`data/raw/manifesto.csv`.
