# Salários em geociências

**Petróleo paga mais que mineração, que paga mais que consultoria? Um teste com os microdados da RAIS.**

**Selo de proveniência:** microdados públicos e não identificados da RAIS (Ministério do Trabalho e
Emprego, via PDET), IPCA do IBGE e preços de commodities do Banco Mundial. Nada é sintético.
Projeto pessoal. As hipóteses foram registradas num commit antes de qualquer salário ser calculado
([docs/hipoteses.md](docs/hipoteses.md)).

## Resultado
Geólogos e geofísicos com carteira assinada ou estatutários, RAIS 2025, depois das regras de qualidade
(4.699 vínculos). Remuneração média mensal do vínculo, com adicionais.

| Hipótese | Veredito |
|---|---|
| **H1.** Na faixa de 3 a 7 anos de carreira, petróleo > mineração > serviços de geologia e engenharia | **Confirmada:** R$ 14,9 mil, 13,2 mil e 10,4 mil, sem sobreposição dos intervalos de 95% |
| **H2.** O salário cresce mais com a carreira em petróleo | **Confirmada:** a mediana de 12+ anos é 2,26 vezes a de 3 a 7 anos em petróleo, contra 1,34 e 1,29 |
| **H3.** Petróleo é o setor mais instável e acompanha o Brent | **Não confirmada:** o emprego em petróleo acompanha o Brent com um ano de defasagem (r = 0,63), mas o setor mais instável é serviços de geologia e engenharia |
| **H4a.** Engenheiro de geotecnia > engenheiro ambiental (3 a 7 anos) | **Confirmada:** R$ 11,6 mil contra 7,1 mil |
| **H4b.** Geotecnia > ferrovias e rodovias (12+ anos) | **Em parte:** empata com ferrovias, supera rodovias |

![Curvas de carreira por setor](docs/figuras/curvas_2025.png)

**Um achado fora das hipóteses:** de 2013 a 2017, quem tinha de 3 a 7 anos de carreira em petróleo
ganhava cerca de R$ 25 mil por mês, em reais de 2025, quase o dobro de mineração. Em 2021 e 2022 a
mediana caiu para R$ 12 a 14 mil. A causa é a Petrobras ter quase parado de contratar: ela tinha 289
dos 414 vínculos dessa faixa em 2014 e 5 de 54 em 2022. Para quem está começando, a vantagem de
petróleo hoje é pequena ([relatório, seção 5](docs/relatorio.md)).

**Leia o [relatório](docs/relatorio.md).** Cada etapa tem a sua tabela completa em `docs/`.

## O que mudou no caminho
A impressão de partida tinha cinco áreas: petróleo > mineração > geotecnia > geoprocessamento >
ambiental. Os dados mostraram que a atividade do empregador não separa geotecnia de consultoria
ambiental, e que geoprocessamento é função, não setor. As três emendas às hipóteses estão datadas e
foram feitas só com contagens de vínculos, antes de qualquer remuneração.

## Como reproduzir
Precisa de [uv](https://docs.astral.sh/uv/). Os arquivos brutos não ficam aqui: os comandos baixam da
fonte e gravam o hash de cada arquivo em `data/raw/manifesto.csv`.

```bash
uv sync
uv run python -m salarios.collect 2025          # RAIS 2025 do FTP do PDET (~3,8 GB)
uv run python -m salarios.extract 2025          # lê os .7z em fluxo e guarda só as ocupações do recorte
uv run python -m salarios.prepare 2025          # E1: regras de qualidade, setor e faixa (só contagens)
uv run python -m salarios.analyze 2025          # E2: medianas, bootstrap, H1 e H2
uv run python -m salarios.subareas 2025         # E4: especialidades de engenharia (H4)
uv run python -m salarios.regulatorio 2025      # E5: trabalho regulatório
uv run python -m salarios.extras 2025           # E6: mulheres e homens, polos
uv run python -m salarios.series 2010 2024      # série: baixa, extrai e apaga cada ano (~40 GB no total)
uv run python -m salarios.externos              # IPCA e preços de Brent e minério
uv run python -m salarios.series_report 2010 2025   # E3: série e H3
uv run pytest
```

## Limites
- A RAIS não vê PJ, autônomo nem sócio. Isso pesa na consultoria e no trabalho regulatório.
- A ocupação é a declarada pelo empregador, e a carreira é aproximada pela idade menos 23 anos.
- Uma foto de um ano compara gerações diferentes, e quem saiu da área não aparece.
- Não há salário-base na RAIS pública: parte da vantagem de um setor pode ser adicional.

Detalhes em [docs/dados.md](docs/dados.md) e no [relatório](docs/relatorio.md).
