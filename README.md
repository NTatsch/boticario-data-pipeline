# Análise de Catálogo O Boticário

Projeto de portfólio de análise de dados, construído a partir de um
dataset real de catálogo de produtos O Boticário (17 ciclos de venda).
O objetivo é demonstrar um fluxo completo de ETL, modelagem de dados e
dashboard, com ênfase em identificação e tratamento de divergências
reais encontradas na base — habilidade central para vagas de análise
de dados.

## Sobre os dados

O dataset bruto (`data/raw/boticario_products.csv`) contém 25.585
produtos, com preços regulares e promocionais, categorias, ciclos de
catálogo e descrições de embalagem. Como é dado real de scraping/
catálogo, ele apresenta diversas inconsistências — documentadas em
detalhe em `docs/decisions/`.

## Estrutura do projeto

data/raw/ — dado bruto, original, nunca modificado
data/processed/ — dado limpo, gerado pelo script de ETL (não versionado)
etl/ — scripts de tratamento de dados
sql/ — schema e queries de análise
dashboard/ — aplicação Streamlit
docs/decisions/ — registro das decisões de tratamento de dados (ADRs)


## Como reproduzir os dados tratados

O arquivo `data/processed/boticario_products_clean.csv` não é versionado
no Git — é um artefato gerado, não uma fonte de dados. Para recriá-lo
a partir do dado bruto:
python etl/limpar_dados.py


O script valida automaticamente as transformações (via `assert`) e
interrompe com erro caso alguma regra de limpeza deixe de funcionar
como esperado.

## Principais divergências encontradas e tratadas

Cada decisão de tratamento com ambiguidade está documentada em detalhe
em `docs/decisions/`. Resumo:

- **Numeração de ciclo inconsistente**: o Ciclo 01 usava uma convenção
  de nome diferente dos demais, causando nulos em `cycle` e
  `reference_date`. Resolvido extraindo o número via regex.
- **Ano de referência ambíguo**: o Ciclo 01 atravessa a virada do ano
  (26/12/2025–18/01/2026). Ver [ADR 001](docs/decisions/001-reference-date-ciclo-1.md).
- **Formatos inconsistentes de `volume_weight`**: mais de 1.200 valores
  distintos, misturando volumes simples, kits e dimensões físicas.
  Ver [ADR 002](docs/decisions/002-volume-weight-vago-aceito.md).
- **`promotional_price` = 0 usado como valor sentinela**: tratado como
  ausência de dado. Ver [ADR 003](docs/decisions/003-promotional-price-zero-como-nulo.md).