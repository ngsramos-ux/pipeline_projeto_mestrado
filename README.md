# Detecção de anomalias contábeis para priorização de auditorias em universidades federais

Repositório da pesquisa de mestrado de Nelson G. S. Ramos no Mestrado Profissional em Controle da Administração Pública do Instituto Serzedello Corrêa (ISC/TCU), Linha 2 (Tecnologias para Inovação do Controle Governamental), sob orientação do Prof. Dr. Remis Balaniuk.

A pesquisa usa os dados das próprias demonstrações contábeis para ordenar as universidades federais segundo a atipicidade do seu comportamento contábil em relação às pares, tomada como sinal de risco de distorção, sem depender de casos de distorção previamente confirmados. O resultado é um critério de priorização para o planejamento de auditorias, que complementa a materialidade, e não constitui juízo de irregularidade.

## Problema de pesquisa

> Como o controle externo pode identificar, entre as universidades federais, aquelas com maior risco de distorção contábil, a partir dos dados das próprias demonstrações e sem casos de distorção previamente confirmados?

O universo são as 69 universidades federais relacionadas na Portaria-TCU nº 105/2026: 45 autarquias e 24 fundações.

## Premissas e hipóteses

As premissas são o ponto de partida, fundamentadas em normas e na literatura. As hipóteses são testadas com os dados.

| | Enunciado | Base ou teste |
| --- | --- | --- |
| **P1. Comparabilidade** | As universidades federais têm a mesma finalidade e o mesmo plano de contas, o que permite compará-las | Base: PCASP e homogeneidade da categoria |
| **P2. Desvio como sinal de risco** | Desvios relevantes em relação às pares, nos indicadores de risco, indicam maior risco, e não distorção comprovada | Base: NBC TA 315 e 520; Beneish (1999); Martins (2019) |
| **H1. Padrão comum** | As universidades federais apresentam indicadores contábeis com um padrão comum de comportamento, a partir do qual os desvios podem ser identificados | Teste: modelos com todos os indicadores e só com os que têm padrão comum |
| **H2. Detecção** | A ordenação por atipicidade aponta distorções injetadas com mais frequência do que a seleção por materialidade ou por regras simples | Teste: distorções de vários tipos e tamanhos inseridas em registros sem anomalia |

A comparabilidade (P1) permite buscar um padrão (H1). Havendo padrão, os desvios são sinais de risco (P2), e a H2 verifica se a ordenação os encontra. Confirmadas as hipóteses, a ordenação por atipicidade torna-se um critério de priorização que complementa a materialidade.

## Situação atual

O repositório está na **Versão 3**, em desenvolvimento no ramo `versao-3`. O ramo `main` e o [painel publicado](https://pipelineprojetomestrado-5fthcuwmapxgk5ymjo99wl.streamlit.app/) continuam na Versão 2 até a Versão 3 ficar pronta. A [apresentação de pré-qualificação](apresentacoes/2026-11-27_pre_qualificacao.pdf), feita em 27/11/2026, resume o estado atual do projeto.

| Etapa | Pasta | Situação |
| --- | --- | --- |
| 0. Extração | `00_extracao` | Concluída: 2016 a 2025 das 69 universidades, em zips anuais (45 autarquias, extraídas em novembro, e 24 fundações, extraídas em 11/12/2026) |
| 1. Conferência e consolidação | `01_conferencia_e_consolidacao` | Concluída em 11/12/2026 com as 69 universidades: conferência sem falhas e base consolidada gerada |
| 2. Indicadores | `02_indicadores` | Código, dicionário e notebook prontos. Falta rodar o notebook com as 69 universidades e guardar os resultados |
| 3. Protocolo de experimentos | `03_protocolo` | A fazer |
| 4. Modelagem | `04a` a `04d` | A fazer |
| 5. Avaliação | `05_avaliacao` | A fazer. O levantamento dos registros de controle pode começar em paralelo |
| 6. Resultado final | `06_resultado_final` | A fazer |
| 7. Painel | `07_painel` | A fazer. A Versão 2 continua publicada |

Cronograma previsto:

| Atividade | Período |
| --- | --- |
| Extração das fundações e protocolo | dez/2026 |
| Levantamento dos registros de controle | dez/2026 a mar/2027 |
| Modelagem e avaliação interna | jan/2027 |
| Qualificação | fev/2027 |
| Avaliação externa e escolha do desenho | mar a abr/2027 |
| Redação da dissertação | mar a jun/2027 |
| Defesa | Depois de jun/2027, em data a definir com o orientador |

## Visão geral do fluxo

As pastas são numeradas na ordem em que são usadas. Cada etapa só lê das pastas anteriores e só grava na própria pasta, de modo que a numeração mostra o caminho dos dados. Os quatro desenhos de modelagem (04a a 04d) são feitos em paralelo e por isso compartilham o mesmo número.

```mermaid
flowchart TD
    E0["00 Extração<br/>dados brutos do Tesouro Gerencial"] --> E1["01 Conferência e consolidação<br/>base única com saldos mensais"]
    E1 --> E2["02 Indicadores<br/>calculados por período"]
    E2 --> E3["03 Protocolo<br/>regras fixadas antes de rodar"]
    subgraph M["04 Modelagem, em paralelo"]
        A["04a Desenho A<br/>atual"]
        B["04b Desenho B<br/>janelas de 2 anos"]
        C["04c Desenho C<br/>janelas de 3 anos"]
        D["04d Desenho D<br/>anual + variação"]
    end
    E3 --> A & B & C & D
    A & B & C & D --> E5["05 Avaliação<br/>interna e externa"]
    E5 --> E6["06 Resultado final"]
    E6 --> E7["07 Painel"]
```

## Estrutura de pastas

```
pipeline_projeto_mestrado/
├── README.md
├── requirements.txt
├── 00_extracao/
│   ├── sql/                           consulta de extração e diagnósticos (no 4, também resultados e análise)
│   ├── dados_brutos/                  45 autarquias: exportacao_2016.zip ... exportacao_2025.zip
│   └── dados_brutos_fundacoes/        24 fundações: exportacao_universidades_fundacoes_2016.zip ... _2025.zip
├── 01_conferencia_e_consolidacao/
│   ├── relatorio_qualidade.xlsx
│   ├── base_consolidada/              movimentos, saldos mensais e nomes
│   └── analise_descritiva/            resumos da base por universidade e ano, e gráficos
├── 02_indicadores/
│   ├── dicionario_indicadores.xlsx    textos de cada indicador e verificação
│   └── tabelas/                       tabelas dos desenhos e verificações (geradas pelo notebook)
├── 03_protocolo/
├── 04a_desenho_A_atual/
├── 04b_desenho_B_janelas_2_anos/
├── 04c_desenho_C_janelas_3_anos/
├── 04d_desenho_D_anual_delta/
├── 05_avaliacao/
│   ├── interna/
│   ├── externa/
│   └── comparacao_desenhos/
├── 06_resultado_final/
├── 07_painel/
├── 08_textos_para_dissertacao/        textos que serão incorporados à dissertação
├── apresentacoes/                     apresentações da pesquisa (pré-qualificação, 27/11/2026)
├── src/                               funções usadas por várias etapas
└── versoes_anteriores/
    ├── Versao_1/
    └── Versao_2/
```

| Pasta | Entrada | Processo | Saída |
| --- | --- | --- | --- |
| `00_extracao` | Banco do Tesouro Gerencial | Consultas SQL executadas no SQuirrel, um ano por vez | Um zip por ano e por extração (autarquias e fundações), de 2016 a 2025 |
| `01_conferencia_e_consolidacao` | Zips de `00_extracao` | Conferências contábeis e consolidação | Relatório de qualidade e base consolidada em parquet |
| `02_indicadores` | Base consolidada | Cálculo dos indicadores para cada período de cada desenho e das verificações simples | Tabelas dos desenhos, verificações, dicionário e resumo dos indicadores |
| `03_protocolo` | Decisões de método | Definição das regras e das configurações antes de rodar | Protocolo e arquivo de configurações |
| `04a` a `04d` | Indicadores e protocolo | 5 modelos e consenso, para cada configuração | Rankings, votos, escores e explicações |
| `05_avaliacao` | Resultados dos desenhos e registros de controle | Avaliação interna, avaliação externa e comparação | Métricas de cada desenho e escolha do desenho final |
| `06_resultado_final` | Desenho escolhido | Ranking final, explicações e testes de sensibilidade | Tabelas e gráficos finais |
| `07_painel` | Resultado final | Painel interativo em Streamlit | Painel publicado |
| `08_textos_para_dissertacao` | Decisões e resultados de cada etapa | Redação, ao longo do trabalho, de textos sobre o método e os resultados | Textos para a dissertação (por enquanto, `indicadores_contabeis.md`) |
| `apresentacoes` | Estado do projeto em cada marco | Apresentações feitas ao programa | Arquivos em PDF (por enquanto, a pré-qualificação) |
| `src` | Usada por todas as etapas | Funções de leitura, conferência, indicadores, modelos e avaliação | Código comum, escrito uma única vez |

Cada pasta de etapa terá um notebook curto que chama as funções de `src` e guarda os resultados na própria pasta. Assim, quem abre a pasta vê o processo e o resultado daquela etapa, e o código comum fica num lugar só.

## Universo e período

A análise principal cobre **44 universidades**, de **2017 a 2025**, com **2016** como ano base. Cada desenho também roda numa versão só com as **39 universidades** que têm dados em todos os anos.

Pela decisão D51, de 19/11/2026, o universo passa a ter as **69 universidades** da Portaria-TCU nº 105/2026 (68 na análise principal e 63 na versão balanceada), com a inclusão das 24 universidades fundações. As 24 já foram extraídas e estão na base consolidada da etapa 1. As regras e contagens abaixo ainda descrevem os desenhos com as autarquias e serão atualizadas quando a etapa 2 for refeita, depois da definição dos anos de transição da UFPI, da UFMT e da UFT.

| Grupo | Universidades | Anos na análise |
| --- | --- | --- |
| Antigas | 39 universidades, códigos de 26231 a 26450 | 2017 a 2025 (2016 como base) |
| Novas | UFCAT (26452), UFJ (26453), UFR (26454), UFDPar (26455) e UFAPE (26456) | 2021 a 2025 (2020 excluído: primeiro exercício, sem saldo de abertura) |
| Excluída | UFNT (26457) | Nenhum. Entra só num teste de sensibilidade com 2024 e 2025 |

Motivos das regras:

1. **Período.** 2016 é o primeiro exercício disponível na base do Tesouro Gerencial e já segue integralmente o Plano de Contas Aplicado ao Setor Público (PCASP), implantado no SIAFI em 2015. Os testes mostraram mês de abertura, mês de encerramento e continuidade de saldos entre exercícios a partir de 2016.
2. **Primeiro exercício.** Fica fora o primeiro exercício de existência de cada universidade como órgão, que não tem saldo de abertura (mês 0). Em 2020, o patrimônio das universidades novas foi formado ao longo do ano, e o volume de lançamentos ficou em torno da metade do normal. Por isso, os indicadores de saldo e a variação entre anos do desenho D não teriam uma base comparável. Elas tiveram movimento nos 12 meses de 2020; a UFNT, só em novembro e dezembro.
3. **UFNT.** A implantação se estendeu de 2021 a 2023, com volume anual de lançamentos entre 13% e 35% do volume de 2025. Seus alertas seriam explicados pela implantação, e não pela contabilidade. Por ser a primeira colocada da Versão 2, um teste de sensibilidade mostra o efeito da retirada.

## Etapas

### Etapa 0. Extração (`00_extracao`)

Os dados são o movimento líquido mensal por conta contábil, extraído do banco do Tesouro Gerencial com o programa SQuirrel.

- **Consultas:** `sql/extracao_mestrado_v2.sql`, para as 45 universidades autarquias, e `sql/extracao_fundacoes.sql`, para as 24 universidades fundações (D51). As duas são iguais, salvo a lista de órgãos, e foram executadas uma vez para cada ano, de 2016 a 2025.
- **Filtros:** a lista de universidades de cada consulta e as classes 1, 2, 3, 4, 6 e 8 do PCASP. O filtro é pelo órgão, e não pela UG, de modo que todas as UGs de cada universidade entram.
- **Nível de detalhe:** ano, mês, universidade, UG executora, conta contábil, grupo e elemento de despesa.
- **Meses:** todos. O mês 0 é a abertura do exercício (saldo inicial), os meses 1 a 12 são o ano civil, o mês 13 é o encerramento e o mês 14 é um mês adicional do SIAFI.
- **Arquivos:** `dados_brutos/exportacao_AAAA.zip` (autarquias) e `dados_brutos_fundacoes/exportacao_universidades_fundacoes_AAAA.zip` (fundações), cada um com o CSV do ano. Os arquivos das fundações usam ponto e vírgula como separador e vírgula decimal; o código lê os dois formatos. Os CSVs descompactados não vão para o GitHub.

O saldo das contas não é extraído. Ele é calculado na etapa 1 como a soma acumulada do movimento a partir do mês 0, da mesma forma que o Tesouro Gerencial calcula a métrica de saldo.

Diagnósticos feitos antes da extração (consultas em `sql/`):

| Diagnóstico | Resultado |
| --- | --- |
| Teste do saldo (UFF, 2024) | A soma acumulada do movimento a partir do mês 0 é igual, ao centavo, à métrica de saldo do Tesouro Gerencial |
| 1 (UFF, 2017 e 2024) | Ativo = Passivo + PL só fecha depois do mês 13; antes dele, a diferença é o resultado do exercício |
| 2 (45 universidades, 2017 a 2025) | 39 universidades com todos os anos; as 6 novas a partir de 2020 |
| 3A, 3B e 3C (2013 a 2017) | Dados disponíveis a partir de 2016, com a mesma estrutura dos anos seguintes |
| Extração de 2016 | Igualdade patrimonial fechando nas 39 universidades e totais da UFF iguais aos diagnósticos |
| 4A e 4B (69 universidades, 2016 a 2025) | As 24 universidades fundações têm todos os anos, com a mesma qualidade das 45, e entram no universo (D51). Detalhes em `sql/diagnostico_4_resultados.md` |

### Etapa 1. Conferência e consolidação (`01_conferencia_e_consolidacao`)

Notebook da etapa: `01_conferencia_e_consolidacao.ipynb`, que roda as duas partes abaixo e mostra o que não passou em cada conferência.

**Conferência** (`python -m src.qualidade`). Lê todos os anos das duas pastas de dados brutos, juntando os arquivos de cada ano, e grava `relatorio_qualidade.xlsx`, com o status OK, ATENÇÃO ou FALHA para cada conferência:

| Nível | Conferência |
| --- | --- |
| Arquivo | Colunas, ano, meses de 0 a 14, universidades esperadas em cada ano, valores numéricos, contas com 9 dígitos, classes e linhas duplicadas |
| Universidade e ano | Abertura equilibrada (Ativo = Passivo + PL no mês 0), fechamento equilibrado depois do mês 13 e VPA e VPD zeradas no encerramento |
| Entre anos | Saldo de fechamento de um ano igual ao de abertura do seguinte, por classe, por grupo de contas e por conta |
| Diagnósticos | Totais da UFF iguais aos diagnósticos SQL, que foram feitos por outro caminho |
| Diagnóstico 4 | Somas por classe de contas (abertura, fechamento, VPD, VPA e encerramento) e número de contas de cada uma das 69 universidades, em cada ano, iguais às do diagnóstico 4, feito por outra consulta |
| Universidades novas | Primeiro mês com movimento e número de meses com movimento em cada ano |

**Consolidação** (`python -m src.consolidacao`). Só roda se o relatório não tiver FALHA. Grava em `base_consolidada/`:

| Arquivo | Conteúdo |
| --- | --- |
| `movimentos.parquet` | Movimento líquido mensal por universidade, UG, conta, grupo e elemento de despesa |
| `saldos_mensais.parquet` | Saldo de cada conta no fim de cada mês, por universidade |
| `dimensoes.xlsx` | Nomes das universidades, das UGs e das contas |
| `LEIAME.md` | Descrição das colunas |

Resultado (11/12/2026, 69 universidades): nenhuma FALHA. A base tem 6,07 milhões de linhas de movimentos e 2,60 milhões de linhas de saldos, de 2016 a 2025, e Ativo = Passivo + PL fecha ao centavo nas 666 universidades-ano. As somas por classe de contas e o número de contas são iguais aos do diagnóstico 4 em todas as 666. As três ATENÇÕES são esperadas:

- As 6 universidades novas não têm mês 0 em 2020, seu primeiro exercício.
- Na abertura de 2021, 14 universidades (10 autarquias e 4 fundações: FURG, UFAC, UFMT e UFPel) tiveram saldos reclassificados do grupo 2.1.8 (demais obrigações de curto prazo) para o grupo 2.1.5, no total de R$ 12,9 milhões, sem alterar o total do passivo. Um indicador que use esses grupos separadamente precisa tratar essa quebra.
- Na abertura de cada exercício, há trocas de saldo entre contas de uma mesma classe, como a passagem do resultado do exercício para resultados de exercícios anteriores (grupo 2.3.7). A soma das diferenças por universidade, ano e classe é zero.

A base é completa: as regras de inclusão do universo são aplicadas só na montagem de cada desenho. Indicadores de fluxo usam os meses 1 a 12, e saldos usam os meses 0 a 13.

**Análise descritiva** (`python -m src.descricao`, ou o notebook `analise_descritiva/analise_descritiva.ipynb`). A base tem cerca de 6 milhões de linhas e não abre inteira no Excel. O código lê a base completa e grava só resumos, que cabem no Excel, em `analise_descritiva/`:

| Arquivo ou aba | Conteúdo |
| --- | --- |
| `descricao_base.xlsx`, aba Universidade_ano | Uma linha por universidade e ano: ativo, passivo e PL no fim do exercício, VPD, VPA e resultado do ano, número de UGs, de contas e de linhas, tipo (autarquia ou fundação) e grupo |
| Aba Estatisticas_ano | Média, mediana, quartis, mínimo, máximo, desvio-padrão e coeficiente de variação de cada medida por ano, para todas, autarquias e fundações, sem os exercícios parciais e sem a UFNT |
| Abas Composicao_VPD, Composicao_VPA e Composicao_balanco | Participação de cada grupo de contas na VPD, na VPA e no balanço de cada universidade e ano |
| Aba Fora_do_comum | VPD, VPA ou ativo acima do dobro ou abaixo da metade da mediana dos outros anos da mesma universidade, para exame |
| Aba Graficos | Oito gráficos nativos do Excel, cada um ao lado da tabela com os seus dados: porte, medianas da VPD e do ativo por ano, composição da VPD, da VPA e do balanço, ativo contra VPD e pontos fora do comum por ano |
| `graficos/` | Porte das universidades pela VPD do último ano e evolução da VPD por ano, autarquias e fundações |

Valores em R$ milhões, nominais. A aba LEIAME do Excel traz as definições.

### Etapa 2. Indicadores (`02_indicadores`)

Os 20 indicadores das versões anteriores, adaptados de Freitas (2025) e da experiência de auditoria, mais 3 adaptados de Martins (2019), serão calculados para cada período de cada desenho. A origem e a adaptação de cada um estão em `08_textos_para_dissertacao/indicadores_contabeis.md`.

| Código | Indicador | Código | Indicador |
| --- | --- | --- | --- |
| F1 | Correlação entre VPA e receita arrecadada | F11 | Tendência do passivo circulante sobre o ativo |
| F2 | Correlação entre VPA e créditos de curto prazo | F12 | Correlação entre fluxo de caixa operacional e resultado patrimonial |
| F3 | Volatilidade da VPA | F13 | Volatilidade de investimento sobre custeio |
| F4 | Volatilidade da VPD | F14 | Volatilidade das disponibilidades |
| F5 | Volatilidade de pagamentos sobre repasses | F15 | Volatilidade dos créditos de curto prazo |
| F6 | Volatilidade do resultado patrimonial sobre o PL | F16 | Tendência da VPD |
| F7 | Meses com déficit financeiro | F17 | Concentração de VPD em dezembro |
| F8 | Volatilidade da margem patrimonial | F18 | Despesas de exercícios anteriores sobre o total pago |
| F9 | Tendência do resultado patrimonial | F19 | Cancelamento de restos a pagar não processados |
| F10 | Volatilidade da necessidade de financiamento de curto prazo | F20 | Volatilidade das provisões |
| F21 | Liquidez corrente (Martins, 2019) | F22 | Imobilizado sobre ativo (Martins, 2019) |
| F23 | Taxa de depreciação de bens móveis (Martins, 2019) | | |

Regras da Versão 3, todas programadas em `src/indicadores.py`:

- F10, F11, F14, F15 e F20 usam o saldo das contas no fim de cada mês, e não o movimento do mês.
- As séries mensais têm todos os meses do período, com zero nos meses sem movimento.
- F10 passa a somar os demais créditos (1.1.3) e os estoques (1.1.5), que estavam de fora, e F15 passa a usar os créditos 1.1.2 + 1.1.3. As universidades quase não usam a conta 1.1.2: no fim de 2024, só 5 tinham saldo nela.
- F2 e F20 continuam como estão. Só 6 universidades têm F2 diferente de zero, e só 1 tem F20; a regra do padrão comum, na etapa 3, decide se entram nos modelos.
- F5, F7 e F12 medem os pagamentos pela conta 6.2.2.1.3.04 (crédito empenhado liquidado pago). As versões anteriores usavam o grupo 6.2.2.1.3, cujo movimento líquido é o valor empenhado no mês, e não o pago: na UFF, em janeiro de 2024, R$ 220,9 milhões no grupo contra R$ 52,5 milhões pagos.
- F21 e F22 usam os saldos de fim de ano; nos desenhos A a C, entra a média dos anos da janela. F23 é a soma da depreciação de bens móveis do período sobre a soma dos saldos de bens móveis no fim de cada ano.
- No desenho D, cada indicador é calculado com os 12 meses do ano. F9 vira resultado patrimonial do ano sobre a VPA do ano, F11 vira passivo circulante sobre ativo no fim do ano e F16 vira crescimento da VPD sobre o ano anterior. Cada indicador ganha a diferença simples em relação ao ano anterior, menos F16 e F19.

O teste de regressão confirmou o código: com as regras da Versão 2 e os dados brutos originais da Versão 2, os 20 indicadores das 45 universidades saem idênticos aos da Versão 2. Com a nova extração, F6, F13, F15 e F20 diferem, porque a extração antiga tinha 826 mil linhas sem movimento, criadas pela métrica de variação cambial, que entravam como meses com valor zero. As regras da Versão 2 continuam disponíveis no código só para esse teste.

As tabelas dos quatro desenhos são montadas por `src/desenhos.py`, e as verificações simples do painel, por `src/verificacoes.py`. A verificação de imóveis sem depreciação é um ponto de atenção sobre o cadastro no sistema da SPU, que calcula essa depreciação automaticamente (Portaria Conjunta STN/SPU nº 10/2023); pelo mesmo motivo, a taxa de depreciação de imóveis não é usada como indicador.

Notebook da etapa: `02_indicadores.ipynb`. Ele repete o teste de regressão contra a Versão 2, monta e grava as tabelas dos desenhos e as verificações e gera o resumo dos indicadores. Leva cerca de 2 minutos.

| Arquivo | Conteúdo | Como é feito |
| --- | --- | --- |
| `dicionario_indicadores.xlsx` | Para cada indicador: origem, funcionamento no setor privado, adaptação, cálculo, contas, unidade, comportamento esperado, direção e sinal de alerta e decisões; versões do desenho D; verificações; origem dos indicadores em Freitas (2025) e dos sinais de Martins (2019) | À mão, revisado a cada mudança de regra |
| `resumo_indicadores.xlsx` | Estatísticas de cada indicador em cada desenho, pares mais correlacionados e alertas das verificações por ano | Pelo notebook (`src/resumo.py`) |
| `tabelas/desenho_A.parquet` a `desenho_D.parquet` | Todos os registros de cada desenho, com a coluna `motivo_fora` | Pelo notebook |
| `tabelas/verificacoes.parquet` | As 5 verificações por universidade e ano | Pelo notebook |
| `tabelas_desenhos.xlsx` | Cópia das tabelas dos desenhos para consulta no Excel | Pelo notebook |

Na prévia feita durante a preparação do notebook, F2 e F20 têm mais de 75% dos registros com o mesmo valor em todos os desenhos, e só um par de indicadores passa de 0,75 de correlação (F1 e F3, no desenho C). A regra definitiva é do protocolo (etapa 3).

### Etapa 3. Protocolo de experimentos (`03_protocolo`)

Todas as regras serão fixadas antes de rodar os modelos, para que a escolha do melhor desenho não dependa de ver os resultados: configurações, regra do conjunto de indicadores com padrão comum entre as universidades, pré-processamento, parâmetros dos modelos, número de sementes, distorções a injetar e critérios para escolher o desenho final.

O cruzamento das dimensões gera 28 configurações:

| Desenho | Universo | Padronização dentro do período | Conjunto de indicadores | Configurações |
| --- | --- | --- | --- | --- |
| A | 44 e 39 | Não se aplica | Todos e só os com padrão comum | 4 |
| B | 44 e 39 | Com e sem | Todos e só os com padrão comum | 8 |
| C | 44 e 39 | Com e sem | Todos e só os com padrão comum | 8 |
| D | 44 e 39 | Com e sem | Todos e só os com padrão comum | 8 |

### Etapa 4. Modelagem (`04a` a `04d`)

Os quatro desenhos diferem na unidade de registro. B, C e D multiplicam o número de registros, o que torna viável o consenso entre vários modelos.

| Desenho | Unidade de registro | Períodos | Registros com 44 | Registros com 39 |
| --- | --- | --- | --- | --- |
| A. Atual | Universidade no triênio | 2023 a 2025 | 44 | 39 |
| B. Janela móvel de 2 anos | Universidade por janela de 24 meses | 8 janelas, de 2017–2018 a 2024–2025 | 330 | 310 |
| C. Janela móvel de 3 anos | Universidade por janela de 36 meses | 7 janelas, de 2017–2019 a 2023–2025 | 284 | 269 |
| D. Anual + variação | Universidade por ano: nível do ano e variação em relação ao ano anterior | 9 anos, de 2017 a 2025 | 369 | 349 |

As contagens são as da análise principal, conferidas em `src/desenhos.py`. Já descontam os registros que atravessam a saída de campi da UFG (de 2021 para 2022) e da UFRPE (de 2019 para 2020): 2 em B, 4 em C e 2 em D. Esses registros e os da UFNT em 2024 e 2025 entram em testes de sensibilidade.

Nos desenhos B, C e D, os modelos são treinados com todos os períodos juntos. Antes disso, os indicadores são padronizados dentro de cada período, para que cada universidade seja comparada às pares do mesmo período e choques comuns, como a pandemia, não pareçam anomalias.

Em todos os desenhos são usados os 5 modelos de Kim e Sun (2026), com os parâmetros do artigo:

| Modelo | Parâmetros |
| --- | --- |
| Isolation Forest | 200 árvores, contaminação de 10% |
| Local Outlier Factor (LOF) | 20 vizinhos, contaminação de 10% |
| One-Class SVM | Kernel RBF, ν = 0,1 |
| DBSCAN | ε pelo percentil 90 da distância ao 5º vizinho; pontos de ruído são anomalias |
| Autoencoder | Erro de reconstrução acima do percentil 90; camadas redimensionadas para o número de indicadores |

- **Consenso:** anomalia forte quando pelo menos 3 dos 5 modelos concordam.
- **Ordem de prioridade:** número de votos, com desempate pela média das posições nos 4 modelos que produzem escore.
- **Explicação:** SHAP no Isolation Forest e, para o consenso, uma regressão logística treinada sobre o rótulo de consenso, explicada com SHAP.
- **Sensibilidade:** contaminação de 5% e 15%, limite de consenso de 2 a 5 votos e parâmetro do DBSCAN.

### Etapa 5. Avaliação (`05_avaliacao`)

Sem casos confirmados, a avaliação é indireta, feita em duas frentes e igual para todos os desenhos. As regras de cada análise serão fixadas no protocolo, antes de rodar os modelos.

| Frente | Análise | Como |
| --- | --- | --- |
| Interna | Distorções injetadas (teste da H2) | Distorções artificiais de vários tipos e tamanhos, como superavaliação de ativos, concentração de despesas em dezembro e não reconhecimento de provisões, inseridas em registros sem anomalia. Mede-se quantas sobem ao topo, em comparação com a seleção por materialidade e com a seleção por regras simples, que soma os indicadores em que cada universidade está entre os valores mais extremos |
| Interna | Concordância entre os 5 modelos | Índice de Jaccard entre cada par de modelos, como em Kim e Sun (2026) |
| Interna | Persistência temporal | Universidades sinalizadas em vários períodos, e não em um só, nos desenhos B a D, como em Kim e Sun (2026) |
| Externa | Registros de controle de 2017 a 2025 | Fiscalizações, acórdãos, relatórios, representações e denúncias do TCU e da CGU e, conforme o caso, de tribunais de contas e controladorias dos estados. Cada registro anota órgão, tipo, exercício, se o achado é contábil e a conta envolvida. Uso qualitativo: a ausência de registro não significa ausência de distorção |
| Externa | Restrições de conformidade contábil do SIAFI | Evidência complementar, com a ressalva de que as restrições são declaradas pela própria contabilidade. O acesso aos dados ainda será confirmado |
| Externa | Eventos conhecidos | Se os alertas acompanham fatos do período, como a pandemia de covid-19 (só na versão sem padronização) e os desmembramentos de universidades, como em Kim e Sun (2026) |

Um resultado negativo para a H2 também é informativo, pois mostra a partir de que tamanho, e para quais tipos, o método deixa de encontrar distorções. Ficam fora da avaliação nesta etapa a estabilidade entre sementes, a validação temporal, a comparação dos sinalizados pelo teste de Mann-Whitney e a revisão às cegas por auditores.

Os registros de controle levantados ficarão em `externa/`, e a comparação entre os desenhos em `comparacao_desenhos/`.

### Etapa 6. Resultado final (`06_resultado_final`)

Ranking final do desenho escolhido, explicações dos alertas e testes de sensibilidade, inclusive o teste com a UFNT.

### Etapa 7. Painel (`07_painel`)

Painel em Streamlit com o resultado final. Quando a Versão 3 for incorporada ao ramo `main`, o caminho do arquivo principal precisará ser atualizado nas configurações do Streamlit Cloud.

## Código compartilhado (`src`)

| Módulo | Função | Situação |
| --- | --- | --- |
| `leitura.py` | Leitura dos arquivos anuais, em CSV ou zip, das duas pastas de dados brutos | Pronto |
| `qualidade.py` | Conferências da etapa 1 | Pronto |
| `consolidacao.py` | Base consolidada da etapa 1 | Pronto |
| `indicadores.py` | Cálculo dos 23 indicadores para qualquer período (`calcular_indicadores`) e por ano, com a variação, para o desenho D (`calcular_indicadores_anuais`) | Pronto |
| `desenhos.py` | Tabelas dos desenhos A a D, com o motivo de cada registro que fica fora, seleção da rodada (44 ou 39 universidades, testes de sensibilidade) e padronização dentro do período | Pronto |
| `verificacoes.py` | As 5 verificações simples do painel, por universidade e ano, com o valor envolvido | Pronto |
| `descricao.py` | Análise descritiva da base consolidada, gravada em `01_conferencia_e_consolidacao/analise_descritiva` | Pronto |
| `resumo.py` | Estatísticas dos indicadores por desenho e pares mais correlacionados, gravados em `resumo_indicadores.xlsx` | Pronto |
| `modelos.py` | 5 modelos e consenso | A fazer |
| `avaliacao.py` | Frentes de avaliação | A fazer |

## Como reproduzir

Requisitos: Python 3.10 ou superior e as bibliotecas de `requirements.txt`.

```
pip install -r requirements.txt
```

Cada etapa tem um notebook na própria pasta, que chama as funções de `src` e guarda os resultados ali. Na etapa 1, é o `01_conferencia_e_consolidacao/01_conferencia_e_consolidacao.ipynb`, e a análise descritiva da base tem o seu, em `01_conferencia_e_consolidacao/analise_descritiva/`; na etapa 2, o `02_indicadores/02_indicadores.ipynb`. No VS Code, é preciso escolher o ambiente virtual como kernel do notebook (o VS Code pede para instalar o `ipykernel` na primeira vez).

As mesmas etapas também podem ser rodadas pelo terminal, a partir da pasta raiz do repositório:

```
python -m src.qualidade        # etapa 1: conferência dos arquivos das duas pastas de dados brutos
python -m src.consolidacao     # etapa 1: base consolidada (só roda se a conferência não tiver FALHA)
python -m src.descricao        # etapa 1: análise descritiva da base consolidada
```

Os comandos das etapas seguintes serão acrescentados à medida que forem feitas.

## Decisões de método

As decisões da pesquisa são registradas num diário de decisões, com data, justificativa e situação de cada uma. As principais regras descritas neste documento vêm desse diário. As premissas, as hipóteses, a avaliação e o cronograma seguem a apresentação de pré-qualificação, de 27/11/2026, que é a referência do estado atual do projeto.

## Versões anteriores

| Versão | Local | Commit | Resumo | Zona de risco |
| --- | --- | --- | --- | --- |
| 2 | `versoes_anteriores/Versao_2` | `4bf5288` | Isolation Forest com 100 sementes, F9 e F16 relativas, 45 universidades, 2023 a 2025 | UFNT, UNILA e UFF (100% das execuções) e UNIRIO (56%) |
| 1 | `versoes_anteriores/Versao_1` | `37d21fb` | Isolation Forest com uma semente, 45 universidades, 2023 a 2025 | UNILA, UFNT, UFF, UNIRIO e UFRJ |

Cada pasta tem um `LEIAME.md` com as diferenças entre as versões e as instruções de execução. As versões também podem ser recuperadas inteiras pelo histórico do Git, a partir dos commits indicados.

## Referência principal do método

KIM, Yongjun; SUN, Eunjung. Unsupervised anomaly detection in hospital financial statements: a multi-algorithm consensus approach with explainable AI. **IEEE Access**, v. 14, p. 106422-106435, 2026. DOI: https://doi.org/10.1109/ACCESS.2026.3712282.
