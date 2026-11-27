# Bibliotecas usadas para localizar os arquivos e ler os dados no formato CSV.
import csv
from pathlib import Path

# A pasta de dados fica ao lado deste script. O dicionário também informa a
# codificação específica de cada arquivo, necessária para interpretar os textos.
pasta_dados = Path(__file__).resolve().parent / "dados/brutos"

arquivos = {
    "Censo 2022 - Rendimento domiciliar mensal per capita - Municípios.csv": "utf-8-sig",
    "votacao_candidato_munzona_2022_BRASIL.csv": "cp1252",
    "votacao_candidato_munzona_2026_BRASIL.csv": "cp1252",
    "municipio_tse_ibge.csv": "cp1252"
}

# Percorre os arquivos configurados e imprime um resumo de cada um.
for nome, codificacao in arquivos.items():
    caminho = pasta_dados / nome

    # Mostra o nome do arquivo e lê o cabeçalho junto com até dez registros.
    print(f"\n{'=' * 70}")
    print(f"ARQUIVO: {nome}")

    with caminho.open(
        "r",
        encoding=codificacao,
        newline="",
    ) as arquivo:
        leitor = csv.reader(arquivo, delimiter=";")
        cabecalho = next(leitor)
        primeiros_registros = [next(leitor, None) for _ in range(10)]

    # Exibe as colunas numeradas para facilitar a consulta da estrutura do CSV.
    print(f"Quantidade de colunas: {len(cabecalho)}\n")

    for numero, coluna in enumerate(cabecalho, start=1):
        print(f"{numero:02d}. {coluna}")

    # Exibe até as dez primeiras linhas de dados, sem repetir o cabeçalho.
    print("\nPrimeiros 10 resultados:")
    for numero, registro in enumerate(primeiros_registros, start=1):
        if registro is None:
            break
        print(f"{numero:02d}. {' | '.join(registro)}")
