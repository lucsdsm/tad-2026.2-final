from pathlib import Path
import pandas as pd
import numpy as np
import unicodedata

PASTA = Path(__file__).resolve().parent / 'dados' / 'processados'


def normalizar(nome):
    return ''.join(c for c in unicodedata.normalize('NFKD', nome.upper()) if not unicodedata.combining(c))


def agregar_votacao(ano):
    adversario, nome = {2022: ('jair','JAIR BOLSONARO'), 2026: ('flavio','FLAVIO BOLSONARO')}[ano]
    df = pd.read_csv(PASTA / f'votacao_{ano}.csv', dtype=str)
    if set(df.NR_TURNO) != {'1'} or set(df.ANO_ELEICAO) != {str(ano)}:
        raise ValueError('Execute limpeza_votacao.py com o filtro de primeiro turno.')
    df['CD_MUNICIPIO'] = df.CD_MUNICIPIO.str.zfill(5)
    if df.isna().any().any() or df.duplicated().any():
        raise ValueError('Registros ausentes ou duplicados.')
    v = pd.to_numeric(df.QT_VOTOS_NOMINAIS_VALIDOS, errors='raise')
    if v.isna().any() or (v < 0).any() or (v % 1 != 0).any():
        raise ValueError('Quantidade de votos inválida.')
    df['votos'] = v.astype('int64')
    for numero, esperado in [('13','LULA'),('22',nome)]:
        candidatos = df.loc[df.NR_CANDIDATO.eq(numero), ['SQ_CANDIDATO','NM_URNA_CANDIDATO']].drop_duplicates()
        if len(candidatos) != 1 or normalizar(candidatos.iloc[0].NM_URNA_CANDIDATO) != esperado:
            raise ValueError(f'Confira a candidatura {numero} em {ano}: {candidatos}')
    if df.NR_CANDIDATO.nunique() <= 2:
        raise ValueError('Base aparentemente incompleta: esperados mais de dois candidatos.')
    # Mantém votos em trânsito atribuídos ao município de votação, se existirem.
    print('Registros por voto em trânsito:', df.ST_VOTO_EM_TRANSITO.value_counts().to_dict())
    chaves = ['SG_UF','CD_MUNICIPIO']
    grupos = df.groupby(chaves + ['NR_CANDIDATO'])['votos'].sum().unstack(fill_value=0)
    # Denominador: todos os candidatos, não somente 13 e 22.
    total = grupos.sum(axis=1)
    if (total <= 0).any():
        raise ValueError('Município sem votos válidos.')
    r = pd.DataFrame(index=grupos.index)
    r[f'votos_lula_{ano}'] = grupos['13']
    r[f'votos_{adversario}_{ano}'] = grupos['22']
    r[f'votos_demais_{ano}'] = total - grupos['13'] - grupos['22']
    r[f'votos_validos_{ano}'] = total
    for candidato in ['lula', adversario, 'demais']:
        r[f'percentual_{candidato}_{ano}'] = r[f'votos_{candidato}_{ano}'] / total * 100
    if total.sum() != df.votos.sum():
        raise ValueError('Perda de votos na agregação.')
    if not np.allclose(r.filter(like='percentual_').sum(axis=1),100):
        raise ValueError('Percentuais não somam 100%.')
    r = r.reset_index().rename(columns={'SG_UF':'uf','CD_MUNICIPIO':'codigo_tse'})
    r.to_csv(PASTA / f'votacao_municipal_{ano}.csv', index=False, encoding='utf-8-sig')
    print(f'{ano}: {len(r)} municípios; {total.sum():,} votos válidos; {len(grupos.columns)} candidatos.')


if __name__ == '__main__':
    for ano in (2022, 2026):
        agregar_votacao(ano)
