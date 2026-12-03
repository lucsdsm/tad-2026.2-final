# Resumo exploratório

Municípios: 5570 | UFs: 27

## Estatísticas descritivas

```text
                          count       mean       std       min       25%        50%        75%        max
renda_per_capita_2022    5570.0  1211.5871  493.3379  288.6500  772.3900  1182.5400  1520.3575  4299.9100
variacao_lula_pp         5570.0    -5.9162    3.3006  -24.5328   -7.8661    -5.4954    -3.6612     7.7898
variacao_adversarios_pp  5570.0     5.8822    2.9900   -6.6917    3.8889     5.5694     7.6422    22.0716
variacao_demais_pp       5570.0     0.0340    2.2388  -13.5648   -1.0157    -0.1866     0.6218    25.9810
```

## Correlação de Pearson com a renda

```text
variacao_lula_pp          -0.2617
variacao_adversarios_pp    0.1817
variacao_demais_pp         0.1431
```

## Resumo por quintil (média municipal, peso igual por município)

```text
quintil  municipios  renda_min  renda_max  variacao_lula_media_pp  variacao_adversarios_media_pp  variacao_demais_media_pp
     Q1        1114     288.65     735.09                  -4.112                          4.977                    -0.865
     Q2        1114     735.11     982.06                  -5.013                          5.320                    -0.307
     Q3        1114     982.10    1327.63                  -6.777                          6.219                     0.558
     Q4        1114    1328.20    1603.19                  -7.096                          6.451                     0.645
     Q5        1114    1603.31    4299.91                  -6.582                          6.444                     0.138
```

Os percentuais agregados são ponderados pelos votos válidos de cada ano.  
Valores atípicos foram sinalizados, mas não removidos.  
A análise é descritiva: não estabelece causalidade nem substitui a regressão.  
A consistência interna não confirma a origem oficial ou o turno dos dados; o CSV consolidado não contém NR_TURNO.  
