---
name: padroes-dax-indicadores
description: Use quando for construir indicadores em DAX, como pareto de motivos, cards de quantidade e percentual, prazo em D+N, taxa de acerto, SLA, filtros Sim/Não calculados, filtro de período até o mês anterior, calendário dinâmico ou valor em branco exibido como código padrão, principalmente em modelos Direct Lake, onde tabelas e colunas calculadas são bloqueadas.
---

# Padrões DAX para indicadores

Nomes, pastas e descrições seguem a skill `modelo-semantico-padrao`. Aqui ficam as **receitas** que se repetem em qualquer empresa.

## Antes de escrever

- Confirme a **tabela base**. Se o solicitante disse qual tabela usar, use só ela. Não adicione tabela nova ao modelo sem pedido.
- Confirme a **coluna**: motivo × submotivo, qual das datas (pedido, emissão, entrega, abertura do chamado) e qual sistema de origem, quando há mais de um.
- Pergunte se o % é **representatividade** (as partes somam 100%) ou **acumulado**. Na dúvida, use representatividade.
- Confirme o **grão**: o indicador conta linhas ou entidades distintas (pedido, cliente, chamado)?

## Pareto por entidade distinta

```dax
qtd_dist_pedidos = DISTINCTCOUNT ( fVendas[id_pedido] )

pct_repr_motivo =
DIVIDE (
    [qtd_dist_pedidos],
    CALCULATE ( [qtd_dist_pedidos], REMOVEFILTERS ( fVendas[motivo] ) )
)
```

A base do % é o total de **entidades** do recorte, não de linhas. Uma tabela com uma linha por item pode ter dez linhas para o mesmo pedido. Inclua o acumulado só se for pedido.

## Prazo em D+N (com faixas antes de D0)

```dax
dias_ate_concluir =      -- por entidade: a data de referência depende do tipo
VAR _ref = IF ( fVendas[tipo] = "à vista", fVendas[dt_pagamento], fVendas[dt_pedido] )
RETURN DATEDIFF ( _ref, fVendas[dt_conclusao], DAY )
```

Faixas: `D-5 ou antes`, `D-4` … `D0` … `D+5 ou mais`. Em Direct Lake, coluna calculada é bloqueada. Nesse caso, peça a coluna na tabela de origem ou use uma tabela de faixas desconectada no lakehouse com uma medida que conta por faixa (`SUMX` / `FILTER`).

## Filtro Sim/Não calculado (Direct Lake)

Use um **calculation group** com os itens "Sim" e "Não". Cada item usa `CALCULATE ( SELECTEDMEASURE (), <regra> )`, e o `noSelectionExpression` trata o caso sem seleção. Escreva com o solicitante o que cada valor significa **antes** de construir. Teste cada valor isolado: os dois não podem devolver o mesmo resultado, e "Não" não pode voltar vazio sem motivo.

## Regra que varia por dimensão

```dax
prazo_sla_h =
SWITCH ( SELECTEDVALUE ( dUnidade[unidade] ), "UNIDADE A", 48, 72 )
```

Deixe a regra em **uma** medida e reutilize nas demais. Se a lista crescer, ela vai para uma tabela de parâmetros no lakehouse.

## Período até o mês anterior (meses fechados)

```dax
mes_fechado =     -- filtro de visual/página = 1; em dezembro passa a mostrar até novembro
IF ( MAX ( dCalendario[inicio_mes] ) < DATE ( YEAR ( TODAY () ), MONTH ( TODAY () ), 1 ), 1 )
```

YTD até o mês anterior: `DATESBETWEEN ( dCalendario[data], DATE ( YEAR ( _fim ), 1, 1 ), _fim )`, com `_fim = EOMONTH ( TODAY (), -1 )`.

## Calendário dinâmico

Calendário a partir de um ano fixo que sempre inclui o ano atual:
`CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( YEAR ( TODAY () ), 12, 31 ) )` (Import).
Em Direct Lake, use a tabela de calendário do lakehouse (veja `modelo-semantico-padrao`).

## Valor em branco exibido como código ("0000", "Não informado")

O slicer mostra o valor da coluna, então medida nenhuma resolve. Opções, em ordem:
1. tratar na origem (`COALESCE(NULLIF(col, ''), '0000')`);
2. em Import, coluna calculada ou dimensão `DISTINCT` tratada, com o relacionamento ajustado;
3. em Direct Lake, dimensão Delta no lakehouse.

Se o pedido for "sem mexer na origem" e o modo de armazenamento não permitir, explique o motivo.

## Valores com espelhamento de grafia (ABC × Abc)

O motor junta maiúscula e minúscula só em letras ASCII. Com acento (`Ç`, `Ã`), as duas grafias viram valores diferentes no slicer. Padronize na origem. Em Direct Lake, sem tabela calculada, use um calc group sempre ativo ou uma medida de filtro.

## Arredondamento

Arredonde no `formatString` (`#,0.0`), não com `ROUND` dentro da medida. Assim os totais e as médias não distorcem. Se dois relatórios divergem em 0,1, veja se um deles arredonda as partes antes de somar.

## Validação

Toda medida nova é validada contra o lakehouse (skill `queries-validacao-lakehouse`) e entregue junto com a query usada.
