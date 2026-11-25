# Relatório — salários em geociências no Brasil

Novembro de 2026. Renan Marinatti, com microdados públicos da RAIS.

## 1. A pergunta
Quem trabalha em geociências costuma ordenar as áreas assim: petróleo > mineração > geotecnia >
geoprocessamento > ambiental. O estudo testa essa impressão com o registro oficial do emprego formal,
e pergunta também em que ritmo a remuneração cresce com a carreira, com quanto risco, e se a subárea
pesa tanto quanto o setor.

## 2. Como o estudo se protege de si mesmo
As hipóteses foram gravadas num commit (`a6189ab`) antes de abrir qualquer microdado de salário. As
regras de qualidade, o mapa de atividade para setor e as faixas de carreira foram fixadas num segundo
commit (`8a8a95e`), também antes de qualquer remuneração por setor. Três emendas datadas ajustaram as
hipóteses ao que os dados permitem testar, e cada uma veio de contagens de vínculos, nunca de
medianas. O histórico do Git é a prova da ordem.

A regra de decisão é a mesma em todos os testes: cada grupo recebe a mediana com intervalo de
confiança de 95% por bootstrap (10 mil reamostras, semente fixa); intervalos sobrepostos empatam; a
ordem prevista se confirma se vale em todos os pares que não empataram, e se rejeita se algum par não
empatado vier invertido. Grupo com menos de 30 vínculos fica fora.

## 3. Dados e recorte
- **Fonte:** RAIS 2025, microdados de vínculos, FTP do PDET; 91,7 milhões de linhas lidas em fluxo,
  sem descompactar os 35 GB em disco. Hash de cada arquivo em `data/raw/manifesto.csv`.
- **Quem:** família CBO 2134 (geólogos, geofísicos e afins), sem oceanógrafo. 7.271 vínculos.
- **Regras, em ordem:** ativo em 31/12 → 6 meses ou mais no vínculo → 30 a 44 horas → CLT ou
  estatutário → pelo menos 1 salário mínimo. Sobram **4.699**.
- **Setor:** atividade do estabelecimento (CNAE), com a natureza jurídica nos casos em que a atividade
  engana: a sede da Petrobras está registrada como refino, e o SGB/CPRM como pesquisa.
- **Medida:** remuneração média mensal do vínculo, com adicionais; não há salário-base na RAIS pública.
- **Carreira:** idade menos 23 anos, em faixas de 0 a 3, 3 a 7, 7 a 12 e 12 ou mais.

Detalhes em `docs/dados.md` e `docs/e1_2025.md`.

## 4. Setor e carreira (H1, H2)
| Setor | 3 a 7 anos | 7 a 12 anos | 12 anos ou mais |
|---|---:|---:|---:|
| Petróleo e gás | R$ 14,9 mil (n=51) | R$ 19,0 mil (157) | R$ 33,8 mil (1.439) |
| Mineração | R$ 13,2 mil (115) | R$ 13,7 mil (210) | R$ 17,6 mil (373) |
| Serviços de geologia e engenharia | R$ 10,4 mil (148) | R$ 12,4 mil (228) | R$ 13,4 mil (351) |
| Setor público | — | R$ 12,0 mil (72) | R$ 19,5 mil (859) |

**H1 confirmada.** Na faixa de 3 a 7 anos, os três intervalos ficam separados: petróleo
(R$ 14,7 mil a 16,1 mil) > mineração (12,2 a 13,5) > serviços (8,8 a 11,0). A ordem se mantém com a
remuneração de dezembro, com o oceanógrafo e com formatura aos 25 anos; só com o código de geólogo,
um par empata e nenhum inverte.

**H2 confirmada.** A mediana de 12 anos ou mais dividida pela de 3 a 7 anos é 2,26 em petróleo
(2,09 a 2,32), contra 1,34 em mineração e 1,29 em serviços.

**O que pesa na leitura:**
- 77% dos vínculos de petróleo são de economia mista, ou seja, da Petrobras, e 87% do setor tem 12
  anos ou mais de carreira. A curva sênior de petróleo é, na prática, a de uma empresa com plano de
  carreira próprio.
- Entre os mais experientes, o setor público (R$ 19,5 mil) passa mineração (17,6 mil).
- Serviços de geologia e engenharia é o setor mais desigual no início: na faixa de 3 a 7 anos, o
  quarto mais bem pago ganha quase o dobro do quarto menos pago (P75/P25 = 1,92).

![Curvas de carreira](figuras/curvas_2025.png)

Tabelas completas, quartis e sensibilidade em `docs/e2_2025.md`.

## 5. Risco e ciclo (H3)
Com a RAIS de 2010 a 2025, sob as mesmas regras e o salário mínimo de cada ano, valores corrigidos
pelo IPCA (tabelas em `docs/e3_serie.md`).

**H3 não confirmada como registrada.** A emenda 2 exigia duas partes:
1. *Petróleo é o setor mais instável:* **não.** O desvio padrão da variação anual do logaritmo dos
   vínculos é 0,102 em petróleo, 0,080 em mineração e **0,161 em serviços de geologia e engenharia**,
   que perdeu quase metade dos vínculos de 2014 a 2016 (718 para 384) e mais que dobrou de 2018 a 2023.
2. *O emprego em petróleo acompanha o Brent:* **sim, com um ano de defasagem.** A correlação entre a
   variação dos vínculos e a variação do Brent do ano anterior é 0,63 (intervalo de 95%: 0,17 a 0,86);
   no mesmo ano, é zero. Com 15 variações anuais, é indício, não prova.

Para comparação, o emprego em mineração acompanha o minério de ferro do ano anterior ainda mais de
perto (r = 0,70; 0,29 a 0,89).

**O ajuste foi no emprego, não no salário.** Petróleo perdeu 36% dos vínculos de 2014 a 2018 (2.372
para 1.513), mas a mediana real do setor ficou entre R$ 29 mil e 34 mil em todos os anos.

**Leitura sem teste: o começo de carreira em petróleo mudou.** Na faixa de 3 a 7 anos, a mediana real
de petróleo ficou entre R$ 24 mil e 26 mil de 2012 a 2017. Em 2021 e 2022 caiu para R$ 12 mil a
14 mil, e em 2025 está em R$ 14,9 mil. Mineração ficou estável, entre R$ 12 mil e 14 mil.

A causa é de composição, e os dados mostram isso: a Petrobras (economia mista) tinha 289 dos 414
vínculos dessa faixa em 2014, e 5 de 54 em 2022. Quem tem de 3 a 7 anos de carreira em petróleo hoje
trabalha sobretudo em outras empresas do setor. Em reais de 2025, a Petrobras pagava R$ 24 mil a
27 mil a essa faixa de 2011 a 2018; as demais empresas do setor, R$ 13,6 mil a 16,3 mil de 2010 a
2016 (depois disso, com menos de 30 vínculos até 2022). Em 2024,
a única vez recente com 30 vínculos ou mais na empresa, a mediana dela foi de R$ 16,7 mil. Sumiu a
entrada na Petrobras, e o salário de entrada dela também perdeu valor real.

**Duas quebras na série:** em 2019 o setor público cai para 562 vínculos e volta a cerca de 1.000 em
2020, provavelmente pela transição da declaração para o eSocial; e em 2017 água e saneamento cai
pela metade e infraestrutura sobe, sem razão econômica aparente. Nenhuma das duas toca os setores da
H3.

![Série](figuras/serie.png)

## 6. Subárea e especialidade (H4)
A atividade do empregador não separa geotecnia de ambiental, e a base de vagas tem só 4 salários em
154 vagas de geociências. A H4 foi testada com as especialidades de engenharia que a CBO registra.

- **H4a confirmada:** na faixa de 3 a 7 anos, o engenheiro de geotecnia ganha R$ 11,6 mil (11,1 a
  12,1) e o ambiental, R$ 7,1 mil (6,6 a 7,9). São 63% de diferença, mais que os 27% entre mineração e
  serviços entre os geólogos da mesma faixa.
- **H4b em parte:** na faixa de 12 anos ou mais, geotecnia (R$ 16,0 mil) empata com ferrovias
  (16,2 mil) e supera rodovias (13,2 mil).
- Barragens de rejeito não têm CBO própria; a hipótese de que pagam mais que o resto da geotecnia não
  pôde ser testada.
- Entre as ocupações da família 2134, o geofísico sênior (R$ 31,7 mil) fica bem acima do geólogo
  sênior (21,3 mil), em boa parte porque a maioria dos geofísicos está em petróleo.

Tabelas em `docs/e4_2025.md`.

## 7. Trabalho regulatório
A demanda seria medida com os dados abertos da ANM, mas o servidor recusou a conexão em todas as
tentativas de 24/11/2026. Na RAIS, só um geólogo trabalha em escritório jurídico. A consultoria
regulatória com carteira assinada, se existe, está misturada em "estudos geológicos" (271 vínculos,
mediana R$ 12,3 mil; R$ 11,2 mil nas empresas com até 19 empregados). O trabalho regulatório é em boa
parte autônomo ou PJ, e a RAIS não o vê. Detalhes em `docs/e5_2025.md`.

## 8. Recortes extras (sem hipótese)
- **Mulheres e homens:** no mesmo setor e na mesma faixa, as mulheres ganham 92% do que ganham os
  homens em petróleo (12+ anos; intervalo 88% a 97%) e de 90% a 91% em mineração (7 a 12 e 12+). Em
  serviços, no setor público e na academia, o intervalo inclui a igualdade. Mulheres são 31% da base.
- **Polos:** a mediana no município do Rio (R$ 30,7 mil) reflete a sede da Petrobras; Macaé fica em
  R$ 22,9 mil, Nova Lima em 16,4 mil e Belo Horizonte em 13,3 mil. Não existe índice oficial de preços
  por município, e a correção por custo de vida prevista no plano não foi feita.

Tabelas em `docs/e6_2025.md`.

## 9. Limites
- **Quem não está na RAIS:** PJ, autônomo, sócio e informal. A consultoria e o regulatório ficam
  subcontados, e talvez com outro nível de renda.
- **A ocupação é a declarada pelo empregador.** Geólogos registrados como analista ambiental,
  engenheiro ou analista de geoprocessamento somem do recorte.
- **Foto não é trajetória.** Uma faixa de carreira mistura gerações, e quem saiu da área não aparece.
- **Remuneração, não salário-base.** Parte da vantagem de petróleo e mineração pode ser adicional de
  periculosidade, confinamento ou sobreaviso.
- **Carreira pela idade.** Mestrado e doutorado atrasam a entrada, e quem estudou mais aparece com mais
  carreira do que tem.

## 10. O que levar daqui
1. A ordem petróleo > mineração > serviços se confirma no início da carreira, mas a diferença é menor do
   que a impressão sugere: R$ 14,9 mil contra 13,2 mil.
2. A grande distância aparece entre os mais experientes, e é sobretudo a Petrobras.
3. A especialidade pesa tanto quanto o setor: geotecnia contra ambiental separa mais que mineração
   contra serviços.
4. Petróleo protege o salário e ajusta o emprego: quando o Brent cai, as vagas somem no ano seguinte.
   Para quem está começando, o prêmio que o setor pagava até 2017 não existe mais.
5. O setor mais instável é o de serviços, não o de petróleo: consultoria cresce e encolhe mais rápido.
