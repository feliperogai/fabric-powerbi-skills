---
name: revisar-pipeline-notebook
description: Use quando pedirem para analisar um notebook, pipeline, Dataflow Gen2 ou job do Fabric antes do deploy para produção, para "ver erros que podem acontecer no futuro", para revisar mudanças de outra pessoa ou para duplicar um pipeline ou dataflow trocando a origem (outro relatório, outra API, outra tabela).
---

# Revisar pipeline, notebook e dataflow

## Princípio

Revisão **só lê**. Nada é alterado, executado ou publicado. A saída é uma lista priorizada de riscos com a correção sugerida, para o dono decidir.

## Fluxo

1. Exportar o item (`fabric-rest-toolkit/scripts/export_item.py`). Notebooks vêm como `notebook-content.py`/`.ipynb`; pipelines como `pipeline-content.json`; dataflows como `mashup.pq` + `queryMetadata.json`.
2. Quando houver versão de produção, exportar também e comparar (diff por arquivo).
3. Percorrer o checklist abaixo e classificar cada achado.
4. Entregar o relatório no formato do fim.

## Checklist

**Ambiente e deploy**
- IDs fixos de workspace, lakehouse ou conexão de dev no código (`abfss://<guid>@onelake...`, `workspaceId`). Use parâmetros, variable library ou regras de implantação.
- Lakehouse padrão do notebook apontando para dev.
- Dependências que não existem em prod: tabelas, schemas, atalhos, conexões, segredos e bibliotecas do ambiente Spark.
- Ordem de deploy: lakehouse/tabelas → notebooks → pipelines → modelos → relatórios → app.

**Robustez**
- `DROP TABLE` + `CREATE` ou `overwrite` sem `overwriteSchema` consciente. Leitores (Direct Lake, SQL endpoint) veem "tabela não encontrada" no meio da carga: prefira `MERGE` ou overwrite atômico.
- Mudança de schema (coluna renomeada ou removida) que quebra modelos e relatórios que leem a tabela.
- Falta de idempotência: rodar duas vezes duplica dados (append sem chave).
- Sem tratamento de origem vazia ou indisponível (API fora, arquivo ausente).
- Retries e timeouts das atividades do pipeline; atividade que falha sem alerta.
- `collect()` / `toPandas()` em tabela grande; loops por linha em Python.

**Dados**
- Filtros de data fixos (`'2026-01-01'`), fuso horário, deduplicação e chave de negócio.
- Joins que multiplicam linhas; `inner join` que perde registros sem aviso.
- Colunas vazias × nulas tratadas de forma diferente.

**Segurança**
- Credenciais, tokens ou senhas no código (devem estar em conexão ou Key Vault).
- Dados sensíveis gravados em camada com acesso amplo.

## Duplicar pipeline ou dataflow trocando a origem

1. Exporte o original e crie a cópia com **nome novo** em dev (`create_item` com a definição alterada).
2. Troque só a origem (ID do relatório, endpoint, tabela) e o destino (tabela nova). Não sobrescreva a tabela do original.
3. Confira se a conexão usada tem acesso à origem nova. Credencial é configurada pelo dono.
4. Rode uma vez em dev e compare contagem e colunas com a origem.

## Formato do relatório

| # | Severidade | Onde | Risco | Correção sugerida |
|---|---|---|---|---|
| 1 | Alta | `nb_x`, célula 4 | ID de dev fixo no `abfss://` | parâmetro por ambiente |

Termine com "pronto para deploy: sim / não / sim, após itens 1 e 2".
