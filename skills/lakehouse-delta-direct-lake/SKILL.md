---
name: lakehouse-delta-direct-lake
description: Use quando o assunto é a estrutura do lakehouse do Fabric (schemas, tabelas Delta, atalhos/shortcuts, SQL analytics endpoint, OPTIMIZE, VACUUM, V-Order) ou o comportamento do Direct Lake (reframe, fallback para DirectQuery, guardrails, tabela "não encontrada", coluna nova que não aparece no modelo).
---

# Lakehouse, Delta e Direct Lake

## Organização do lakehouse

- **Medalhão**: bronze (bruto) → silver (limpo, tipado) → gold (pronto para consumo, modelado em fato/dim).
- **Schemas** no lakehouse gold por assunto ou tipo (`fato`, `dim`, `aux`). Nomes de tabela em minúsculas, sem acento.
- **Atalhos (shortcuts)** para reutilizar tabelas de outro lakehouse ou workspace sem copiar. O frescor é o da origem; a segurança é avaliada na origem (OneLake security).
- Um **lakehouse gold por domínio** (financeiro, comercial, operações) facilita a segurança por área.

## Escrita de tabelas Delta (o que evita problemas)

| Situação | Faça | Evite |
|---|---|---|
| Recarga completa | `df.write.mode("overwrite").saveAsTable(...)` (atômico) | `DROP TABLE` + `CREATE`: leitores veem "tabela não encontrada" |
| Carga incremental | `MERGE INTO` por chave de negócio | append sem chave (duplica ao reexecutar) |
| Mudança de schema | `overwriteSchema`/`mergeSchema` conscientes, avisando os donos dos modelos | renomear coluna sem avisar (quebra modelos e relatórios) |
| Muitos arquivos pequenos | `OPTIMIZE` periódico; V-Order ligado para leitura no Direct Lake | milhares de arquivos por tabela |
| Espaço / histórico | `VACUUM` com retenção (padrão 7 dias) | retenção 0 (quebra time travel e leitores em curso) |

Histórico e auditoria: `DESCRIBE HISTORY schema.tabela` mostra quem escreveu, quando e com que operação.

## SQL analytics endpoint

- Somente leitura (T-SQL) sobre as tabelas Delta. Views e funções criadas nele não alteram o lakehouse.
- A sincronização de metadados pode atrasar alguns minutos: tabela nova ou coluna nova pode não aparecer na hora.
- Modelos que leem views do SQL endpoint usam **DirectQuery**, não Direct Lake.

## Direct Lake

- O modelo lê os arquivos Delta direto do OneLake. **Reframe** é o momento em que o modelo passa a apontar para a versão nova da tabela. Ele acontece no refresh do modelo ou automaticamente, se "manter dados atualizados" estiver ligado.
- **Coluna nova** na tabela não entra sozinha no modelo: é preciso adicioná-la ao modelo (editar tabelas / TMDL).
- **Fallback para DirectQuery** (Direct Lake sobre SQL endpoint) acontece em views, RLS do SQL endpoint ou quando a tabela passa dos **guardrails da SKU** (linhas por tabela, arquivos, row groups, tamanho). Direct Lake sobre OneLake não tem fallback: a consulta falha. Consulte a tabela de guardrails da documentação para a sua SKU.
- **Bloqueado em Direct Lake**: colunas e tabelas calculadas que leem tabelas Direct Lake (com conexão SSO). Faça a coluna no lakehouse ou use medida / grupo de cálculo.
- **Conexão**: `Automatic` = SSO (cada leitor precisa de acesso aos dados); conexão de nuvem com identidade fixa = o modelo lê como uma conta só. Trocar a conexão é decisão de segurança (skill `liberar-acesso-dashboards`).

## Diagnóstico rápido

| Sintoma | Causa provável |
|---|---|
| "Tabela não encontrada" intermitente | Drop/create durante a carga |
| Dado novo não aparece no relatório | Reframe não aconteceu (refresh do modelo / atualização automática desligada) |
| Relatório lento só em uma tabela | Fallback para DirectQuery ou tabela fragmentada (rode OPTIMIZE) |
| Coluna existe no SQL e não no modelo | Precisa adicionar a coluna ao modelo |
| Valores somem após mudança na origem | Coluna renomeada / tipo alterado na tabela Delta |
