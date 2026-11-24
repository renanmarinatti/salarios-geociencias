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
