# 002 — Valores "vago" em volume_weight aceitos sem tratamento

## Contexto
A coluna `volume_weight` tem 25.585 valores no total. Após classificar
em categorias (simples, kit_combo, dimensao_fisica, nulo, vago), restaram
178 linhas (0,7% da base) na categoria "vago" — textos que não se
encaixam em nenhum padrão claro de quantidade.

## Investigação
Os 178 casos se dividem em pelo menos três subtipos:
- Descrições sem quantidade (`"Variado"`, `"Diversos"`, `"Tamanho Viagem"`)
- Dimensão única fora do padrão "NN x NN" (`"17.3 cm"`, `"16.3 cm"`)
- Quantidade com texto extra (`"4 ml cada"`, `"4 pincéis"`)

Cada subtipo exigiria uma regra de extração própria para uma cobertura
adicional muito pequena (poucas dezenas de linhas cada).

## Decisão
Aceitar as 178 linhas como "vago", sem extrair valor numérico de volume/
peso para elas. `volume_value` e `volume_unit` ficam nulos nesses casos,
mas `volume_weight_raw` preserva o texto original.

## Alternativa descartada
Criar regras adicionais para cada subtipo. Descartada por custo-benefício:
0,7% da base não justifica o tempo de tratamento adicional neste estágio
do projeto.

## Consequência / ressalva
Qualquer análise agregada de volume (ex: volume médio por categoria)
naturalmente exclui essas 178 linhas por terem `volume_value` nulo — isso
é esperado e não é um bug. Se no futuro uma análise específica precisar
desses casos, revisar esta decisão.