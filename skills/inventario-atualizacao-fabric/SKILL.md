---
name: inventario-atualizacao-fabric
description: Use quando alguém pergunta "de quanto em quanto tempo essa tabela, dashboard ou modelo atualiza?", "qual o horário de atualização de tudo?" ou "por que o dado está velho?", ou quando é preciso um catálogo de agendas de pipelines, notebooks, dataflows e modelos semânticos do Fabric.
---

# Inventário de atualização (frescor dos dados)

## Princípio

O horário de atualização é **consultado na agenda real**, nunca deduzido do nome do item nem da documentação antiga. O dado de um dashboard é tão novo quanto o **elo mais atrasado** da cadeia: fonte → pipeline/notebook → tabela → modelo → relatório.

## Fluxo

1. **Levantar as agendas** de cada workspace envolvido (dados e BI):
   `python -I scripts/inventario_atualizacao.py <ws_dados> <ws_bi> [--csv inventario.csv]`
   O script lista tipo, agenda ativa, última execução e status de pipelines, notebooks, dataflows e modelos.
2. **Resolver orquestração**: notebook "sem agenda" mas com execuções recentes roda **dentro de um pipeline**. Abra a definição do pipeline pai (`export_item.py`) e veja a ordem das atividades e a agenda dele.
3. **Ligar tabela → item que escreve nela**: no código do notebook/pipeline, procure `saveAsTable`, `write`, `MERGE` ou o destino da Copy. No lakehouse, o histórico Delta (`DESCRIBE HISTORY schema.tabela`) mostra quando e por qual job a tabela foi escrita.
4. **Modelo semântico**:
   - **Direct Lake** não tem agenda de refresh de dados. Ele lê a tabela assim que ela muda, se o reframe automático estiver ligado. Senão, a atualização vem de um refresh disparado pelo pipeline.
   - **Import** tem agenda própria. O dado fica tão velho quanto o último refresh, mesmo que a tabela já tenha mudado.
5. **Responder por tabela/dashboard**, no fuso local.

## Formato da resposta

| Tabela / dashboard | Escrita por | Agenda | Última execução | Observação |
|---|---|---|---|---|
| `fato.vendas` | `nb_vendas` (dentro de `pl_diario`) | diário 06:00 e 13:00 | hoje 06:12 ✔ | Direct Lake: reflete na hora |

Destaque:
- itens com falha na última execução;
- tabelas sem nenhum job que as escreva (carga manual ou parada);
- modelos Import com refresh antes do pipeline terminar (o dado chega um ciclo atrasado).

## Pegadinhas

- Horários da API vêm em UTC (`startTimeUtc`); a agenda tem `localTimeZoneId`. Converta antes de responder.
- Item `_old`, `_copy` ou `INATIVO` com agenda ativa: aponte como risco de carga duplicada.
- Dataflow Gen2 e pipeline podem escrever na mesma tabela: confira os dois.
- Atalho (shortcut) não tem agenda: o frescor é o da origem do atalho.
