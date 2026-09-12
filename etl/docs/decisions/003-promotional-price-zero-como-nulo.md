# 003 — promotional_price = 0 tratado como ausência de valor

## Contexto
2.019 linhas têm `promotional_price == 0`, mas nenhuma delas tem
`savings` ou `discount_percentage` calculado junto — diferente do
padrão esperado quando existe de fato um preço promocional definido.

## Investigação
Ao cruzar com `promo_type` e `promo_description`, encontramos:
- 908 dessas linhas têm `promo_type == "none"` (produto sem promoção),
  que na maior parte da base já é representado com `promotional_price`
  vazio (NaN) — ou seja, a fonte usa dois códigos diferentes ("0" e
  vazio) pra representar a mesma coisa.
- Apenas 106 linhas mencionam explicitamente na descrição uma "oferta
  global" com desconto percentual (ex: "até 40% de desconto em itens
  selecionados"), sugerindo que o preço promocional real depende de
  uma campanha calculada fora do catálogo, não de um valor fixo.
- As demais (combos, packs, edições limitadas) têm descrições de
  marketing genéricas, sem relação clara com o valor zerado.
- Em nenhum dos cenários há evidência de que o produto custasse
  R$ 0,00 de verdade.

## Decisão
Tratar `promotional_price == 0` como ausência de valor, convertendo
para NaN uniformemente, em vez de tratar caso por caso.

## Alternativa descartada
Tentar recalcular o preço promocional a partir da porcentagem escrita
em texto livre nas ~106 linhas de "oferta global". Descartada porque
o texto não segue um formato consistente o suficiente pra uma extração
confiável, e representaria uma inferência sobre a qual não há certeza.

## Consequência / ressalva
Após essa conversão, `promotional_price`, `savings` e
`discount_percentage` nulos passam a significar consistentemente
"sem promoção ativa ou preço promocional desconhecido", sem distinguir
os subcasos investigados aqui. Se uma análise futura quiser estudar
especificamente campanhas de desconto percentual global, será
necessário reprocessar `promo_description` com mais rigor.