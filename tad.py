import csv
from pathlib import Path

pasta_dados = Path(__file__).resolve().parent / "dados"

arquivos = {
    "Censo 2022 - Rendimento domiciliar mensal per capita - Municípios.csv": "utf-8-sig",
    "votacao_candidato_munzona_2022_BRASIL.csv": "cp1252",
    "votacao_candidato_munzona_2026_BRASIL.csv": "cp1252",
}

for nome, codificacao in arquivos.items():
    caminho = pasta_dados / nome

    print(f"\n{'=' * 70}")
    print(f"ARQUIVO: {nome}")

    with caminho.open(
        "r",
        encoding=codificacao,
        newline="",
    ) as arquivo:
        leitor = csv.reader(arquivo, delimiter=";")
        cabecalho = next(leitor)

    print(f"Quantidade de colunas: {len(cabecalho)}\n")

    for numero, coluna in enumerate(cabecalho, start=1):
        print(f"{numero:02d}. {coluna}")