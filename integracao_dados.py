from pathlib import Path
import pandas as pd
import numpy as np

PASTA = Path(__file__).resolve().parent / 'dados' / 'processados'
CHAVES = ['codigo_ibge','uf']


def integrar():
    renda = pd.read_csv(PASTA / 'renda_municipal.csv', dtype={'codigo_ibge':str})
    municipios = pd.read_csv(PASTA / 'correspondencia_municipios.csv', dtype=str)
    municipios['codigo_tse'] = municipios.codigo_tse.str.zfill(5)
    bases = {'renda': renda}
    for ano in (2022, 2026):
        v = pd.read_csv(PASTA / f'votacao_municipal_{ano}.csv', dtype={'codigo_tse':str})
        if f'percentual_demais_{ano}' not in v:
            raise ValueError('Execute a nova agregação de primeiro turno antes da integração.')
        v['codigo_tse'] = v.codigo_tse.str.zfill(5)
        v = v.merge(municipios[['uf','codigo_tse','codigo_ibge']], on=['uf','codigo_tse'], how='left', validate='one_to_one')
        if v.codigo_ibge.isna().any():
            raise ValueError(f'Municípios sem correspondência em {ano}.')
        bases[str(ano)] = v.drop(columns='codigo_tse')
    auditoria = municipios[CHAVES + ['municipio_ibge']].copy()
    # União das chaves, incluindo eventuais municípios presentes apenas na renda.
    for base in bases.values():
        auditoria = auditoria.merge(base[CHAVES], on=CHAVES, how='outer', validate='one_to_one')
    for nome, base in bases.items():
        auditoria[f'possui_{nome}'] = pd.MultiIndex.from_frame(auditoria[CHAVES]).isin(pd.MultiIndex.from_frame(base[CHAVES]))
    excluidos = auditoria[~auditoria.filter(like='possui_').all(axis=1)]
    excluidos.to_csv(PASTA / 'municipios_excluidos.csv', index=False, encoding='utf-8-sig')
    df = renda.merge(bases['2022'], on=CHAVES, validate='one_to_one').merge(bases['2026'], on=CHAVES, validate='one_to_one')
    df['variacao_lula_pp'] = df.percentual_lula_2026 - df.percentual_lula_2022
    df['variacao_adversarios_pp'] = df.percentual_flavio_2026 - df.percentual_jair_2022
    df['variacao_demais_pp'] = df.percentual_demais_2026 - df.percentual_demais_2022
    if df.empty or df.isna().any().any() or df.codigo_ibge.duplicated().any():
        raise ValueError('Base consolidada vazia, incompleta ou duplicada.')
    if not np.allclose(df[['variacao_lula_pp','variacao_adversarios_pp','variacao_demais_pp']].sum(axis=1),0):
        raise ValueError('Variações inconsistentes.')
    df.sort_values(['uf','municipio']).to_csv(PASTA / 'base_consolidada.csv', index=False, encoding='utf-8-sig')
    print(f'Municípios consolidados: {len(df)}')
    print('Municípios excluídos:')
    print(excluidos.to_string(index=False))
    print(df[['variacao_lula_pp','variacao_adversarios_pp','variacao_demais_pp']].describe())


if __name__ == '__main__':
    integrar()
