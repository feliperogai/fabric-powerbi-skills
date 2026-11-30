---
name: medidas-html-powerbi
description: Use quando for criar ou corrigir medidas DAX que geram HTML para o visual HTML Content do Power BI (tabelas, paretos, gráficos SVG, cards). Também para os erros "cadeia de caracteres maior que o tamanho de página", "string larger than the page size", visual desfocado no zoom, texto cortado, scroll borrado ou popup que não abre.
---

# Medidas HTML para o visual HTML Content

## Limite que derruba o visual

O resultado de uma medida **não pode passar de ~32.766 caracteres**. Acima disso o visual mostra "Erro ao buscar os dados" com *"Erro de memória: ... cadeia de caracteres maior que o tamanho de página"*. Isso aparece "do nada" quando os dados crescem.

- **Orçamento**: no máximo ~30.000 caracteres por medida.
- **Medir**: `EVALUATE ROW("n", LEN([medida] & ""))`. O `& ""` evita o erro; `ROW("v",[medida])` puro reproduz o erro.
- **Varredura**: ao corrigir uma, meça **todas** as medidas HTML do modelo. Outras páginas costumam ter o mesmo problema.

## Padrão de construção

1. **Estilo uma vez, classes nas linhas.** Um bloco `<style>` no topo com classes curtas e escopo por prefixo (`.bk td`, `.ft .z`). Nunca `style='...'` repetido em cada linha. Essa troca sozinha costuma reduzir a medida em 60% a 80%.
2. **Tags curtas**: `<b>`, `<u>`, `<em>`, `<s>`, `<i>` reestilizados via CSS no lugar de `<span class=...>`. Feche só o necessário (`<td>` sem `</td>` é válido).
3. **SVG**: um `<path>` por cor com vários retângulos (`M x y h w v h h-w z`) em vez de um `<rect>` por barra. Sem `<title>` por barra.
4. **Tooltip só onde corta**: `title='...'` apenas quando `LEN(texto) > limite`.
5. **Unidade responsiva** em CSS: `.cr{--u:min(0.1965vh,0.0923vw)}` e tamanhos `calc(N*var(--u))`. Cuidado com replace global: ele já gerou `--u:var(--u)` (variável circular, layout quebrado).
6. **Textos fixos via CSS** (`.p:after{content:'...'}`) não entram na contagem por linha.

## Trava de tamanho para tabelas longas

```dax
VAR _LIM = 30000
VAR _n =
    ADDCOLUMNS (
        _top,
        "@n", ROWNUMBER ( _top, ORDERBY ( [DATA], DESC, [ID], ASC ) ),
        "@html", "<tr><td>" & [ID] & "<td>" & [CLIENTE]
    )
VAR _len = ADDCOLUMNS ( _n, "@len", LEN ( [@html] ) )
VAR _vis =
    FILTER ( _len, VAR _k = [@n] RETURN SUMX ( FILTER ( _len, [@n] <= _k ), [@len] ) <= _LIM )
VAR _shown = COUNTROWS ( _vis )
RETURN
    _css & IF ( _total > _shown, "Mostrando " & _shown & " de " & _total, "" )
        & "<table>" & CONCATENATEX ( _vis, [@html], "", [@n], ASC ) & "</table>"
```

A tabela mostra menos linhas em vez de quebrar e avisa o usuário no cabeçalho.

## Interação e qualidade visual

| Problema | Solução usada |
|---|---|
| Clique na barra abre o detalhe da barra errada | Área clicável do tamanho exato da barra, na ordem do eixo; confira o índice |
| Lista com "+N itens" escondidos | `<details><summary>` (popup nativo, sem JS) ou lista completa com scroll |
| Desfoque no zoom / scroll borrado | Evite `transform: scale`; use unidades responsivas e fonte maior; se o desfoque aparecer só no zoom do navegador, avise e não insista |
| Hover não funciona | O visual não roda JS: use `:hover` em CSS puro |
| Texto cortado | `max-width` + `text-overflow:ellipsis` + `title` só no texto longo |

## Validação obrigatória

- `LEN` de cada medida alterada < 30k, inclusive no cenário sem filtro (o maior).
- Conteúdo igual ao antigo: mesmos textos, números, cores, zebra e badges (compare extraindo o texto sem tags).
- Abra a página no navegador e confira que o estilo foi aplicado.
- Registre o que não testou (ex.: clique em popup dentro de frame escalado).
