
from pathlib import Path

import pandas as pd

pasta_dados = Path(__file__).resolve().parent / "dados"
pasta_brutos = pasta_dados / "brutos"
pasta_processados = pasta_dados / "processados"

pasta_processados.mkdir(parents=True, exist_ok=True)

arquivo = pasta_brutos / "municipio_tse_ibge.csv"

colunas = {
    "SG_UF": "uf",
    "CD_MUNICIPIO_TSE": "codigo_tse",
    "NM_MUNICIPIO_TSE": "municipio_tse",
    "CD_MUNICIPIO_IBGE": "codigo_ibge",
    "NM_MUNICIPIO_IBGE": "municipio_ibge"
}

df = pd.read_csv(
    arquivo,
    sep=";",
    encoding="cp1252",
    usecols=list(colunas),
    dtype=str
)

print(f"Registros originais: {len(df)}")

# Renomear colunas
df = df.rename(columns=colunas)

# Remover espaços
for coluna in df.columns:
    df[coluna] = df[coluna].str.strip()

# Padronizar os códigos
df["codigo_tse"] = df["codigo_tse"].str.zfill(5)
df["codigo_ibge"] = df["codigo_ibge"].str.zfill(7)
df["uf"] = df["uf"].str.upper()

# Identificar códigos inválidos
invalidos = (
    ~df["codigo_tse"].str.fullmatch(r"\d{5}", na=False)
    | ~df["codigo_ibge"].str.fullmatch(r"\d{7}", na=False)
    | df["uf"].isna()
)

print("\nRegistros inválidos:")
print(df[invalidos].to_string(index=False))

if invalidos.any():
    df[invalidos].to_csv(
        pasta_processados / "municipios_invalidos.csv",
        index=False,
        encoding="utf-8-sig"
    )

df = df[~invalidos].copy()

# Remover duplicatas idênticas
df = df.drop_duplicates()

# Conferir a unicidade das chaves
if df.duplicated(["uf", "codigo_tse"]).any():
    raise ValueError("Existem códigos TSE conflitantes.")

if df["codigo_ibge"].duplicated().any():
    raise ValueError("Existem códigos IBGE duplicados.")

df = df.sort_values(["uf", "municipio_ibge"])

print(f"\nRegistros após limpeza: {len(df)}")

print("\nPrimeiros 10 registros:")
print(df.head(10).to_string(index=False))

# Exportar base
df.to_csv(
    pasta_processados / "correspondencia_municipios.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTabela de correspondência processada!")
