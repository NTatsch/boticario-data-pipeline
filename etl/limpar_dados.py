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