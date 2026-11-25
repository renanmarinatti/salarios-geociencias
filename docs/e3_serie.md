# E3 — série de 2010 a 2025: emprego, remuneração real e ciclo (H3)

Gerado por `uv run python -m salarios.series_report 2010 2025`. Mesmas regras da E1 em
todos os anos, com o salário mínimo de cada ano. Valores reais em reais de 2025, pela média anual do IPCA.

## H3: petróleo é o setor mais instável e acompanha o Brent
**Veredito: não confirmada: só uma das duas partes vale (petróleo acompanha o Brent com um ano de defasagem, mas não é o setor mais instável).**

Instabilidade: desvio padrão da variação anual do logaritmo dos vínculos.

| setor | instabilidade |
|---|---:|
| Petróleo e gás | 0,102 |
| Mineração | 0,080 |
| Serviços de geologia e engenharia | 0,161 |

Correlação entre a variação anual dos vínculos e a do preço (defasagem em anos: o preço do
ano anterior contra o emprego do ano).

| setor | preço | defasagem | anos | r | intervalo de 95% |
|---|---:|---:|---:|---:|---:|
| Petróleo e gás | Brent | 0 | 15 | -0,00 | -0,51 a 0,51 |
| Petróleo e gás | Brent | 1 | 15 | 0,63 | 0,17 a 0,86 |
| Mineração | minério de ferro | 0 | 15 | 0,37 | -0,17 a 0,74 |
| Mineração | minério de ferro | 1 | 15 | 0,70 | 0,29 a 0,89 |

## Vínculos por setor e ano
| ano | Petróleo e gás | Mineração | Serviços de geologia e engenharia | Infraestrutura e obras | Água, saneamento e resíduos | Setor público | Academia e pesquisa | Outros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2010 | 1.909 | 434 | 641 | 99 | 225 | 876 | 142 | 278 |
| 2011 | 1.845 | 538 | 723 | 107 | 224 | 908 | 174 | 300 |
| 2012 | 2.296 | 550 | 797 | 105 | 224 | 911 | 160 | 354 |
| 2013 | 2.295 | 588 | 746 | 97 | 258 | 944 | 116 | 363 |
| 2014 | 2.372 | 580 | 718 | 112 | 276 | 1.142 | 145 | 349 |
| 2015 | 2.228 | 546 | 509 | 108 | 259 | 1.121 | 135 | 301 |
| 2016 | 1.797 | 531 | 384 | 86 | 236 | 1.141 | 115 | 258 |
| 2017 | 1.623 | 521 | 404 | 149 | 124 | 1.144 | 103 | 307 |
| 2018 | 1.513 | 535 | 392 | 80 | 219 | 1.081 | 105 | 263 |
| 2019 | 1.700 | 502 | 426 | 75 | 210 | 562 | 118 | 226 |
| 2020 | 1.640 | 575 | 502 | 71 | 199 | 1.007 | 114 | 158 |
| 2021 | 1.507 | 660 | 640 | 92 | 197 | 1.010 | 111 | 146 |
| 2022 | 1.565 | 714 | 778 | 92 | 201 | 954 | 107 | 183 |
| 2023 | 1.534 | 717 | 810 | 100 | 195 | 913 | 115 | 165 |
| 2024 | 1.676 | 699 | 778 | 98 | 185 | 935 | 134 | 215 |
| 2025 | 1.659 | 708 | 762 | 89 | 166 | 948 | 141 | 226 |

## Mediana real da remuneração, todas as faixas (R$ de 2025)
A mediana de todas as faixas mistura a mudança de salário com a mudança de idade do setor.

| ano | Petróleo e gás | Mineração | Serviços de geologia e engenharia | Infraestrutura e obras | Água, saneamento e resíduos | Setor público | Academia e pesquisa | Outros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2010 | 31,6 mil | 16,0 mil | 13,1 mil | 12,4 mil | 18,0 mil | 20,5 mil | 16,2 mil | 16,3 mil |
| 2011 | 32,2 mil | 15,8 mil | 13,4 mil | 13,6 mil | 17,3 mil | 20,1 mil | 14,6 mil | 16,8 mil |
| 2012 | 31,6 mil | 17,1 mil | 13,7 mil | 14,0 mil | 16,8 mil | 20,3 mil | 15,2 mil | 16,1 mil |
| 2013 | 33,6 mil | 17,8 mil | 13,7 mil | 14,9 mil | 14,7 mil | 20,4 mil | 15,8 mil | 16,1 mil |
| 2014 | 31,9 mil | 17,9 mil | 13,6 mil | 14,9 mil | 14,8 mil | 18,8 mil | 16,1 mil | 15,2 mil |
| 2015 | 32,6 mil | 17,4 mil | 13,4 mil | 13,2 mil | 15,5 mil | 18,5 mil | 15,4 mil | 14,7 mil |
| 2016 | 31,9 mil | 16,7 mil | 13,1 mil | 13,6 mil | 14,8 mil | 19,2 mil | 15,0 mil | 14,8 mil |
| 2017 | 32,0 mil | 16,8 mil | 13,0 mil | 13,2 mil | 16,4 mil | 19,2 mil | 16,2 mil | 15,9 mil |
| 2018 | 33,6 mil | 16,4 mil | 12,2 mil | 16,3 mil | 15,4 mil | 18,4 mil | 14,8 mil | 13,2 mil |
| 2019 | 31,6 mil | 16,0 mil | 12,2 mil | 14,3 mil | 15,3 mil | 15,3 mil | 14,1 mil | 13,4 mil |
| 2020 | 30,0 mil | 15,6 mil | 12,1 mil | 15,3 mil | 15,7 mil | 18,0 mil | 13,9 mil | 13,2 mil |
| 2021 | 29,4 mil | 14,7 mil | 11,6 mil | 12,6 mil | 15,2 mil | 16,6 mil | 14,7 mil | 13,1 mil |
| 2022 | 29,6 mil | 14,8 mil | 11,7 mil | 13,4 mil | 15,2 mil | 16,2 mil | 13,4 mil | 12,1 mil |
| 2023 | 30,6 mil | 15,2 mil | 11,9 mil | 13,6 mil | 14,5 mil | 18,2 mil | 14,0 mil | 13,3 mil |
| 2024 | 30,4 mil | 15,1 mil | 12,4 mil | 13,9 mil | 14,3 mil | 19,6 mil | 13,4 mil | 14,0 mil |
| 2025 | 31,6 mil | 15,1 mil | 12,3 mil | 15,4 mil | 15,0 mil | 19,1 mil | 14,2 mil | 14,1 mil |

## Faixa de 3 a 7 anos ao longo do tempo (leitura sem teste)
Mediana real (R$ de 2025) e vínculos da faixa da H1, em cada ano. Não foi registrada
como hipótese; é descritiva. Em branco: menos de 30 vínculos.

| ano | Petróleo e gás | Mineração | Serviços de geologia e engenharia |
|---|---:|---:|---:|
| 2010 | 21,2 mil (n=256) | 13,0 mil (n=93) | 11,3 mil (n=165) |
| 2011 | 22,7 mil (n=289) | 13,7 mil (n=109) | 12,1 mil (n=185) |
| 2012 | 24,0 mil (n=366) | 14,0 mil (n=111) | 12,4 mil (n=216) |
| 2013 | 25,6 mil (n=404) | 13,1 mil (n=116) | 11,8 mil (n=192) |
| 2014 | 24,8 mil (n=414) | 13,4 mil (n=121) | 11,6 mil (n=174) |
| 2015 | 25,0 mil (n=332) | 13,0 mil (n=96) | 11,3 mil (n=119) |
| 2016 | 24,2 mil (n=186) | 12,2 mil (n=74) | 11,5 mil (n=85) |
| 2017 | 24,8 mil (n=124) | 12,2 mil (n=60) | 11,7 mil (n=76) |
| 2018 | 23,9 mil (n=78) | 12,2 mil (n=58) | 11,2 mil (n=86) |
| 2019 | 21,1 mil (n=49) | 12,1 mil (n=57) | 10,7 mil (n=99) |
| 2020 | 17,9 mil (n=46) | 12,2 mil (n=77) | 10,4 mil (n=127) |
| 2021 | 13,9 mil (n=31) | 11,9 mil (n=122) | 10,3 mil (n=160) |
| 2022 | 11,7 mil (n=54) | 12,2 mil (n=134) | 10,1 mil (n=187) |
| 2023 | 13,2 mil (n=50) | 12,5 mil (n=128) | 10,3 mil (n=186) |
| 2024 | 15,2 mil (n=76) | 12,5 mil (n=112) | 9,9 mil (n=171) |
| 2025 | 14,9 mil (n=51) | 13,2 mil (n=115) | 10,4 mil (n=148) |

Quem está nessa faixa em petróleo, por tipo de empresa (economia mista é a Petrobras),
com a mediana real em R$ de 2025:

| ano | economia mista | mediana na economia mista | mediana nas demais |
|---|---:|---:|---:|
| 2010 | 171 de 256 | 21,9 mil | 16,3 mil |
| 2011 | 173 de 289 | 24,6 mil | 15,2 mil |
| 2012 | 230 de 366 | 26,3 mil | 15,6 mil |
| 2013 | 289 de 404 | 27,4 mil | 15,8 mil |
| 2014 | 289 de 414 | 26,7 mil | 15,2 mil |
| 2015 | 242 de 332 | 26,3 mil | 14,5 mil |
| 2016 | 149 de 186 | 25,3 mil | 13,6 mil |
| 2017 | 99 de 124 | 24,9 mil | — |
| 2018 | 59 de 78 | 24,2 mil | — |
| 2019 | 29 de 49 | — | — |
| 2020 | 17 de 46 | — | — |
| 2021 | 8 de 31 | — | — |
| 2022 | 5 de 54 | — | 11,1 mil |
| 2023 | 6 de 50 | — | 12,6 mil |
| 2024 | 32 de 76 | 16,7 mil | 12,4 mil |
| 2025 | 18 de 51 | — | 14,4 mil |

## Vínculos na base final por ano
| ano | vínculos |
|---|---:|
| 2010 | 4.604 |
| 2011 | 4.819 |
| 2012 | 5.397 |
| 2013 | 5.407 |
| 2014 | 5.694 |
| 2015 | 5.207 |
| 2016 | 4.548 |
| 2017 | 4.375 |
| 2018 | 4.188 |
| 2019 | 3.819 |
| 2020 | 4.266 |
| 2021 | 4.363 |
| 2022 | 4.594 |
| 2023 | 4.549 |
| 2024 | 4.720 |
| 2025 | 4.699 |

![Série](figuras/serie.svg)
