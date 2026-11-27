
from pathlib import Path

import pandas as pd

pasta_dados = Path(__file__).resolve().parent / "dados"
pasta_brutos = pasta_dados / "brutos"
pasta_processados = pasta_dados / "processados"

pasta_processados.mkdir(parents=True, exist_ok=True)

arquivo = (
    pasta_brutos
    / "Censo 2022 - Rendimento domiciliar mensal per capita - Municípios.csv"
)

# 1. Carregar a base
df = pd.read_csv(
    arquivo,
    sep=";",
    encoding="utf-8-sig",
    dtype=str
)

print(f"Registros originais: {len(df)}")

# 2. Padronizar os nomes das colunas
df = df.rename(columns={
    "Municípios": "municipio",
    "Código municipal": "codigo_ibge",
    "UF": "uf",
    "R$": "renda_per_capita_2022"
})

# 3. Remover espaços desnecessários
for coluna in df.columns:
    df[coluna] = df[coluna].str.strip()

df["uf"] = df["uf"].str.upper()

# 4. Converter a renda para um valor numérico
df["renda_per_capita_2022"] = pd.to_numeric(
    df["renda_per_capita_2022"]
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False),
    errors="coerce"
)

# 5. Identificar valores ausentes ou inválidos
invalidos = (
    df["municipio"].isna()
    | df["uf"].isna()
    | ~df["codigo_ibge"].str.fullmatch(r"\d{7}", na=False)
    | df["renda_per_capita_2022"].isna()
    | (df["renda_per_capita_2022"] < 0)
)

print("\nRegistros inválidos:")
print(df[invalidos].to_string(index=False))

# 6. Separar registros inválidos para auditoria
if invalidos.any():
    df[invalidos].to_csv(
        pasta_processados / "renda_invalidos.csv",
        index=False,
        encoding="utf-8-sig"
    )

df = df[~invalidos].copy()

# 7. Remover duplicatas idênticas
df = df.drop_duplicates()

# Verificar se existem códigos municipais conflitantes
if df["codigo_ibge"].duplicated().any():
    raise ValueError("Existem códigos IBGE duplicados.")

# 8. Organizar os registros
df = df.sort_values(["uf", "municipio"])

# 9. Exibir o resultado
print(f"\nRegistros após limpeza: {len(df)}")

print("\nPrimeiros 10 registros:")
print(df.head(10).to_string(index=False))

print("\nTipos das colunas:")
print(df.dtypes)

print("\nEstatísticas da renda:")
print(df["renda_per_capita_2022"].describe())

# 10. Exportar a base processada
df.to_csv(
    pasta_processados / "renda_municipal.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nBase de renda processada com sucesso!")
