"""Análise exploratória da renda e votação presidencial (primeiro turno).
Execute na raiz do projeto: python analise_exploratoria.py
"""
from pathlib import Path
import argparse

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Salvar figuras sem depender de interface gráfica.
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent
RENDA = 'renda_per_capita_2022'
LULA = 'variacao_lula_pp'
ADVERSARIOS = 'variacao_adversarios_pp'
DEMAIS = 'variacao_demais_pp'
VARIACOES = [LULA, ADVERSARIOS, DEMAIS]
ROTULOS = {RENDA: 'Renda domiciliar per capita (R$)', LULA: 'Lula',
           ADVERSARIOS: 'Jair → Flávio Bolsonaro', DEMAIS: 'Demais candidatos'}
GRUPOS = {
    'Norte': 'AC AP AM PA RO RR TO',
    'Nordeste': 'AL BA CE MA PB PE PI RN SE',
    'Centro-Oeste': 'DF GO MT MS',
    'Sudeste': 'ES MG RJ SP',
    'Sul': 'PR RS SC',
}
REGIOES = {uf: regiao for regiao, ufs in GRUPOS.items() for uf in ufs.split()}
CANDIDATOS = {2022: ['lula', 'jair', 'demais'], 2026: ['lula', 'flavio', 'demais']}


def carregar_base(caminho):
    df = pd.read_csv(caminho, encoding='utf-8-sig', dtype={'codigo_ibge': str})
    obrigatorias = ['codigo_ibge', 'municipio', 'uf', RENDA, *VARIACOES]
    for ano, candidatos in CANDIDATOS.items():
        obrigatorias += [f'votos_validos_{ano}']
        for candidato in candidatos:
            obrigatorias += [f'votos_{candidato}_{ano}', f'percentual_{candidato}_{ano}']
    faltantes = set(obrigatorias) - set(df.columns)
    if faltantes:
        raise ValueError(f'Colunas ausentes: {sorted(faltantes)}')
    if df.empty or df[obrigatorias].isna().any().any():
        raise ValueError('Base vazia ou com valores ausentes.')
    if df['codigo_ibge'].duplicated().any() or not df['codigo_ibge'].str.fullmatch(r'\d{7}').all():
        raise ValueError('Códigos IBGE inválidos ou duplicados.')
    numericas = [c for c in obrigatorias if c not in ['codigo_ibge', 'municipio', 'uf']]
    df[numericas] = df[numericas].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(df[numericas].to_numpy()).all() or (df[RENDA] <= 0).any():
        raise ValueError('Valores numéricos inválidos.')
    for ano, candidatos in CANDIDATOS.items():
        votos = [f'votos_{c}_{ano}' for c in candidatos]
        total = df[f'votos_validos_{ano}']
        if (total <= 0).any() or (df[votos] < 0).any().any() or not np.array_equal(df[votos].sum(axis=1), total):
            raise ValueError(f'Totais de votos inconsistentes em {ano}.')
        for c in candidatos:
            if not np.allclose(df[f'percentual_{c}_{ano}'], 100 * df[f'votos_{c}_{ano}'] / total, atol=1e-6, rtol=0):
                raise ValueError(f'Percentuais inconsistentes: {c}, {ano}.')
    for variavel, c22, c26 in [(LULA, 'lula', 'lula'), (ADVERSARIOS, 'jair', 'flavio'), (DEMAIS, 'demais', 'demais')]:
        if not np.allclose(df[variavel], df[f'percentual_{c26}_2026'] - df[f'percentual_{c22}_2022'], atol=1e-6, rtol=0):
            raise ValueError(f'Variação inconsistente: {variavel}.')
    df['regiao'] = df['uf'].map(REGIOES)
    if df['regiao'].isna().any():
        raise ValueError('UF sem região correspondente.')
    # Quintis por renda; empates podem gerar grupos de tamanhos diferentes.
    df['faixa_renda'] = pd.qcut(df[RENDA], q=5, duplicates='drop')
    return df


def salvar_tabela(df, pasta, nome, index=False):
    df.to_csv(pasta / f'{nome}.csv', index=index, encoding='utf-8-sig', sep=';', decimal=',')


def resumir_grupos(df, grupo):
    resumo = df.groupby(grupo, observed=True).agg(
        municipios=('codigo_ibge', 'size'), renda_min=(RENDA, 'min'),
        renda_max=(RENDA, 'max'), renda_media=(RENDA, 'mean'),
        variacao_lula_media_pp=(LULA, 'mean'),
        variacao_adversarios_media_pp=(ADVERSARIOS, 'mean'),
        variacao_demais_media_pp=(DEMAIS, 'mean'))
    # A média municipal atribui peso igual a cada município; o percentual
    # agregado é calculado pela soma dos votos, separadamente em cada ano.
    grupos = df.groupby(grupo, observed=True)
    for ano, candidatos in CANDIDATOS.items():
        total = grupos[f'votos_validos_{ano}'].sum()
        for c in candidatos:
            resumo[f'media_municipal_{c}_{ano}'] = grupos[f'percentual_{c}_{ano}'].mean()
            resumo[f'percentual_agregado_{c}_{ano}'] = 100 * grupos[f'votos_{c}_{ano}'].sum() / total
    for nome, c22, c26 in [('lula', 'lula', 'lula'), ('adversarios', 'jair', 'flavio'), ('demais', 'demais', 'demais')]:
        resumo[f'variacao_agregada_{nome}_pp'] = resumo[f'percentual_agregado_{c26}_2026'] - resumo[f'percentual_agregado_{c22}_2022']
    return resumo.reset_index()


def salvar_grafico(fig, pasta, nome):
    fig.tight_layout()
    fig.savefig(pasta / f'{nome}.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def histograma(df, coluna, pasta, nome, titulo, unidade):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(df[coluna], bins=35, edgecolor='white')
    ax.axvline(df[coluna].mean(), linestyle='--', label='Média')
    ax.axvline(df[coluna].median(), linestyle=':', color='black', label='Mediana')
    ax.set(title=titulo, xlabel=unidade, ylabel='Quantidade de municípios')
    ax.legend()
    salvar_grafico(fig, pasta, nome)


def dispersao(df, coluna, pasta):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(df[RENDA], df[coluna], s=9, alpha=.25, edgecolors='none')
    ax.axhline(0, color='gray', linewidth=1)
    r = df[RENDA].corr(df[coluna])
    ax.set(title=f'Renda e variação eleitoral — {ROTULOS[coluna]} (r = {r:.3f})',
           xlabel=ROTULOS[RENDA], ylabel='Variação 2026 − 2022 (p.p.)')
    salvar_grafico(fig, pasta, f'dispersao_{coluna}')


def barras_grupos(resumo, coluna_grupo, pasta, nome, titulo):
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(resumo))
    for i, (col, rotulo) in enumerate([('variacao_lula_media_pp', 'Lula'), ('variacao_adversarios_media_pp', 'Jair → Flávio'), ('variacao_demais_media_pp', 'Demais')]):
        ax.bar(x + (i-1)*.25, resumo[col], width=.25, label=rotulo)
    ax.set_xticks(x, resumo[coluna_grupo].astype(str), rotation=25, ha='right')
    ax.axhline(0, color='gray', linewidth=1)
    ax.set(title=titulo, ylabel='Variação média municipal (p.p.)')
    ax.legend()
    salvar_grafico(fig, pasta, nome)


def analisar(df, saida):
    tabelas, graficos = saida / 'tabelas', saida / 'graficos'
    for pasta in [tabelas, graficos]:
        pasta.mkdir(parents=True, exist_ok=True)
    variaveis = [RENDA, *VARIACOES]
    descritiva = df[variaveis].describe().T
    salvar_tabela(descritiva, tabelas, 'estatisticas_descritivas', index=True)
    correlacao = df[variaveis].corr(method='pearson')
    salvar_tabela(correlacao, tabelas, 'correlacao_pearson', index=True)
    salvar_tabela(df[variaveis].corr(method='spearman'), tabelas, 'correlacao_spearman', index=True)

    faixas = resumir_grupos(df, 'faixa_renda')
    faixas.insert(0, 'quintil', [f'Q{i+1}' for i in range(len(faixas))])
    salvar_tabela(faixas, tabelas, 'resumo_por_faixa_renda')
    regioes = resumir_grupos(df, 'regiao')
    salvar_tabela(regioes, tabelas, 'resumo_por_regiao')
    salvar_tabela(resumir_grupos(df, 'uf'), tabelas, 'resumo_por_uf')
    geral = resumir_grupos(df.assign(abrangencia='Municípios da base'), 'abrangencia')
    salvar_tabela(geral, tabelas, 'resumo_geral_votacao')

    # Rankings e extremos pelo critério de 1,5 vezes a amplitude interquartil.
    # Os extremos são sinalizados para investigação, nunca excluídos.
    extremos = []
    identificacao = ['codigo_ibge', 'municipio', 'uf', RENDA]
    for col in variaveis:
        q1, q3 = df[col].quantile([.25, .75])
        iqr = q3 - q1
        selecionados = df.loc[(df[col] < q1-1.5*iqr) | (df[col] > q3+1.5*iqr), list(dict.fromkeys(identificacao + [col]))].copy()
        selecionados['variavel'] = col
        selecionados['valor'] = selecionados[col]
        extremos.append(selecionados[identificacao + ['variavel', 'valor']])
    salvar_tabela(pd.concat(extremos, ignore_index=True), tabelas, 'valores_atipicos_iqr')
    for col in [LULA, ADVERSARIOS]:
        for ordem, metodo in [('ganhos', 'nlargest'), ('perdas', 'nsmallest')]:
            ranking = getattr(df, metodo)(10, col)[identificacao + [col]]
            salvar_tabela(ranking, tabelas, f'ranking_{ordem}_{col}')

    histograma(df, RENDA, graficos, 'histograma_renda', 'Distribuição da renda municipal', ROTULOS[RENDA])
    for col in VARIACOES:
        histograma(df, col, graficos, f'histograma_{col}', f'Distribuição da variação — {ROTULOS[col]}', 'Variação (p.p.)')
        dispersao(df, col, graficos)
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.boxplot(df[RENDA], vert=False)
    ax.set(title='Distribuição da renda municipal — boxplot', xlabel=ROTULOS[RENDA], yticks=[])
    salvar_grafico(fig, graficos, 'boxplot_renda')
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.boxplot([df[c] for c in VARIACOES], vert=False)
    ax.set_yticks([1, 2, 3], [ROTULOS[c] for c in VARIACOES])
    ax.axvline(0, color='gray', linewidth=1)
    ax.set(title='Variação eleitoral — boxplots', xlabel='Variação (p.p.)')
    salvar_grafico(fig, graficos, 'boxplot_variacoes')
    barras_grupos(faixas, 'quintil', graficos, 'variacao_por_faixa_renda', 'Variação eleitoral por quintil de renda')
    barras_grupos(regioes, 'regiao', graficos, 'variacao_por_regiao', 'Variação eleitoral por região')
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(correlacao, vmin=-1, vmax=1, cmap='coolwarm')
    nomes = ['Renda', 'Lula', 'Jair → Flávio', 'Demais']
    ax.set_xticks(range(4), nomes, rotation=25, ha='right')
    ax.set_yticks(range(4), nomes)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f'{correlacao.iloc[i,j]:.2f}', ha='center', va='center', color='white' if abs(correlacao.iloc[i,j]) > .65 else 'black')
    fig.colorbar(im, ax=ax, label='Pearson (r)')
    ax.set_title('Matriz de correlação')
    salvar_grafico(fig, graficos, 'matriz_correlacao')

    linhas = [f'Municípios: {len(df)} | UFs: {df.uf.nunique()}', '',
              'Estatísticas descritivas:', descritiva.round(4).to_string(), '',
              'Correlação de Pearson com a renda:', correlacao.loc[RENDA, VARIACOES].round(4).to_string(), '',
              'Resumo por quintil (média municipal, peso igual por município):',
              faixas[['quintil', 'municipios', 'renda_min', 'renda_max', 'variacao_lula_media_pp', 'variacao_adversarios_media_pp', 'variacao_demais_media_pp']].round(3).to_string(index=False), '',
              'Os percentuais agregados são ponderados pelos votos válidos de cada ano.',
              'Valores atípicos foram sinalizados, mas não removidos.',
              'A análise é descritiva: não estabelece causalidade nem substitui a regressão.',
              'A consistência interna não confirma a origem oficial ou o turno dos dados; o CSV consolidado não contém NR_TURNO.']
    texto = '\n'.join(linhas)
    (saida / 'resumo_exploratorio.txt').write_text(texto, encoding='utf-8')
    print(texto)
    print(f'\nResultados salvos em: {saida}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=RAIZ / 'dados' / 'processados' / 'base_consolidada.csv')
    parser.add_argument('--saida', type=Path, default=RAIZ / 'resultados')
    args = parser.parse_args()
    if not args.base.is_file():
        parser.error(f'Arquivo não encontrado: {args.base}')
    analisar(carregar_base(args.base), args.saida)


if __name__ == '__main__':
    main()
