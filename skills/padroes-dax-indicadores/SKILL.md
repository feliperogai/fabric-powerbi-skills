---
name: padroes-dax-indicadores
description: Use quando for construir indicadores operacionais em DAX, como pareto de motivos, cards de quantidade e %, faturado em D+N, assertividade, SLA, filtros Sim/Não calculados, filtro de período até o mês anterior, calendário dinâmico ou branco exibido como 0000, principalmente em modelos Direct Lake, onde tabelas e colunas calculadas são bloqueadas.
---

# Padrões DAX para indicadores operacionais

Nomes, pastas e descrição seguem a skill `modelo-semantico-fabric`. Aqui ficam as **receitas** que se repetem.

## Antes de escrever

- Confirme a **tabela base** que o usuário quer: "use a base_faturados, não a taxa_contato". Não adicione tabela nova ao modelo sem pedido.
- Confirme a **coluna**: MOTIVO × SUBMOTIVO, data de faturamento Novvs × SAP, data de saída (a prazo) × averbação (à vista).
- Pergunte se o % é **representatividade** (soma 100%) ou **acumulado**. O padrão do usuário é representatividade.

## Pareto por processo distinto

```dax
qtd_proc_motivo = DISTINCTCOUNT ( fato[CHAVE_PROCESSO] )

pct_repr_motivo =
DIVIDE (
    [qtd_proc_motivo],
    CALCULATE ( [qtd_proc_motivo], REMOVEFILTERS ( fato[MOTIVO] ) )
)
```

A base do % é o total de **processos** do recorte, não de linhas. Inclua o acumulado só se for pedido.

## Faturado em D+N (com antes de D0)

```dax
dias_ate_faturar =      -- por processo: data de referência conforme o tipo
VAR _ref = IF ( fato[TIPO] = "À vista", fato[DT_AVERBACAO], fato[DT_SAIDA] )
RETURN DATEDIFF ( _ref, fato[DT_FATURAMENTO], DAY )
```

Em Direct Lake, coluna calculada é bloqueada. Nesse caso, a faixa (`D-5 ou antes ... D0 ... D+5 ou mais`) entra como tabela desconectada no lakehouse, ou como medida que itera com `SUMX`/`FILTER` por faixa. Peça a coluna ao time de dados em vez de alterar notebook.

## Filtro Sim/Não calculado (Direct Lake)

Use um **calculation group** com itens "Sim" e "Não", cada um com `CALCULATE ( SELECTEDMEASURE (), <regra> )`, e `noSelectionExpression` para o caso sem seleção. Defina com o usuário o que é cada valor **antes** de construir. ("Sim" = serviço alterado após o SLA; "Não" = demais processos fora do SLA.) Teste cada valor isolado: os dois não podem devolver o mesmo resultado.

## Prazo por filial

```dax
prazo_sla_h = IF ( SELECTEDVALUE ( dUnidade[UNIDADE] ) = "ITAJAÍ", 48, 72 )
```

Deixe a regra em uma medida só e reutilize nas demais.

## Período até o mês anterior

```dax
-- filtro de visual/página: só meses fechados (vira automaticamente em dezembro → mostra novembro)
mes_fechado = IF ( MAX ( dCalendario[inicio_mes] ) < DATE ( YEAR ( TODAY () ), MONTH ( TODAY () ), 1 ), 1 )
```

YTD "até o mês atual − 1": `DATESBETWEEN ( dCalendario[data], DATE ( YEAR ( _fim ), 1, 1 ), _fim )` com `_fim = EOMONTH ( TODAY (), -1 )`.

## Calendário dinâmico

Calendário de 2025 em diante que sempre inclui o ano atual: `CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( YEAR ( TODAY () ), 12, 31 ) )` (Import). Em Direct Lake, use a `dCalendário` do lakehouse. Nomes em português: veja `modelo-semantico-fabric`.

## Branco aparecendo como "0000" no filtro

O slicer mostra o valor da coluna, então a medida não resolve. Opções em ordem:
1. coluna tratada na origem (`COALESCE(NULLIF(col,''),'0000')`), pedida ao time de dados;
2. em Import, coluna calculada ou dimensão `DISTINCT` com o tratamento e o relacionamento ajustado;
3. em Direct Lake, dimensão Delta no lakehouse.

"Sem notebook" significa resolver no modelo. Se o modo de armazenamento não permitir, explique o motivo.

## Ranking / esforço com decimais

Arredonde no `formatString` (`#,0.0`), não com `ROUND` dentro da medida, para não distorcer totais e médias.

## Validação

Toda medida nova é validada contra o lakehouse (skill `queries-validacao-lakehouse`) e entregue com a query usada.
