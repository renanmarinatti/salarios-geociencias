# Dados

## Fonte
**RAIS 2025, microdados públicos de vínculos**, do Ministério do Trabalho e Emprego, publicados pelo
PDET em `ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2025/` (arquivos de 13/05/2026). São dados não
identificados: sem CPF, nome ou CNPJ. Baixados em 24/11/2026 por `uv run python -m salarios.collect
2025`; tamanhos e hashes em `data/raw/manifesto.csv`. O dicionário é o layout de 2020
(`Layouts/vínculos/RAIS_vinculos_layout2020.xls`), o mais recente publicado.

## Formato (conferido na E0)
- Sete arquivos `.7z` por região, com compressão LZMA2, cerca de 3,7 GB comprimidos e dez vezes
  isso descompactados. O extrator lê em fluxo e não grava o arquivo inteiro em disco.
- Texto em latin-1, **separado por vírgula**, com ponto decimal e aspas em alguns campos. O layout diz
  "ponto e vírgula", mas isso vale para anos antigos.
- 62 colunas. Códigos de CNAE vêm com espaço à esquerda (`" 4120400"`); o extrator tira.
- `999997` e `999999` são códigos de "não se aplica" e "ignorado", não valores.

## O que a RAIS pública traz e não traz
| Precisa | Campo | Observação |
|---|---|---|
| Ocupação | `CBO 2002 Ocupação - Código` | 6 dígitos |
| Atividade do empregador | `CNAE 2.0 Classe` e `CNAE 2.0 Subclasse` | Define o setor na E1 |
| Remuneração | `Vl Rem Média Nom`, `Vl Rem Dezembro Nom`, `Vl Rem <mês> SC` (jan a nov) | Valores nominais |
| Salário-base | **não existe** | O estudo mede remuneração total, com os adicionais |
| Carreira | `Idade`, `Tempo Emprego` (meses, no vínculo atual) | Não há tempo total de carreira |
| Vínculo | `Ind Vínculo Ativo 31/12`, `Tipo Vínculo`, `Qtd Hora Contr` | |
| Lugar | `Município - Código` (estabelecimento) e `Município Trab - Código` | Os 2 primeiros dígitos são a UF |
| Outros | Escolaridade, sexo, raça/cor, tamanho do estabelecimento | |

## O recorte
Famílias CBO extraídas (`config/recorte.yaml`):

| Família | Nome | Vínculos em 2025 |
|---|---|---:|
| 2134 | Geólogos, oceanógrafos, geofísicos e afins (principal) | 7.520 |
| 2140 | Engenheiros ambientais e afins | 11.308 |
| 2142 | Engenheiros civis e afins | 108.472 |
| 2147 | Engenheiros de minas e afins | 8.499 |

De 91.710.262 vínculos lidos, 135.799 entraram no recorte. Contagens completas em
`docs/conferencia_2025.md`.

**Família 2134 por código:** geólogo (213405) 5.677; geofísico (213415) 1.027; geólogo de engenharia
(213410) 337; oceanógrafo (213440) 249; hidrogeólogo (213425) 121; petrógrafo (213435) 65;
geoquímico (213420) 38; paleontólogo (213430) 6.

## Achados da E0 que mudam o plano
1. **Sem salário-base.** Parte da vantagem de um setor pode ser adicional (periculosidade,
   confinamento, sobreaviso). O relatório diz isso ao lado de cada comparação.
2. **A amostra é pequena.** São 7.520 vínculos de 2134, 5.983 ativos em 31/12. Cortado por setor e por
   quatro faixas de carreira, várias células vão ficar abaixo de 30. A regra das hipóteses já prevê
   isso; a E1 mostra quais células sobram antes de qualquer mediana.
3. **Rio de Janeiro concentra um terço** (2.501 vínculos), à frente de Minas (1.475). Provável efeito
   da Petrobras e do petróleo; a E1 confere pelo CNAE.
4. **A CBO já separa subáreas.** Hidrogeólogo existe como ocupação, e a família 2142 tem engenheiro
   civil de geotecnia, de ferrovias, de rodovias e de túneis. Parte da H4 (geotecnia contra ferrovias
   e rodovias) pode ser testada na própria RAIS, com engenheiros, e não só com vagas.
5. **Oceanógrafo está na família 2134.** Decidir na E1 se sai do recorte principal.
6. **Tipos de vínculo:** 6.428 CLT por prazo indeterminado (10), 586 estatutários (30), 231 CLT por
   prazo determinado (60), 182 contratos por lei estadual ou municipal (96 e 97) e poucos outros.

## Perguntas para a E1
- Que remuneração representa "quanto se ganha por mês": média do ano, dezembro ou a mediana dos
  meses trabalhados?
- Quais vínculos saem: muito curtos, com remuneração zero, com jornada parcial?
- Qual a correspondência entre CNAE e setor, definida antes de qualquer mediana?

## E1 — regras, setor e faixas (24/11)
Tudo fixado antes de calcular remuneração por setor. Regras em `config/regras.yaml` e
`config/setores.yaml`; funil e células em `docs/e1_2025.md` (`uv run python -m salarios.prepare 2025`).

**Medida:** remuneração média nominal do ano. Dezembro fica para sensibilidade, porque pode carregar
férias com o terço constitucional.

**Recorte principal:** a família 2134 sem o oceanógrafo, que entra só como sensibilidade.

**Filtros, em ordem:** ativo em 31/12 → 6 meses ou mais no vínculo → jornada de 30 a 44 h → CLT ou
estatutário → remuneração de 1 salário mínimo ou mais. De 7.271 vínculos sobram **4.699**.

**Setor:** pela CNAE do estabelecimento e, em três casos, pela natureza jurídica:
- a sede da Petrobras no Rio está registrada como **refino** (1921700, economia mista, 977 vínculos no
  município do Rio) e vai para petróleo;
- pesquisa e desenvolvimento (7210000) em **empresa pública** é tratada como SGB/CPRM, setor público;
  em **economia mista**, como centro de pesquisa da Petrobras, petróleo. São premissas, porque a RAIS
  pública não traz o CNPJ;
- administração pública (natureza da série 1) vai para o setor público em qualquer atividade, exceto
  ensino, que vai para academia.

**Faixas de carreira:** anos de carreira = idade − 23. Com mestrado ou doutorado a entrada atrasa, e
uma pessoa de 28 anos recém-formada no doutorado cai na faixa de 3 a 7.

**O que as células mostraram:**
- Na faixa de 3 a 7 anos, só petróleo (51), mineração (115) e serviços de geologia e engenharia (148)
  passam de 30. A H1 foi emendada para essa forma (`docs/hipoteses.md`, emenda 1).
- **Petróleo é quase todo veterano:** 1.439 dos 1.659 vínculos têm 12 anos ou mais de carreira. Bate
  com uma década de pouca contratação de geólogos na Petrobras, mas isso é leitura, não teste.
- Infraestrutura, água e saneamento e academia só passam de 30 na faixa de 12 anos ou mais.
- A faixa de 0 a 3 anos tem 75 vínculos no total; não sustenta comparação por setor.

## E3 — série de 2010 a 2025 (24/11)
`uv run python -m salarios.series 2010 2024` baixa, filtra e apaga cada ano; os hashes ficam no
manifesto. Achados de formato:
- **Até 2017, um arquivo por UF** (`SP2017.7z`), separado por ponto e vírgula, com vírgula decimal e
  zeros à esquerda (`0000012000,50`). De 2018 em diante, um por região e separado por vírgula.
- **Os nomes das colunas mudam** ("CBO Ocupação 2002" até 2017, "CBO 2002 Ocupação - Código" depois);
  `series_report.FIELDS` lista os nomes de cada campo.
- **Até 2017 o arquivo de estabelecimentos se chama `ESTB<ano>.7z`**, e não tem vínculos; o coletor o
  ignora.
- **Quebras:** em 2019 o setor público cai para 562 vínculos e volta a cerca de 1.000 em 2020,
  provavelmente pela transição para o eSocial; em 2017 água e saneamento cai à metade e infraestrutura
  sobe. Nenhuma toca os setores da H3.
- **Externos:** IPCA (SIDRA, tabela 1737, média anual do número-índice) e preços anuais do Banco
  Mundial (Pink Sheet, Brent e minério de ferro), por `uv run python -m salarios.externos`.
