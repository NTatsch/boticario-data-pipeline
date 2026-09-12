import pandas as pd
import re

# Carregar o CSV bruto
df = pd.read_csv("data/raw/boticario_products.csv")

# Extrair o número do ciclo de dentro do texto de catalog_name
df["cycle"] = df["catalog_name"].str.extract(r"(\d+)").astype(int)

# Preencher o ano do Ciclo 1 (ver docs/decisions/001-reference-date-ciclo-1.md)
df.loc[df["cycle"] == 1, "reference_date"] = 2026

# Renomear a coluna, já que ela guarda só o ano, não uma data completa
df = df.rename(columns={"reference_date": "reference_year"})
df["reference_year"] = df["reference_year"].astype(int)

print("Nulos restantes em reference_year:", df["reference_year"].isna().sum())

# Classificar o formato de volume_weight
def classificar_formato(valor):
    if pd.isna(valor):
        return "nulo"
    v = valor.strip().lower()
    if re.fullmatch(r"\d+[.,]?\d*\s?(ml|g)", v):
        return "simples"
    if re.search(r"\d+[.,]?\d*\s?x\s?\d+", v) or "diâmetro" in v or "diametro" in v:
        return "dimensao_fisica"
    if "kit" in v or "unidade" in v or "," in v or "+" in v or re.search(r"^\d+x\s?\d", v):
        return "kit_combo"
    return "vago"

df["packaging_type"] = df["volume_weight"].apply(classificar_formato)
print(df["packaging_type"].value_counts())

# Guardar o texto original intacto antes de qualquer extração
df["volume_weight_raw"] = df["volume_weight"]

# Extrair número e unidade só das linhas "simples"
extracao = df["volume_weight"].str.extract(r"(\d+[.,]?\d*)\s?(ml|g)", flags=re.IGNORECASE)
df["volume_value"] = pd.to_numeric(extracao[0].str.replace(",", "."), errors="coerce")
df["volume_unit"] = extracao[1].str.lower()

# Só manter o valor extraído onde o tipo é "simples"
df.loc[df["packaging_type"] != "simples", ["volume_value", "volume_unit"]] = None

print(df[["volume_weight_raw", "packaging_type", "volume_value", "volume_unit"]].sample(10, random_state=1))
print("\nQuantas linhas simples ficaram sem valor extraído (deve ser 0):")
print(((df["packaging_type"] == "simples") & (df["volume_value"].isna())).sum())

# Investigar os nulos de promotional_price, savings e discount_percentage
colunas_promo = ["promotional_price", "savings", "discount_percentage", "promo_type"]
print(df[colunas_promo].isna().sum())
print("\nComo promo_type se relaciona com os nulos de promotional_price:")
print(df.groupby("promo_type")["promotional_price"].apply(lambda x: x.isna().sum()))

# Casos onde promo_type indica promoção mas promotional_price está nulo
suspeitos = df[(df["promo_type"] != "none") & (df["promotional_price"].isna())]
print("Linhas com promo_type != none mas promotional_price nulo:", len(suspeitos))
print(suspeitos[["promo_type", "regular_price", "promotional_price", "savings", "discount_percentage"]].head(10))

# Casos onde promotional_price existe mas savings está nulo
inconsistentes = df[df["promotional_price"].notna() & df["savings"].isna()]
print("\nLinhas com promotional_price preenchido mas savings nulo:", len(inconsistentes))
print(inconsistentes[["promo_type", "regular_price", "promotional_price", "savings", "discount_percentage"]].head(10))

# 0 em promotional_price não representa preço real (ver ADR 003)
# Uniformizar como ausência de valor, igual ao resto da base
df.loc[df["promotional_price"] == 0, "promotional_price"] = None

print("Nulos em promotional_price após conversão:", df["promotional_price"].isna().sum())
print("(esperado: 10.803 originais + 2.019 zeros = 12.822)")