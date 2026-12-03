"""Regressões lineares simples: renda municipal e variação eleitoral.
Execute: python regressao_linear.py
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset
from statsmodels.stats.stattools import jarque_bera

RAIZ = Path(__file__).resolve().parent
RENDA = 'renda_per_capita_2022'
MODELOS = {'lula': ('variacao_lula_pp', 'Lula'),
           'adversarios': ('variacao_adversarios_pp', 'Jair (2022) / Flávio (2026)')}


def carregar_base(caminho):
    df = pd.read_csv(caminho, encoding='utf-8-sig', dtype={'codigo_ibge': str})
    cols = ['codigo_ibge', 'municipio', 'uf', RENDA, *[v[0] for v in MODELOS.values()]]
    if not set(cols).issubset(df.columns):
        raise ValueError('Colunas obrigatórias ausentes.')
    if df[cols].isna().any().any() or df['codigo_ibge'].duplicated().any():
        raise ValueError('Valores ausentes ou municípios duplicados.')
    df[cols[3:]] = df[cols[3:]].apply(pd.to_numeric, errors='raise')
    if len(df) < 4 or not np.isfinite(df[cols[3:]].to_numpy()).all() or (df[RENDA] <= 0).any():
        raise ValueError('Base insuficiente ou valores inválidos.')
    if df[RENDA].nunique() < 2:
        raise ValueError('A renda não apresenta variação.')
    return df


def ajustar(df, variavel):
    # Escala de R$ 100: o coeficiente já sai em p.p. por R$ 100.
    x = sm.add_constant(pd.DataFrame({'renda_100': df[RENDA] / 100}), has_constant='add')
    return sm.OLS(df[variavel], x).fit(cov_type='HC3')


def salvar_figura(fig, pasta, nome):
    fig.tight_layout()
    fig.savefig(pasta / f'{nome}.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def analisar_modelo(df, chave, variavel, rotulo, pasta, graficos):
    modelo = ajustar(df, variavel)
    influencia = modelo.get_influence()
    cook = influencia.cooks_distance[0]
    n = len(df)
    limite = 4 / n
    sinalizados = cook > limite
    bp = het_breuschpagan(modelo.resid, modelo.model.exog)
    jb = jarque_bera(modelo.resid)
    reset = linear_reset(modelo, power=2, use_f=True, cov_type='HC3')
    ic = modelo.conf_int().loc['renda_100']
    resumo = dict(modelo=chave, municipios=n, intercepto=modelo.params['const'],
                  coeficiente_pp_por_100_reais=modelo.params['renda_100'],
                  erro_padrao_hc3=modelo.bse['renda_100'], p_valor_hc3=modelo.pvalues['renda_100'],
                  ic95_inferior=ic.iloc[0], ic95_superior=ic.iloc[1], r2=modelo.rsquared,
                  r2_ajustado=modelo.rsquared_adj, rmse_pp=np.sqrt(np.mean(modelo.resid**2)),
                  breusch_pagan_p=bp[1], jarque_bera_p=jb[1], reset_p=float(reset.pvalue),
                  cook_limite=limite, municipios_sinalizados=int(sinalizados.sum()))
    # Sensibilidade, não exclusão da análise principal.
    reduzida = df.loc[~sinalizados]
    if len(reduzida) >= 4 and reduzida[RENDA].nunique() > 1:
        sens = ajustar(reduzida, variavel)
        resumo.update(n_sensibilidade=len(reduzida), coeficiente_sensibilidade=sens.params['renda_100'], r2_sensibilidade=sens.rsquared)
    diagnostico = df[['codigo_ibge', 'municipio', 'uf', RENDA, variavel]].copy()
    diagnostico['valor_ajustado'] = modelo.fittedvalues
    diagnostico['residuo'] = modelo.resid
    diagnostico['alavancagem'] = influencia.hat_matrix_diag
    diagnostico['distancia_cook'] = cook
    diagnostico['cook_sinalizado'] = sinalizados
    diagnostico.sort_values('distancia_cook', ascending=False).to_csv(pasta / f'diagnostico_{chave}.csv', index=False, encoding='utf-8-sig')
    (pasta / f'modelo_{chave}.txt').write_text(modelo.summary().as_text(), encoding='utf-8')
    ordem = np.argsort(df[RENDA].to_numpy())
    pred = modelo.get_prediction().summary_frame(alpha=.05)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(df[RENDA], df[variavel], s=9, alpha=.22)
    ax.plot(df[RENDA].iloc[ordem], modelo.fittedvalues.iloc[ordem], label='Ajuste linear')
    ax.fill_between(df[RENDA].to_numpy()[ordem], pred['mean_ci_lower'].to_numpy()[ordem], pred['mean_ci_upper'].to_numpy()[ordem], alpha=.25, label='IC 95% da média (HC3)')
    ax.set(xlabel='Renda domiciliar per capita (R$)', ylabel='Variação eleitoral (p.p.)', title=f'Regressão linear — {rotulo}')
    ax.legend(); salvar_figura(fig, graficos, f'regressao_{chave}')
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(modelo.fittedvalues, modelo.resid, s=9, alpha=.25)
    ax.axhline(0, linestyle='--'); ax.set(xlabel='Valores ajustados (p.p.)', ylabel='Resíduos (p.p.)', title=f'Resíduos versus ajustados — {rotulo}')
    salvar_figura(fig, graficos, f'residuos_{chave}')
    fig = sm.qqplot(modelo.resid, line='s'); fig.axes[0].set_title(f'Q-Q dos resíduos — {rotulo}')
    salvar_figura(fig, graficos, f'qqplot_{chave}')
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(np.arange(n), cook, s=9, alpha=.4); ax.axhline(limite, linestyle='--', label='4/n (triagem)')
    ax.set(xlabel='Índice do município', ylabel='Distância de Cook', title=f'Influência — {rotulo}'); ax.legend()
    salvar_figura(fig, graficos, f'cook_{chave}')
    return resumo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=RAIZ / 'dados/processados/base_consolidada.csv')
    parser.add_argument('--saida', type=Path, default=RAIZ / 'resultados')
    args = parser.parse_args()
    pasta = args.saida / 'modelos'; graficos = args.saida / 'graficos'
    pasta.mkdir(parents=True, exist_ok=True); graficos.mkdir(parents=True, exist_ok=True)
    df = carregar_base(args.base)
    resultados = pd.DataFrame([analisar_modelo(df, chave, variavel, rotulo, pasta, graficos) for chave, (variavel, rotulo) in MODELOS.items()])
    resultados.to_csv(pasta / 'resumo_regressoes.csv', index=False, encoding='utf-8-sig')
    print(resultados.to_string(index=False))
    print('\nCada município tem peso igual. HC3 corrige heterocedasticidade, não dependência espacial. Associação não implica causalidade.')
    print(f'Resultados salvos em {args.saida}')


if __name__ == '__main__':
    main()
