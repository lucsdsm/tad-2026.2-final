
from pathlib import Path

import pandas as pd

pasta_dados = Path(__file__).resolve().parent / "dados"
pasta_brutos = pasta_dados / "brutos"
pasta_processados = pasta_dados / "processados"

pasta_processados.mkdir(parents=True, exist_ok=True)

colunas = [
    "ANO_ELEICAO",
    "NM_TIPO_ELEICAO",
    "CD_ELEICAO",
    "NR_TURNO",
    "DS_CARGO",
    "SG_UF",
    "CD_MUNICIPIO",
    "NM_MUNICIPIO",
    "NR_ZONA",
    "SQ_CANDIDATO",
    "NR_CANDIDATO",
    "NM_URNA_CANDIDATO",
    "QT_VOTOS_NOMINAIS_VALIDOS",
    "QT_VOTOS_NOMINAIS",
    "NM_TIPO_DESTINACAO_VOTOS",
    "ST_VOTO_EM_TRANSITO"
]

ufs_brasileiras = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF",
    "ES", "GO", "MA", "MT", "MS", "MG", "PA",
    "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
    "RO", "RR", "SC", "SP", "SE", "TO"
}


def limpar_votacao(ano):
    arquivo = (
        pasta_brutos
        / f"votacao_candidato_munzona_{ano}_BRASIL.csv"
    )

    print(f"\nProcessando eleições de {ano}...")

    blocos_filtrados = []
    total_registros = 0
    total_filtrados = 0

    leitor = pd.read_csv(
        arquivo,
        sep=";",
        encoding="cp1252",
        usecols=colunas,
        dtype=str,
        chunksize=200_000
    )

    for numero, bloco in enumerate(leitor, start=1):

        total_registros += len(bloco)

        filtro = (
            (bloco["ANO_ELEICAO"] == str(ano))
            & (
                bloco["NM_TIPO_ELEICAO"]
                .str.strip()
                .str.upper()
                == "ELEIÇÃO ORDINÁRIA"
            )
            & (bloco["NR_TURNO"] == "2")
            & (
                bloco["DS_CARGO"]
                .str.strip()
                .str.upper()
                == "PRESIDENTE"
            )
            & bloco["SG_UF"].isin(ufs_brasileiras)
        )

        bloco = bloco[filtro].copy()

        total_filtrados += len(bloco)

        if not bloco.empty:
            blocos_filtrados.append(bloco)

        print(
            f"Bloco {numero}: "
            f"{total_registros:,} registros lidos | "
            f"{total_filtrados:,} selecionados"
        )

    if not blocos_filtrados:
        raise ValueError(
            f"Nenhum registro encontrado para {ano}."
        )

    # Unificar os blocos filtrados
    df = pd.concat(blocos_filtrados, ignore_index=True)

    # Padronizar códigos municipais
    df["CD_MUNICIPIO"] = (
        df["CD_MUNICIPIO"]
        .str.strip()
        .str.zfill(5)
    )

    # Converter colunas de votos para números
    for coluna in [
        "QT_VOTOS_NOMINAIS",
        "QT_VOTOS_NOMINAIS_VALIDOS"
    ]:
        df[coluna] = pd.to_numeric(
            df[coluna],
            errors="coerce"
        )

        if (
            df[coluna].isna().any()
            or (df[coluna] < 0).any()
            or (df[coluna] % 1 != 0).any()
        ):
            raise ValueError(
                f"Valores inválidos na coluna {coluna}."
            )

        df[coluna] = df[coluna].astype("int64")

    # Identificar registros duplicados
    print("\nDuplicatas nas colunas selecionadas:")
    print(df.duplicated().sum())

    # Conferir eleições selecionadas
    print("\nCódigos de eleição:")
    print(df["CD_ELEICAO"].value_counts())

    # Conferir candidaturas encontradas
    print("\nCandidaturas encontradas:")
    print(
        df[[
            "SQ_CANDIDATO",
            "NR_CANDIDATO",
            "NM_URNA_CANDIDATO"
        ]]
        .drop_duplicates()
        .to_string(index=False)
    )

    print("\nTipos de destinação dos votos:")
    print(df["NM_TIPO_DESTINACAO_VOTOS"].value_counts())

    print("\nVotos em trânsito:")
    print(df["ST_VOTO_EM_TRANSITO"].value_counts())

    print("\nPrimeiros 10 registros:")
    print(df.head(10).to_string(index=False))

    print(f"\nTotal original: {total_registros:,}")
    print(f"Total filtrado: {len(df):,}")

    # Exportar dados filtrados
    df.to_csv(
        pasta_processados / f"votacao_{ano}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nBase eleitoral de {ano} processada!")


if __name__ == "__main__":
    limpar_votacao(2022)
    limpar_votacao(2026)
