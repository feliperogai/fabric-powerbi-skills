---
name: modelo-semantico-padrao
description: Use quando for criar, alterar ou revisar medidas, tabelas, relacionamentos, calendário ou grupos de cálculo de um modelo semântico do Power BI / Fabric (Direct Lake ou Import), mesmo que o pedido seja só "cria uma medida".
---

# Padrões de modelo semântico

## Fluxo para qualquer medida

1. **Regra em uma frase** ("conta os pedidos concluídos no período, sem cancelados"). Se houver ambiguidade (qual data? o que é cancelado?), pergunte antes do DAX.
2. **Olhe o modelo**: modo de armazenamento, tabelas, relacionamentos (ativos e inativos, direção) e tipos das chaves.
3. **Escreva** seguindo nomes, pasta, formato e descrição abaixo.
4. **Valide** contra a fonte (skill `queries-validacao-lakehouse`). Medida não validada não é entregue como pronta.

## Nomes

**Medidas**: minúsculas, `_` entre as palavras, sem acento: `<prefixo>_<assunto>[_<detalhe>][_<sufixo>]`.

| Prefixo | Uso | | Sufixo | Uso |
|---|---|---|---|---|
| `qtd_` | contagem | | `_mes_ant` / `_ano_ant` | período anterior |
| `qtd_dist_` | contagem distinta | | `_acum_mes` / `_acum_ano` | MTD / YTD |
| `vlr_` | soma monetária | | `_var_abs_mm` / `_var_pct_mm` | variação vs. mês anterior |
| `media_` / `mediana_` | média / mediana | | `_var_abs_aa` / `_var_pct_aa` | variação vs. ano anterior |
| `pct_` | percentual | | `_meta` / `_ating_meta` | meta / atingimento |
| `_aux_` | técnica, oculta | | | |

**Tabelas**: dimensões `d` + PascalCase (`dCliente`, `dCalendario`), fatos `f` + PascalCase (`fVendas`), tabela de medidas `Medidas`, grupo de cálculo `cg` + PascalCase, parâmetro de campo `prm` + PascalCase. Colunas vindas da fonte não são renomeadas sem pedido.

## Onde ficam as medidas

Todas na tabela **`Medidas`**, nunca espalhadas pelas fatos.
- **Import**: tabela calculada `Medidas = { BLANK() }` com a coluna oculta.
- **Direct Lake**: tabela calculada pode ser bloqueada. Crie uma tabela Delta mínima no lakehouse (`spark.createDataFrame([(1,)], "id int").write.format("delta").saveAsTable("aux_medidas")`) e renomeie para `Medidas` no modelo.

Pastas (`displayFolder`), com subpastas por `\`:

```
01_<assunto>\base | indicadores | comparativos | acumulados
90_metas
99_auxiliares        ← medidas _aux_, ocultas
```

## DAX

- Só medidas explícitas; colunas numéricas das fatos ficam ocultas.
- Medidas base primeiro; as derivadas referenciam as base (a regra existe em um lugar só).
- `VAR ... RETURN` quando houver mais de um passo; `DIVIDE`, nunca `/` nem `IFERROR`.
- Filtros booleanos de coluna no `CALCULATE`, em vez de `FILTER(tabela inteira)`.
- `BLANK()` sem dado; force 0 só quando pedirem.
- Datas alternativas: relacionamento inativo + `USERELATIONSHIP`.
- `formatString` sempre: `#,0` · `#,0.00` · `0.0%` · `"R$" #,0.00` · `#,0.0` (unidade na descrição).

## Descrição obrigatória

```
O que faz: <frase>.
Regra: <filtros e exclusões>.
Fonte: <tabela[coluna]> | relacionamento: <data / dimensão>.
Unidade: <qtd, %, R$, dias>.
Validada em: <AAAA-MM-DD> (<total X = SQL X>).
```

## Calendário

- Um calendário por ambiente, gerado por notebook como tabela Delta (`dim.dcalendario`) e reutilizado em todos os modelos. Ele é marcado como tabela de datas.
- Colunas mínimas:
  - `data` (chave);
  - `ano`, `trimestre`, `mes_num`, `mes_nome`, `ano_mes` (ordenado por `ano_mes_num`), `inicio_mes`, `fim_mes`;
  - `semana_iso`, `dia_semana_num` e `dia_semana_nome`;
  - `feriado`, `dia_util`;
  - `offset_dia`, `offset_mes`, `offset_ano`, `data_ate_hoje`.
- Nomes em português, com feriados nacionais (Páscoa calculada) e os locais por parâmetro.
- Rodar todo dia de madrugada, porque os offsets dependem de hoje.
- Relacionamento `dCalendario[data]` 1 → * na fato, em direção única e com chaves do mesmo tipo.

## Direct Lake: o que já quebra

- Tabelas e colunas calculadas que leem tabelas Direct Lake são bloqueadas. Use colunas no lakehouse, medidas ou grupo de cálculo (`SELECTEDMEASURE()` + `TREATAS`).
- Criar um grupo de cálculo desativa as medidas implícitas.
- Chaves com tipos diferentes (Int64 × String) quebram o relacionamento.
- Dimensão sem relacionamento não filtra nada: liste as tabelas soltas na revisão.
- Drop/create da tabela Delta no pipeline causa "tabela não encontrada": use `overwrite`/`MERGE`.

## Entrega

Para cada medida: nome, tabela, pasta, formato, descrição e DAX formatado, seguidos da tabela de validação (verificação | medida | fonte | diferença | status). Renomear ou mover medida existente pode quebrar visuais: liste o impacto e peça confirmação (skill `organizar-modelo-semantico`).
