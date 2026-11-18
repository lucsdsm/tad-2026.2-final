# Renda municipal e votação presidencial — 2022 e 2026

Projeto acadêmico da disciplina de Análise de Dados para investigar a relação entre renda municipal e mudança na votação presidencial entre os segundos turnos das eleições de 2022 e 2026.

## Objetivo

Analisar como o rendimento domiciliar mensal per capita dos municípios brasileiros está associado à variação da participação eleitoral dos candidatos entre as duas eleições.

A comparação considera:

- Lula em 2022 e Lula em 2026.
- Jair Bolsonaro em 2022 e Flávio Bolsonaro em 2026, como candidaturas distintas.

A unidade de análise será o município, não o eleitor individual.

## Técnica escolhida

Será utilizada regressão linear simples:

- Variável explicativa (X): rendimento domiciliar mensal per capita do município em 2022.
- Variável-resposta (y): variação da participação de Lula nos votos válidos entre 2022 e 2026, em pontos percentuais.

O modelo inicial será:

```text
variacao_lula_pp = intercepto + coeficiente × renda_per_capita_2022 + erro
```

A variação será calculada como:

```text
variacao_lula_pp = percentual_lula_2026 - percentual_lula_2022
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

| Coluna original | Nome planejado | Finalidade |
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

Os arquivos serão processados em blocos para evitar o carregamento integral em memória.

## Colunas eleitorais selecionadas

Serão mantidas inicialmente 16 colunas de cada arquivo do TSE.

### Seleção e identificação da eleição

| Coluna | Finalidade |
|---|---|
| ANO_ELEICAO | Identificar e validar o ano |
| NM_TIPO_ELEICAO | Selecionar a eleição ordinária |
| CD_ELEICAO | Conferir o identificador da eleição |
| NR_TURNO | Selecionar o segundo turno |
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

Será utilizada a tabela oficial de correspondência:

https://dadosabertos.tse.jus.br/dataset/codigos-oficiais-de-uf-e-municipios-segundo-o-tse-e-o-ibge

Fluxo previsto:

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

## Preparação planejada

1. Confirmar o indicador de renda exportado.
2. Padronizar nomes de colunas e tipos de dados.
3. Converter os valores monetários do formato brasileiro para valores numéricos.
4. Preservar os códigos municipais como texto.
5. Ler os arquivos eleitorais em blocos.
6. Selecionar a eleição ordinária, o cargo de presidente e o segundo turno.
7. Conferir as candidaturas e categorias presentes nos arquivos.
8. Definir e documentar o tratamento de votos em trânsito e votação no exterior.
9. Agregar os votos por município e candidato.
10. Relacionar os códigos municipais do TSE aos códigos do IBGE.
11. Cruzar votação e renda, identificando registros sem correspondência.
12. Calcular os percentuais e suas variações.
13. Realizar a análise exploratória e ajustar a regressão.

## Estrutura planejada da base analítica

Cada linha representará um município.

```text
codigo_ibge
municipio
uf
renda_per_capita_2022
percentual_lula_2022
percentual_jair_2022
percentual_lula_2026
percentual_flavio_2026
variacao_lula_pp
variacao_adversarios_pp
```

Os percentuais serão calculados sobre o total de votos válidos para presidente no segundo turno de cada ano e município.

Os nomes das candidaturas serão conferidos nos dados antes da construção dessas colunas.

## Análises previstas

- Identificação dos municípios com maiores ganhos e perdas de participação eleitoral.
- Comparação dos resultados entre faixas de renda municipal.
- Gráfico de dispersão de renda versus variação eleitoral.
- Ajuste e avaliação de regressão linear.
- Comparação entre média dos percentuais municipais e percentual calculado pela soma dos votos de cada grupo.

## Limitações

- A renda utilizada é referente a 2022, não a 2026.
- Renda média municipal não representa a renda individual de cada eleitor.
- Não será possível identificar quem mudou de candidato.
- A comparação entre Jair Bolsonaro e Flávio Bolsonaro envolve pessoas diferentes.
- Associação entre renda e votação não demonstra causalidade.
- Diferenças territoriais e municípios sem correspondência precisarão ser verificados.
- PIB per capita não será tratado como equivalente à renda domiciliar per capita.

## Ferramentas

- Python.
- Biblioteca padrão `csv` para inspeção inicial.
- pandas para as etapas planejadas de tratamento.