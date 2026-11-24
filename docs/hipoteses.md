# Hipóteses, registradas antes de ver os dados

Registradas em 24/11/2026, antes de abrir qualquer microdado de salário. O commit que cria este
arquivo é a prova da data. Mudanças posteriores entram como emenda datada, no fim, sem apagar o texto
original.

## Ponto de partida
Impressão de quem está no mercado: os salários em geociências seguem a ordem
**petróleo > mineração > geotecnia > geoprocessamento > ambiental**.

## Hipóteses
**H1.** Na mediana da remuneração mensal dos vínculos da família CBO 2134 (geólogos, geofísicos e
afins), na faixa de 3 a 7 anos de carreira, a ordem dos setores é petróleo > mineração >
infraestrutura e geotecnia > meio ambiente. Geoprocessamento é função, não setor, e entra na H4.

**H2.** A diferença entre os setores cresce com o tempo de carreira: a razão entre a mediana da
faixa de 12 anos ou mais e a da faixa de 0 a 3 anos é maior em petróleo.

**H3.** O setor de petróleo paga mais, mas o emprego de geólogos nele varia mais de um ano para o
outro, acompanhando o preço do Brent.

**H4.** Dentro de um mesmo setor, a subárea pesa tanto quanto o setor. Exemplo: em geotecnia,
barragens de rejeito pagam mais que ferrovias e rodovias.

## Regra de decisão
- Cada setor recebe a mediana com intervalo de confiança de 95% por bootstrap (10 mil reamostras).
- Dois setores com intervalos sobrepostos ficam **empatados**.
- A H1 se confirma se a ordem valer entre todos os pares que não empataram, e se rejeita se algum
  par não empatado vier invertido.
- Setor com menos de 30 vínculos na faixa fica fora do teste e é relatado como "amostra insuficiente".

## O que pode mudar e como
A correspondência entre CNAE e setor e as regras de qualidade (vínculos curtos, remuneração zerada)
são definidas na E1, antes de calcular qualquer mediana por setor. Se a E0 mostrar que algo aqui é
impossível com os dados (por exemplo, um campo que não existe), a correção entra como emenda.

## Emenda 1 — 24/11/2026, na E1, antes de qualquer remuneração por setor
Motivo: as contagens da E1 (`docs/e1_2025.md`) mostraram duas coisas que impedem testar a H1 como
foi escrita. Nenhuma remuneração por setor tinha sido calculada.

1. **A CNAE não separa geotecnia de consultoria ambiental.** As duas ficam no mesmo setor, "serviços
   de geologia e engenharia" (CNAE 71, 74 e sondagem).
2. **Na faixa de 3 a 7 anos, só três setores passam de 30 vínculos:** petróleo e gás (51), mineração
   (115) e serviços de geologia e engenharia (148).

**H1, forma testável:** na faixa de 3 a 7 anos, petróleo e gás > mineração > serviços de geologia e
engenharia. A mesma ordem é verificada nas faixas de 7 a 12 e de 12 anos ou mais, junto com os outros
setores que passarem de 30 vínculos, como resultado descritivo e não como teste.

**Geotecnia contra ambiental passa para a H4**, comparando as ocupações de engenheiro civil de
geotecnia (214230) e de engenheiro ambiental (214005). São engenheiros, não geólogos, e o relatório diz
isso.

A regra de decisão não muda.

## Emenda 2 — 24/11/2026, antes da E2 e de qualquer remuneração por setor
Motivo: as contagens da E1 mostraram que a faixa de 0 a 3 anos tem 12 vínculos em petróleo e 10 em
mineração. A H2, como foi escrita, compara com essa faixa e não pode ser testada. A H3 ainda não tinha
medida definida. Nenhuma remuneração por setor tinha sido calculada; a série histórica de 2010 a 2024
ainda estava sendo baixada.

**H2, forma testável:** a razão entre a mediana da faixa de 12 anos ou mais e a da faixa de 3 a 7
anos é maior em petróleo que em mineração e em serviços de geologia e engenharia. O intervalo de
confiança de cada razão sai do mesmo bootstrap das medianas (as duas faixas reamostradas de forma
independente). A H2 se confirma se o intervalo de petróleo ficar acima dos dois outros sem sobrepor,
se rejeita se ficar abaixo de algum sem sobrepor, e empata nos demais casos.

**H3, medida:** com a RAIS de 2010 a 2025 e as mesmas regras da E1, conta-se o número de vínculos de
cada setor em cada ano. A **instabilidade** de um setor é o desvio padrão da variação anual do
logaritmo dessa contagem. A H3 tem duas partes, e se confirma só se as duas valerem:
1. petróleo tem a maior instabilidade entre petróleo, mineração e serviços de geologia e engenharia;
2. a variação anual dos vínculos de petróleo acompanha a do Brent: a correlação de Pearson entre a
   variação do logaritmo dos vínculos e a do logaritmo do preço médio anual do Brent, no mesmo ano
   ou com um ano de defasagem (o maior dos dois), é positiva e com intervalo de 95% acima de zero.

Como são só 15 variações anuais, o resultado da H3 é tratado como indício, não como prova, e o
relatório diz isso. Para mineração, a mesma conta é feita com o minério de ferro, como comparação.

## Emenda 3 — 24/11/2026, antes de calcular a remuneração dos engenheiros
Motivo: a E4 previa medir função e subárea com vagas que publicam salário. A base de vagas (ADR 018
do portfólio) tem 154 vagas de geociências e só 4 citam valor, o que não sustenta nenhum teste. A
RAIS separa algumas especialidades de engenharia pela CBO, e as contagens (sem remuneração) mostram
quais têm amostra: na faixa de 3 a 7 anos, geotecnia (214230) tem 105 vínculos, ambiental (214005)
408, rodovias (214255) 145 e ferrovias (214225) só 4; na faixa de 12 anos ou mais, ferrovias tem 135.

A H4 vira dois testes na RAIS, com as mesmas regras de qualidade da E1 (sem o filtro de CBO), o mesmo
bootstrap e a mesma regra de empate:
- **H4a.** Na faixa de 3 a 7 anos, engenheiro civil de geotecnia > engenheiro ambiental.
- **H4b.** Na faixa de 12 anos ou mais, engenheiro civil de geotecnia > de ferrovias e > de rodovias.
  A faixa de 3 a 7 anos fica como leitura descritiva, sem ferrovias.

A parte geral da H4 ("a subárea pesa tanto quanto o setor") é lida sem teste formal: compara-se a
diferença entre as especialidades com a diferença entre mineração e serviços de geologia e
engenharia na mesma faixa. Barragens de rejeito não têm CBO própria, e a RAIS não as separa; isso
fica declarado como limite.
