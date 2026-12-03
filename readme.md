# Renda municipal e votação presidencial — 2022 e 2026

Projeto acadêmico da disciplina de Análise de Dados para investigar a relação entre renda municipal e mudança na votação presidencial entre os primeiros turnos das eleições de 2022 e 2026.

## Objetivo

Analisar como o rendimento domiciliar mensal per capita dos municípios brasileiros está associado à variação da participação eleitoral dos candidatos entre as duas eleições.

A comparação considera:

- Lula em 2022 e Lula em 2026.
- Jair Bolsonaro em 2022 e Flávio Bolsonaro em 2026, como candidaturas distintas.

A unidade de análise é o município, não o eleitor individual. Cada município recebe o mesmo peso nas regressões.

## Técnica escolhida

Foram ajustados dois modelos de regressão linear simples:

- Variável explicativa (X): rendimento domiciliar mensal per capita do município em 2022.
- Variável-resposta (Y1): variação da participação de Lula nos votos válidos entre 2022 e 2026, em pontos percentuais.
- Variável-resposta (Y2): diferença entre a participação de Flávio Bolsonaro em 2026 e Jair Bolsonaro em 2022, em pontos percentuais.

Os modelos estimados utilizam `renda_100 = renda_per_capita_2022 / 100`, para interpretar os coeficientes em pontos percentuais por R$ 100:

```text
variacao_lula_pp = intercepto_1 + coeficiente_1 × renda_100 + erro_1
variacao_adversarios_pp = intercepto_2 + coeficiente_2 × renda_100 + erro_2
```

As variações são calculadas como:

```text
variacao_lula_pp = percentual_lula_2026 - percentual_lula_2022
variacao_adversarios_pp = percentual_flavio_2026 - percentual_jair_2022
variacao_demais_pp = percentual_demais_2026 - percentual_demais_2022
```

A regressão investiga associação estatística, não causalidade. O identificador `adversarios` refere-se exclusivamente à comparação entre Jair Bolsonaro (2022) e Flávio Bolsonaro (2026), e não ao conjunto dos demais candidatos. Estes são representados por `demais` e analisados descritivamente.

## Bases de dados

### Renda municipal — Censo 2022

Arquivo:

```text
Censo 2022 - Rendimento domiciliar mensal per capita - Municípios.csv
```

Fonte: https://censo2010.ibge.gov.br/panorama/mapas.html?tema=rend_dom_per_capita&recorte=N6 

Características identificadas na inspeção:

- Tamanho aproximado: 175 KB.
- Codificação compatível com UTF-8.
- Separador: ponto e vírgula (`;`).
- Quantidade de colunas: 4.
- Valores monetários no formato brasileiro, como `1.180,2`.

Colunas:

| Coluna original | Nome padronizado | Finalidade |
|---|---|---|
| Municípios | municipio | Identificação e apresentação |
| Código municipal | codigo_ibge | Cruzamento por código IBGE |
| UF | uf | Identificação do estado |
| R$ | renda_per_capita_2022 | Indicador socioeconômico |

Ainda é necessário confirmar e registrar na documentação da fonte se a variável exportada corresponde ao rendimento médio ou mediano. O cabeçalho `R$` não contém essa informação.

### Votação municipal — TSE

Arquivos:

```text
votacao_candidato_munzona_2022_BRASIL.csv
votacao_candidato_munzona_2026_BRASIL.csv
```

Fontes:

https://dadosabertos.tse.jus.br/dataset/resultados-2022/resource/40fdcf49-256a-4c81-87cf-711545bd1528
https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_candidato_munzona/votacao_candidato_munzona_2026.zip

Características identificadas na inspeção:

- Arquivos com vários gigabytes.
- Codificação compatível com Windows-1252 (`cp1252`).
- Separador: ponto e vírgula (`;`).
- Quantidade de colunas: 50 em cada arquivo.
- Cabeçalhos iguais nos dois anos.
- Registros organizados por candidatura, município e zona eleitoral, com outras dimensões que precisarão ser conferidas.

Os arquivos são processados em blocos para evitar o carregamento integral em memória.

## Colunas eleitorais selecionadas

São mantidas 16 colunas de cada arquivo do TSE.

### Seleção e identificação da eleição

| Coluna | Finalidade |
|---|---|
| ANO_ELEICAO | Identificar e validar o ano |
| NM_TIPO_ELEICAO | Selecionar a eleição ordinária |
| CD_ELEICAO | Conferir o identificador da eleição |
| NR_TURNO | Selecionar o primeiro turno |
| DS_CARGO | Selecionar o cargo de presidente |

### Localização

| Coluna | Finalidade |
|---|---|
| SG_UF | Identificar a unidade da Federação |
| CD_MUNICIPIO | Identificar o município no TSE |
| NM_MUNICIPIO | Apresentar e conferir o nome do município |
| NR_ZONA | Conferir e agregar a votação das zonas |

### Candidatura

| Coluna | Finalidade |
|---|---|
| SQ_CANDIDATO | Identificar a candidatura dentro da eleição |
| NR_CANDIDATO | Conferir o número do candidato |
| NM_URNA_CANDIDATO | Apresentar os resultados |

O identificador `SQ_CANDIDATO` não será utilizado para vincular candidaturas de anos diferentes.

### Votação e auditoria

| Coluna | Finalidade |
|---|---|
| QT_VOTOS_NOMINAIS_VALIDOS | Construir os indicadores de votação válida |
| QT_VOTOS_NOMINAIS | Conferir diferenças em relação aos votos válidos |
| NM_TIPO_DESTINACAO_VOTOS | Verificar as categorias de destinação |
| ST_VOTO_EM_TRANSITO | Identificar e documentar o tratamento do voto em trânsito |

As colunas de auditoria são utilizadas para validar a preparação dos dados, não como entradas da regressão.

## Correspondência dos municípios

Os códigos municipais do TSE e do IBGE não serão associados diretamente.

É utilizada a tabela oficial de correspondência:

https://dadosabertos.tse.jus.br/dataset/codigos-oficiais-de-uf-e-municipios-segundo-o-tse-e-o-ibge

Fluxo de integração:

```text
CD_MUNICIPIO do TSE
        ↓
Correspondência TSE × IBGE
        ↓
Código municipal do IBGE
        ↓
Renda municipal
```

O nome do município é utilizado para conferência e apresentação, não como chave principal do cruzamento.

## Preparação dos dados

1. Inspecionar os arquivos brutos.
2. Padronizar nomes, códigos municipais e tipos de dados.
3. Converter a renda do formato brasileiro para valores numéricos.
4. Ler os arquivos eleitorais em blocos e selecionar eleições ordinárias, cargo de presidente e primeiro turno.
5. Manter todas as candidaturas no cálculo do total de votos válidos e restringir a análise às UFs brasileiras.
6. Agregar os votos por município e candidato.
7. Relacionar os códigos TSE aos códigos IBGE e integrar votação e renda.
8. Calcular os percentuais e as variações em pontos percentuais.

Os votos em trânsito, quando presentes, são mantidos no município de votação; a votação no exterior é excluída. A agregação verifica as candidaturas de interesse, a presença de mais de dois candidatos, a conservação dos votos válidos e a soma dos percentuais.

## Execução

Instalar as dependências na raiz do projeto:

```bash
python -m pip install pandas numpy matplotlib statsmodels
```

Caso o `requirements.txt` contenha essas dependências, pode-se utilizar `python -m pip install -r requirements.txt`.

Manter os quatro arquivos originais em `dados/brutos/`, incluindo `municipio_tse_ibge.csv`, e executar, na raiz do projeto:

```bash
python limpeza_renda.py
python limpeza_municipios.py
python limpeza_votacao.py
python agregacao_votacao.py
python integracao_dados.py
python analise_exploratoria.py
python regressao_linear.py
```

Os scripts de análise também aceitam os argumentos opcionais `--base` e `--saida` para definir o CSV consolidado e a pasta de resultados.

Os arquivos processados são armazenados em `dados/processados/`. O script `inspecao_dados.py` permite inspecionar as bases originais sem alterá-las.

## Base analítica consolidada

O arquivo `dados/processados/base_consolidada.csv` contém 5.570 municípios e 21 colunas. Na versão examinada, não há valores ausentes nem códigos IBGE duplicados.

```text
municipio
codigo_ibge
uf
renda_per_capita_2022
votos_lula_2022
votos_jair_2022
votos_demais_2022
votos_validos_2022
percentual_lula_2022
percentual_jair_2022
percentual_demais_2022
votos_lula_2026
votos_flavio_2026
votos_demais_2026
votos_validos_2026
percentual_lula_2026
percentual_flavio_2026
percentual_demais_2026
variacao_lula_pp
variacao_adversarios_pp
variacao_demais_pp
```

Os percentuais utilizam como denominador todos os votos válidos para presidente no primeiro turno de cada município e ano, incluindo os demais candidatos. Votos brancos e nulos não integram esse denominador.

As três participações somam 100% em cada ano, e suas variações somam zero (salvo diferenças de arredondamento). As variações de Lula e dos adversários não são necessariamente inversas.

A análise utiliza municípios presentes nas três bases principais. A auditoria de exclusões deve ser consultada para identificar diferenças de cobertura. A definição exata do indicador de renda e a comparabilidade territorial permanecem pendentes de confirmação.

## Análise exploratória

O script `analise_exploratoria.py` valida a consistência interna da base, calcula estatísticas descritivas, correlações de Pearson e Spearman, distribuições, rankings, comparações por UF e região e quintis de renda. Os valores atípicos são identificados pelo intervalo interquartil (1,5 × IQR), sem exclusão automática.

### Estatísticas descritivas

| Indicador | Renda (R$) | Lula (p.p.) | Jair → Flávio (p.p.) | Demais (p.p.) |
|---|---:|---:|---:|---:|
| Média | 1.211,59 | -5,92 | +5,88 | +0,03 |
| Mediana | 1.182,54 | -5,50 | +5,57 | -0,19 |
| Desvio padrão | 493,34 | 3,30 | 2,99 | 2,24 |
| Mínimo | 288,65 | -24,53 | -6,69 | -13,56 |
| Máximo | 4.299,91 | +7,79 | +22,07 | +25,98 |

### Participação eleitoral

| Comparação | Média municipal 2022 | Média municipal 2026 | Variação média (p.p.) | Variação agregada (p.p.) |
|---|---:|---:|---:|---:|
| Lula | 54,36% | 48,44% | -5,92 | -3,28 |
| Jair → Flávio Bolsonaro | 39,43% | 45,32% | +5,88 | +3,84 |
| Demais | 6,21% | 6,24% | +0,03 | -0,56 |

A média municipal atribui peso igual a cada município. A participação agregada é calculada pela soma dos votos dos candidatos dividida pela soma dos votos válidos dos municípios incluídos, separadamente em cada ano. Nenhuma dessas medidas deve ser confundida automaticamente com o resultado nacional oficial.

### Quintis de renda

Cada grupo contém 1.114 municípios nesta base.

| Quintil | Renda mínima (R$) | Renda máxima (R$) | Lula (p.p.) | Jair → Flávio (p.p.) | Demais (p.p.) |
|---|---:|---:|---:|---:|---:|
| Q1 | 288,65 | 735,09 | -4,112 | +4,977 | -0,865 |
| Q2 | 735,11 | 982,06 | -5,013 | +5,320 | -0,307 |
| Q3 | 982,10 | 1.327,63 | -6,777 | +6,219 | +0,558 |
| Q4 | 1.328,20 | 1.603,19 | -7,096 | +6,451 | +0,645 |
| Q5 | 1.603,31 | 4.299,91 | -6,582 | +6,444 | +0,138 |

As médias indicam associação entre renda e variação eleitoral, mas a mudança de comportamento no último quintil sugere que a relação não é perfeitamente linear.

### Correlações com a renda

| Variável | Pearson | Spearman |
|---|---:|---:|
| `variacao_lula_pp` | -0,2617 | -0,3128 |
| `variacao_adversarios_pp` | +0,1817 | +0,1926 |
| `variacao_demais_pp` | +0,1431 | +0,2150 |

Pearson mede associação linear; Spearman mede associação monotônica com base nos postos. As associações dos dois modelos principais são relativamente fracas.

## Regressão linear simples

O script `regressao_linear.py` ajusta dois modelos por mínimos quadrados ordinários (OLS), com intercepto e erros-padrão robustos HC3. Os modelos utilizam 5.570 observações cada, sem exclusão de municípios atípicos.

Equações estimadas (X = renda per capita em centenas de reais):

```text
Lula:                 Y estimado = -3,7952 - 0,1751 × X
Jair → Flávio:        Y estimado =  4,5480 + 0,1101 × X
```

### Resultados dos modelos

| Indicador | Lula | Jair → Flávio Bolsonaro |
|---|---:|---:|
| Observações | 5.570 | 5.570 |
| Intercepto | -3,7952 | +4,5480 |
| Coeficiente (p.p. por R$ 100) | -0,1751 | +0,1101 |
| Erro-padrão HC3 | 0,01005 | 0,00865 |
| IC 95% do coeficiente | [-0,1948; -0,1554] | [0,0932; 0,1271] |
| P-valor HC3 | 5,94e-68 | 4,00e-37 |
| R² | 0,06846 | 0,03301 |
| R² ajustado | 0,06830 | 0,03284 |
| RMSE (p.p.) | 3,1853 | 2,9399 |

A cada R$ 100 adicionais de renda, o modelo estima uma variação 0,1751 p.p. mais negativa para Lula e 0,1101 p.p. mais positiva na comparação Jair–Flávio. Os modelos explicam, respectivamente, 6,85% e 3,30% da variabilidade observada. A significância dos coeficientes sob as hipóteses de inferência adotadas não implica elevada capacidade explicativa nem causalidade.

### Diagnóstico e análise de sensibilidade

| Diagnóstico | Lula (p-valor) | Jair → Flávio (p-valor) |
|---|---:|---:|
| Breusch–Pagan | 2,89e-19 | 5,78e-17 |
| Jarque–Bera | 1,12e-134 | 1,60e-94 |
| Ramsey RESET (HC3) | 2,78e-37 | 1,54e-15 |

Os testes indicam heterocedasticidade, rejeição da normalidade dos resíduos e indícios de inadequação da forma linear. HC3 reduz o problema da inferência sob heterocedasticidade, mas não corrige a forma funcional nem eventual dependência espacial.

A distância de Cook utiliza 4/n como limite de triagem de observações influentes:

| Indicador | Lula | Jair → Flávio |
|---|---:|---:|
| Municípios sinalizados | 290 | 302 |
| Municípios na análise de sensibilidade | 5.280 | 5.268 |
| Coeficiente sem sinalizados | -0,2152 | +0,1209 |
| R² sem sinalizados | 11,14% | 4,45% |

O sinal dos coeficientes permanece o mesmo na análise de sensibilidade. Os resultados principais preservam a base completa; a exclusão exploratória não constitui justificativa para remover municípios válidos.

## Estrutura do projeto

```text
tad-2026.2-final/
├── dados/
│   ├── brutos/
│   └── processados/
│       ├── renda_municipal.csv
│       ├── correspondencia_municipios.csv
│       ├── votacao_2022.csv
│       ├── votacao_2026.csv
│       ├── votacao_municipal_2022.csv
│       ├── votacao_municipal_2026.csv
│       ├── municipios_excluidos.csv
│       └── base_consolidada.csv
├── resultados/
│   ├── graficos/
│   ├── tabelas/
│   ├── modelos/
│   └── resumo_exploratorio.txt
├── inspecao_dados.py
├── limpeza_renda.py
├── limpeza_municipios.py
├── limpeza_votacao.py
├── agregacao_votacao.py
├── integracao_dados.py
├── analise_exploratoria.py
├── regressao_linear.py
├── requirements.txt
├── .gitignore
└── readme.md
```

### Resultados gerados

A análise exploratória gera 12 gráficos, 12 tabelas CSV e um resumo textual. A regressão gera mais oito gráficos, três tabelas CSV e dois relatórios estatísticos.

| Diretório ou arquivo | Conteúdo |
|---|---|
| `resultados/graficos/` | Histogramas, boxplots, dispersões, matriz de correlação, comparações por quintil e região, retas de regressão, resíduos, Q-Q e distância de Cook |
| `resultados/tabelas/` | Estatísticas descritivas, correlações, resumos por renda, região e UF, votação geral, rankings e valores atípicos |
| `resultados/modelos/resumo_regressoes.csv` | Indicadores dos dois modelos, testes e análise de sensibilidade |
| `resultados/modelos/diagnostico_lula.csv` | Diagnóstico por município do modelo Lula |
| `resultados/modelos/diagnostico_adversarios.csv` | Diagnóstico por município da comparação Jair–Flávio |
| `resultados/modelos/modelo_lula.txt` | Relatório OLS do modelo Lula |
| `resultados/modelos/modelo_adversarios.txt` | Relatório OLS do modelo Jair–Flávio |
| `resultados/resumo_exploratorio.txt` | Síntese das estatísticas exploratórias |

Os nomes `adversarios` são preservados para manter compatibilidade com os scripts existentes. As tabelas exploratórias usam ponto e vírgula como separador e vírgula decimal; as tabelas dos modelos e os dados processados usam vírgula como separador e ponto decimal.

## Conclusão preliminar

Na base analisada, a renda municipal apresenta associação negativa com a variação da participação eleitoral de Lula e associação positiva com a diferença entre as participações de Jair Bolsonaro e Flávio Bolsonaro. Embora os coeficientes sejam estatisticamente significativos sob as condições adotadas, a renda isoladamente explica uma pequena parcela da variabilidade eleitoral. Os diagnósticos indicam limitações da forma linear e reforçam a necessidade de interpretar os resultados como associações descritivas, e não como efeitos causais.

## Limitações

- A renda é referente a 2022, não a 2026; a definição exata do indicador exportado ainda precisa ser confirmada na fonte.
- O indicador municipal não representa a renda individual dos eleitores; não é possível identificar transferências individuais de votos.
- Jair e Flávio Bolsonaro são candidaturas de pessoas distintas.
- A análise atribui peso igual aos municípios, independentemente da população ou do eleitorado.
- A comparabilidade territorial deve ser investigada, inclusive eventuais mudanças de limites e municípios novos; a presença do mesmo código não garante limites idênticos.
- Os modelos possuem baixo R² e diagnósticos de heterocedasticidade, não normalidade e possível inadequação funcional.
- HC3 não corrige dependência espacial; a autocorrelação entre municípios não foi testada.
- Os números apresentados foram obtidos dos CSVs fornecidos para o projeto. A validação interna não comprova a origem oficial nem o turno da base consolidada, que não contém `NR_TURNO`; é necessário conferir os arquivos eleitorais filtrados e as fontes originais.
- PIB per capita não equivale ao rendimento domiciliar per capita.
- Associação estatística não estabelece causalidade.

## Ferramentas

- Python e biblioteca padrão `csv` para inspeção inicial.
- pandas para preparação, integração e análise tabular.
- NumPy para operações numéricas e validações.
- Matplotlib para gráficos.
- statsmodels para regressões OLS, inferência robusta e diagnósticos.

## Situação do projeto

- [x] Inspeção e limpeza das bases.
- [x] Adequação ao primeiro turno, agregação e integração municipal.
- [x] Validação interna da base consolidada.
- [x] Análise exploratória e comparações por renda e região.
- [x] Regressões lineares e diagnóstico estatístico.
- [x] Análise de sensibilidade das observações influentes.
- [ ] Conferência da definição do indicador de renda e das fontes eleitorais originais.
- [ ] Verificação da comparabilidade territorial e discussão da dependência espacial.
- [ ] Interpretação final, relatório acadêmico e apresentação.
