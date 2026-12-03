# Renda municipal e votação presidencial — 2022 e 2026

Projeto acadêmico da disciplina de Análise de Dados para investigar a relação entre renda municipal e mudança na votação presidencial entre os primeiros turnos das eleições de 2022 e 2026.

## Objetivo

Analisar como o rendimento domiciliar mensal per capita dos municípios brasileiros está associado à variação da participação eleitoral dos candidatos entre as duas eleições.

A comparação considera:

- Lula em 2022 e Lula em 2026.
- Jair Bolsonaro em 2022 e Flávio Bolsonaro em 2026, como candidaturas distintas.

A unidade de análise será o município, não o eleitor individual.

## Técnica escolhida

Serão ajustados dois modelos de regressão linear simples:

- Variável explicativa (X): rendimento domiciliar mensal per capita do município em 2022.
- Variável-resposta (Y1): variação da participação de Lula nos votos válidos entre 2022 e 2026, em pontos percentuais.
- Variável-resposta (Y2): diferença entre a participação de Flávio Bolsonaro em 2026 e Jair Bolsonaro em 2022, em pontos percentuais.

Os modelos serão:

```text
variacao_lula_pp = intercepto_1 + coeficiente_1 × renda_per_capita_2022 + erro_1
variacao_adversarios_pp = intercepto_2 + coeficiente_2 × renda_per_capita_2022 + erro_2
```

As variações serão calculadas como:

```text
variacao_lula_pp = percentual_lula_2026 - percentual_lula_2022
variacao_adversarios_pp = percentual_flavio_2026 - percentual_jair_2022
variacao_demais_pp = percentual_demais_2026 - percentual_demais_2022
```

A regressão investigará associação estatística, não causalidade.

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

Antes da análise, será necessário confirmar e registrar na documentação da fonte se a variável exportada corresponde ao rendimento médio ou mediano. O cabeçalho `R$` não contém essa informação.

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

As colunas de auditoria serão utilizadas para validar a preparação dos dados, não como entradas da regressão.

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

O nome do município será utilizado para conferência e apresentação, não como chave principal do cruzamento.

## Preparação dos dados

1. Inspecionar os arquivos brutos.
2. Padronizar nomes, códigos municipais e tipos de dados.
3. Converter a renda do formato brasileiro para valores numéricos.
4. Ler os arquivos eleitorais em blocos e selecionar eleições ordinárias, cargo de presidente e primeiro turno.
5. Manter todas as candidaturas no cálculo do total de votos válidos e restringir a análise às UFs brasileiras.
6. Agregar os votos por município e candidato.
7. Relacionar os códigos TSE aos códigos IBGE e integrar votação e renda.
8. Calcular os percentuais e as variações em pontos percentuais.

## Execução

Instalar as dependências com `pip install pandas`. Manter os arquivos originais em `dados/brutos/` e executar, na raiz do projeto:

```bash
python limpeza_renda.py
python limpeza_municipios.py
python limpeza_votacao.py
python agregacao_votacao.py
python integracao_dados.py
```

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

## Análises previstas

- Identificação dos municípios com maiores ganhos e perdas de participação eleitoral.
- Comparação dos resultados entre faixas de renda municipal.
- Gráfico de dispersão de renda versus variação eleitoral.
- Ajuste e avaliação de dois modelos de regressão linear simples, com coeficientes, R² e diagnóstico de resíduos.
- Comparação entre média dos percentuais municipais e percentual calculado pela soma dos votos de cada grupo.

## Limitações

- A renda utilizada é referente a 2022, não a 2026.
- O indicador de renda municipal não representa a renda individual de cada eleitor.
- Não será possível identificar quem mudou de candidato.
- A comparação entre Jair Bolsonaro e Flávio Bolsonaro envolve pessoas diferentes.
- Associação entre renda e votação não demonstra causalidade.
- Diferenças territoriais e municípios sem correspondência precisarão ser verificados.
- PIB per capita não será tratado como equivalente à renda domiciliar per capita.

## Ferramentas

- Python.
- Biblioteca padrão `csv` para inspeção inicial.
- pandas para tratamento e integração.
- matplotlib, seaborn e statsmodels previstos para visualização e modelagem.