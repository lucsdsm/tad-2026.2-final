from pathlib import Path
import pandas as pd

PASTA = Path(__file__).resolve().parent / 'dados'
BRUTOS = PASTA / 'brutos'
SAIDA = PASTA / 'processados'
COLUNAS = ['ANO_ELEICAO','NM_TIPO_ELEICAO','NR_TURNO','CD_ELEICAO',
           'SG_UF','CD_MUNICIPIO','NM_MUNICIPIO','NR_ZONA','DS_CARGO',
           'SQ_CANDIDATO','NR_CANDIDATO','NM_URNA_CANDIDATO','ST_VOTO_EM_TRANSITO',
           'QT_VOTOS_NOMINAIS','NM_TIPO_DESTINACAO_VOTOS','QT_VOTOS_NOMINAIS_VALIDOS']
UFS = set('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split())


def limpar_votacao(ano):
    partes = []
    total = 0
    for i, bloco in enumerate(pd.read_csv(BRUTOS / f'votacao_candidato_munzona_{ano}_BRASIL.csv',
            sep=';', encoding='cp1252', usecols=COLUNAS, dtype=str, chunksize=200_000), 1):
        total += len(bloco)
        filtro = (bloco.ANO_ELEICAO.eq(str(ano)) & bloco.NR_TURNO.eq('1')
                  & bloco.NM_TIPO_ELEICAO.str.strip().str.upper().eq('ELEIÇÃO ORDINÁRIA')
                  & bloco.DS_CARGO.str.strip().str.upper().eq('PRESIDENTE')
                  & bloco.SG_UF.isin(UFS))
        parte = bloco.loc[filtro].copy()
        if not parte.empty:
            partes.append(parte)
        print(f'{ano}: bloco {i}, {total:,} registros lidos')
    if not partes:
        raise ValueError(f'Nenhum registro de primeiro turno em {ano}.')
    df = pd.concat(partes, ignore_index=True)[COLUNAS]
    for c in COLUNAS:
        df[c] = df[c].str.strip()
    if df.isna().any().any():
        raise ValueError('Valores ausentes nos registros selecionados.')
    if not df.CD_MUNICIPIO.str.fullmatch(r'\d{1,5}').all():
        raise ValueError('Código municipal inválido.')
    df['CD_MUNICIPIO'] = df.CD_MUNICIPIO.str.zfill(5)
    for c in ['QT_VOTOS_NOMINAIS','QT_VOTOS_NOMINAIS_VALIDOS']:
        v = pd.to_numeric(df[c], errors='raise')
        if v.isna().any() or (v < 0).any() or (v % 1 != 0).any():
            raise ValueError(f'Votos inválidos em {c}.')
        df[c] = v.astype('int64')
    if (df.QT_VOTOS_NOMINAIS_VALIDOS > df.QT_VOTOS_NOMINAIS).any():
        raise ValueError('Votos válidos superiores aos nominais.')
    if df.duplicated().any() or df.CD_ELEICAO.nunique() != 1:
        raise ValueError('Duplicatas ou múltiplos códigos de eleição: revisar antes de agregar.')
    print(df[['NR_CANDIDATO','NM_URNA_CANDIDATO']].drop_duplicates().to_string(index=False))
    print(df.NM_TIPO_DESTINACAO_VOTOS.value_counts())
    print(df.ST_VOTO_EM_TRANSITO.value_counts())
    print(f'{ano}: {len(df):,} registros selecionados.')
    df.to_csv(SAIDA / f'votacao_{ano}.csv', index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    SAIDA.mkdir(parents=True, exist_ok=True)
    for ano in (2022, 2026):
        limpar_votacao(ano)
