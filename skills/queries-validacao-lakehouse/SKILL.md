---
name: queries-validacao-lakehouse
description: Use quando o usuário pede "me dá a query", "como você fez essa conta", "quero validar no lakehouse / no Fabric" ou precisa contestar um número com o time de dados. Gera consultas T-SQL (SQL analytics endpoint) ou Spark SQL que reproduzem a regra de uma medida ou card do Power BI.
---

# Queries de validação no lakehouse

## Princípio

A query reproduz a **regra de negócio**, não traduz o DAX linha a linha. Ela precisa ser rodada pelo usuário sem ajuda, então é **autoexplicativa** e devolve **o mesmo número do card** no mesmo filtro.

## Formato da entrega

1. **Cabeçalho em comentário**: card/indicador, fórmula em linguagem natural, tabelas e colunas, filtros da página, período, e o valor esperado ("conferido no print: 7,86% → card 7,9%").
2. **Parâmetros no topo** (`DECLARE @ano`, `@mes`, datas `ini`/`fim` com fim **exclusivo**). Não deixe datas fixas espalhadas.
3. **Uma query por card**, numeradas, com o lakehouse onde roda ("rodar no SQL endpoint de lk_gold_..."). Tabelas em lakehouses diferentes = queries separadas + instrução de como juntar.
4. **CTEs nomeadas pela regra** (`processos_faturados`, `primeira_previa`), cada uma com uma linha de comentário.
5. **Resultado final com as mesmas colunas do card** (quantidade, base, %), e o detalhe opcional em outra query comentada para achar casos.
6. Salve como `.sql` no projeto quando for longo e responda com o caminho.

## Escolha do dialeto

| Onde o usuário vai rodar | Dialeto |
|---|---|
| SQL analytics endpoint / "no Fabric" | T-SQL (`DATEFROMPARTS`, `DATEDIFF`, `TOP`, `N'texto'`) |
| Notebook | Spark SQL (`date_format`, `datediff`, `LIMIT`) |
| Não disse | T-SQL no endpoint (é o que o usuário mais usa) |

## Armadilhas que mudam o número

- **Contagem distinta de processo** (`COUNT(DISTINCT CHAVE_PROCESSO)`) quando a tabela tem uma linha por prévia, caso ou serviço. A tabela de 8.012 linhas tinha 1.001 processos.
- **Representatividade x acumulado**: em pareto e blocos, % = parte ÷ total do recorte (soma 100%), não o acumulado.
- **Filtros escondidos da página**: tipo de processo (LCL à vista / a prazo), filial, regime e `FL_*_CALCULAVEL = true`. Liste todos no cabeçalho.
- **Datas**: qual data manda (faturamento Novvs × SAP, saída × averbação, abertura do caso). Use YTD até o mês filtrado, ou "até o mês atual − 1" quando o card faz isso.
- **Nulos, branco e zero**: diga como foram tratados ("desconsiderei chamados em branco e 0").
- **Arredondamento**: a query mostra o valor cheio; explique a diferença de 0,1 que vem do arredondamento do card.

## Validar antes de entregar

Rode a query (`fabric-rest-toolkit/scripts/sql_endpoint.ps1`) e compare com a medida (`dax_query.py`) no mesmo filtro. Se não bater, investigue antes de entregar (ver skill `investigar-divergencia-indicador`). Se não puder rodar, diga isso explicitamente.

## Exemplo de cabeçalho

```sql
-- =====================================================================
-- Card "% processos assertivos" (PRODUTIVIDADE › Assertividade)
-- Regra: processos LCL à vista faturados no mês cuja 1ª prévia = valor faturado
--   numerador  : COUNT(DISTINCT CHAVE_PROCESSO) com FL_PREVIA_ASSERTIVA = 'Sim'
--   denominador: COUNT(DISTINCT CHAVE_PROCESSO) com FL_PREVIA_ASSERTIVA IN ('Sim','Não')
-- Fonte: fato.base_previa_detalhe (TIPO_ASSERTIVIDADE = 'Prévia à vista')
-- Rodar no SQL endpoint do lakehouse gold. Esperado (out/2026): 82,4%
-- =====================================================================
```
