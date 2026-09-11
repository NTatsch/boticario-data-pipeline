import pandas as pd

# Carregar o CSV bruto
df = pd.read_csv("data/raw/boticario_products.csv")

# Extrair o número do ciclo de dentro do texto de catalog_name
df["cycle"] = df["catalog_name"].str.extract(r"(\d+)").astype(int)

# Preencher o ano do Ciclo 1 (ver docs/decisions/001-reference-date-ciclo-1.md)
df.loc[df["cycle"] == 1, "reference_date"] = 2026

# Renomear a coluna, já que ela guarda só o ano, não uma data completa
df = df.rename(columns={"reference_date": "reference_year"})

# Converter pra inteiro, já que não sobrou nenhum nulo
df["reference_year"] = df["reference_year"].astype(int)

# Conferir
print("Nulos restantes:", df["reference_year"].isna().sum())
print(df["reference_year"].value_counts().sort_index())