---
name: visuais-deneb
description: Use quando for criar ou ajustar visuais Deneb (Vega / Vega-Lite) no Power BI, como árvore de indicadores, cards customizados, gráficos fora do padrão, interação com filtros e realce cruzado, ou quando um slicer deve afetar só alguns elementos do visual Deneb.
---

# Visuais Deneb (Vega-Lite / Vega)

## Como o Deneb funciona

- O visual recebe uma **tabela** (os campos arrastados para "Values") com o nome `dataset` e desenha com uma especificação Vega-Lite ou Vega (JSON).
- Cada linha da tabela vira um dado; medidas chegam já calculadas no contexto dos filtros.
- Os filtros da página e dos slicers **já foram aplicados** quando os dados chegam. O Deneb não decide o que filtra: quem decide é o modelo.
- A especificação fica salva no visual (`visual.json` do PBIR, em `objects.vega.jsonSpec`), então pode ser editada por API (skill `editar-relatorio-pbir`).

## Fluxo

1. Defina o grão do `dataset`: uma linha por card, por nó da árvore ou por mês.
2. Crie as **medidas** que cada elemento mostra, inclusive textos formatados (`FORMAT`) e cores (`"#2E7D32"`) quando a regra é de negócio.
3. Escreva a especificação começando simples (marca + encoding) e só depois layout e estética.
4. Ligue a interatividade que for necessária: tooltip, cross-filter, cross-highlight e contexto de seleção.
5. Valide os números do Deneb contra uma tabela comum com as mesmas medidas.

## Slicer que deve afetar só alguns elementos

Como o filtro chega antes do Deneb, controle isso **nas medidas**:
- para os elementos que **não** devem ser filtrados: `CALCULATE ( [medida], REMOVEFILTERS ( dDimensao[campo] ) )`;
- para os que devem: a medida normal.

Liste com o solicitante quais elementos respondem a cada slicer e documente na descrição das medidas. Valores duplicados no slicer por grafia (ABC × Abc) são resolvidos na dimensão ou com calc group (skill `padroes-dax-indicadores`).

## Hierarquia em dois níveis (consolidado → subitens)

Use uma dimensão com as duas colunas (`grupo`, `subgrupo`) e um slicer de hierarquia. Todas as fatos precisam se relacionar com essa dimensão (ou com uma ponte); senão o filtro não chega a todos os cards.

## Boas práticas de especificação

- Use `"autosize": {"type": "fit", "contains": "padding"}` e dimensões relativas para o visual acompanhar o tamanho.
- Cores e fontes em `config` (uma vez só), não repetidas por marca.
- Textos longos: `"limit"` no `text` e tooltip com o texto completo.
- Prefira Vega-Lite. Use Vega só para layouts que o Vega-Lite não faz (árvores com posicionamento calculado, eventos complexos).
- Guarde a especificação também como arquivo `.json` no repositório para revisar diferenças.

## Erros comuns

| Sintoma | Causa |
|---|---|
| Visual em branco | Nome de campo na especificação diferente do campo no dataset (renomeado no painel) |
| Número diferente da tabela | Linha do dataset em grão diferente; medida somada de novo dentro da especificação |
| Filtro não afeta um card | Fato sem relacionamento com a dimensão do slicer |
| Seleção não filtra outros visuais | Cross-filter desligado nas configurações do Deneb |
