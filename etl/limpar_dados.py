import pandas as pd
import re

# ============================================================
# EXTRACT — carregar o CSV bruto
# ============================================================
df = pd.read_csv("data/raw/boticario_products.csv")

# ============================================================
# TRANSFORM — tratar as divergências mapeadas
# ============================================================

# 1. cycle: extrair da string catalog_name (resolve os NaN do Ciclo 01)
df["cycle"] = df["catalog_name"].str.extract(r"(\d+)").astype(int)

# 2. reference_year: renomear e preencher o Ciclo 1 (ver ADR 001)
df.loc[df["cycle"] == 1, "reference_date"] = 2026
df = df.rename(columns={"reference_date": "reference_year"})
df["reference_year"] = df["reference_year"].astype(int)

# 3. volume_weight: classificar e extrair número/unidade (ver ADR 002)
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
df["volume_weight_raw"] = df["volume_weight"]

extracao = df["volume_weight"].str.extract(r"(\d+[.,]?\d*)\s?(ml|g)", flags=re.IGNORECASE)
df["volume_value"] = pd.to_numeric(extracao[0].str.replace(",", "."), errors="coerce")
df["volume_unit"] = extracao[1].str.lower()
df.loc[df["packaging_type"] != "simples", ["volume_value", "volume_unit"]] = None

# 4. promotional_price: uniformizar 0 como ausência de valor (ver ADR 003)
df.loc[df["promotional_price"] == 0, "promotional_price"] = None

# ============================================================
# VALIDAÇÕES — garantir que as transformações funcionaram
# ============================================================
assert df["cycle"].isna().sum() == 0, "Ainda há nulos em cycle"
assert df["reference_year"].isna().sum() == 0, "Ainda há nulos em reference_year"
assert ((df["packaging_type"] == "simples") & (df["volume_value"].isna())).sum() == 0, \
    "Linha simples sem valor extraído"
assert df["promotional_price"].isna().sum() == 12822, \
    "Contagem de nulos em promotional_price mudou do esperado"

print("Todas as validações passaram.")
print("Shape final:", df.shape)

# ============================================================
# LOAD — salvar o resultado tratado
# ============================================================
df.to_csv("data/processed/boticario_products_clean.csv", index=False)
print("Salvo em data/processed/boticario_products_clean.csv")