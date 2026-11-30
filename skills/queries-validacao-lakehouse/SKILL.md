---
name: queries-validacao-lakehouse
description: Use quando alguém pede "me dá a query", "como você fez essa conta", "quero validar no lakehouse" ou precisa contestar um número com o time de dados. Gera consultas T-SQL (SQL analytics endpoint) ou Spark SQL que reproduzem a regra de uma medida ou de um card do Power BI.
---

# Queries de validação no lakehouse

## Princípio

A query reproduz a **regra de negócio**, não traduz o DAX linha a linha. Quem vai rodá-la precisa conseguir sozinho, então ela é **autoexplicativa** e devolve **o mesmo número do card** com o mesmo filtro.

## Formato da entrega

1. **Cabeçalho em comentário**: card e indicador, fórmula em linguagem natural, tabelas e colunas, filtros da página, período e valor esperado ("no print: 7,86% → card 7,9%").
2. **Parâmetros no topo**: `DECLARE @ano`, `@mes` e as datas `ini`/`fim`, com o fim **exclusivo**. Nada de datas fixas espalhadas pela query.
3. **Uma query por card**, numeradas, dizendo onde roda ("SQL endpoint do lakehouse X"). Tabelas em lakehouses diferentes viram queries separadas, com instrução de como juntar.
4. **CTEs nomeadas pela regra** (`pedidos_concluidos`, `primeiro_atendimento`), cada uma com uma linha de comentário.
5. **Resultado final com as mesmas colunas do card** (quantidade, base, %). O detalhe linha a linha vai em outra query, comentada, para achar casos.
6. Query longa vira arquivo `.sql` no projeto; responda com o caminho.

## Escolha do dialeto

| Onde vai rodar | Dialeto |
|---|---|
| SQL analytics endpoint / warehouse | T-SQL (`DATEFROMPARTS`, `DATEDIFF`, `TOP`, `N'texto'`) |
| Notebook | Spark SQL (`date_format`, `datediff`, `LIMIT`) |
| Não informado | T-SQL no SQL endpoint |

## Armadilhas que mudam o número

- **Contagem distinta** (`COUNT(DISTINCT id)`) quando a tabela tem várias linhas por entidade: por item, por evento, por versão.
- **Representatividade × acumulado**: no pareto, % = parte ÷ total do recorte.
- **Filtros escondidos da página**: tipo, unidade, flags de elegibilidade (`fl_*`) e filtros de relatório. Liste todos no cabeçalho.
- **Datas**: qual coluna de data manda, de qual sistema, YTD até o mês filtrado ou "até o mês atual − 1", fuso horário.
- **Nulos, vazio e zero**: diga como foram tratados.
- **Arredondamento**: a query mostra o valor cheio. Explique diferenças de 0,1 que vêm do arredondamento do card.

## Validar antes de entregar

Rode a query (`fabric-rest-toolkit/scripts/sql_endpoint.ps1`) e compare com a medida (`dax_query.py`) no mesmo filtro. Se não bater, investigue antes de entregar (skill `investigar-divergencia-indicador`). Se não puder rodar, diga isso explicitamente.

## Exemplo de cabeçalho

```sql
-- =====================================================================
-- Card "% pedidos entregues no prazo" (Relatório Operações › Entregas)
-- Regra: pedidos concluídos no mês cuja data de entrega <= data prometida
--   numerador  : COUNT(DISTINCT id_pedido) com fl_no_prazo = 'Sim'
--   denominador: COUNT(DISTINCT id_pedido) com fl_no_prazo IN ('Sim','Não')
-- Fonte: fato.entregas | filtro da página: canal = 'Online'
-- Rodar no SQL endpoint do lakehouse gold. Esperado (out/2026): 82,4%
-- =====================================================================
DECLARE @ini date = '2026-10-01', @fim date = '2026-11-01';  -- fim exclusivo
```
