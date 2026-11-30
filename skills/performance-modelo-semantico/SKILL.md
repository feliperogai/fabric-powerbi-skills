---
name: performance-modelo-semantico
description: Use quando um modelo semântico ou relatório do Power BI está lento (refresh demorado, visuais lentos, consumo alto de capacidade, "o que mais gasta CU"), quando é preciso reduzir tamanho do modelo, decidir entre Import, Direct Lake e DirectQuery, ou aplicar refresh incremental.
---

# Performance de modelo semântico

## Princípio

Meça antes de otimizar e compare depois. Cada mudança é feita em dev e validada com os **mesmos números** e com o tempo (refresh e visual) antes e depois.

## Diagnóstico

1. **Onde dói**: refresh (tempo e CU) ou consulta (visual lento)? Veja o histórico de refresh e o Capacity Metrics (skill `capacidade-fabric`).
2. **Tamanho e cardinalidade**: tabelas e colunas que mais ocupam memória (VertiPaq Analyzer / `INFO.STORAGETABLECOLUMNSEGMENTS()` / semantic-link-labs `vertipaq_analyzer`).
3. **Consulta lenta**: Performance Analyzer do relatório → copie a consulta DAX do visual → rode com Server Timings (DAX Studio) ou `dax_query.py` e veja o tempo.
4. **Boas práticas**: Best Practice Analyzer (Tabular Editor ou `run_model_bpa` do semantic-link-labs).

## Ações por causa

| Causa | Ação |
|---|---|
| Import grande com transformação no Power Query | Levar a transformação para o lakehouse (notebook/pipeline) e importar a tabela pronta, ou migrar para Direct Lake |
| Refresh completo de histórico que não muda | Refresh incremental (RangeStart/RangeEnd, só os últimos N dias) |
| Colunas de alta cardinalidade sem uso (IDs, GUIDs, timestamps com segundos, textos longos) | Remover do modelo ou reduzir (data sem hora, separar data e hora) |
| Colunas calculadas pesadas | Calcular na origem |
| Relacionamento bidirecional ou muitos-para-muitos sem necessidade | Direção única; ponte explícita |
| Medida com `FILTER(tabela inteira)`, iteradores aninhados, `DISTINCTCOUNT` em coluna enorme | Filtros de coluna no `CALCULATE`, variáveis, pré-agregação |
| Visual com muitas medidas e muitas linhas | Menos colunas, paginação, Top N, medidas HTML com trava de tamanho |
| Direct Lake caindo para DirectQuery (fallback) | Ver guardrails da SKU (linhas por tabela, arquivos Parquet), views no SQL endpoint, RLS no SQL endpoint; manter tabelas Delta otimizadas (skill `lakehouse-delta-direct-lake`) |
| Vários refreshes simultâneos na capacidade | Escalonar horários |

## Escolha do modo

| Modo | Quando |
|---|---|
| Direct Lake | Dados já em Delta no OneLake, volume grande, frescor perto do tempo real, pouco Power Query |
| Import | Fontes fora do Fabric, transformações leves, volume pequeno/médio, necessidade de colunas/tabelas calculadas |
| DirectQuery | Dado precisa ser em tempo real e a fonte aguenta as consultas |
| Composto | Fatos grandes em Direct Lake/DQ e dimensões pequenas em Import |

## Entrega

| Métrica | Antes | Depois |
|---|---|---|
| Duração do refresh | | |
| Tamanho do modelo | | |
| Tempo do visual X | | |
| Totais das medidas principais | iguais | iguais |

Mudança de modo de armazenamento ou de fonte é grande: proponha, estime o ganho e espere aprovação.
