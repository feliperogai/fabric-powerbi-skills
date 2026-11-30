---
name: editar-relatorio-pbir
description: Use quando for alterar um relatório Power BI publicado no Fabric sem o Desktop, editando o formato PBIR (pages/visuals JSON) por getDefinition/updateDefinition. Exemplos: criar página, mover ou alinhar visuais, filtros e slicers, botão, links de navegação, título e cores, aplicar a mesma mudança em todas as páginas ou trocar o campo de um visual.
---

# Editar relatório PBIR por API

## Estrutura

```
definition/
  report.json                 ← tema, filtros do relatório
  pages/pages.json            ← ordem das páginas (pageOrder) e página ativa
  pages/<pageId>/page.json    ← nome de exibição, tamanho, filtros da página, visibility
  pages/<pageId>/visuals/<visualId>/visual.json
```

Referência a campo: `{"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": "nome"}}` e `queryRef` = `Entidade.campo`.

## Fluxo

1. Exportar (baseline) → entender o layout (`position`: x, y, width, height, z).
2. Escrever um **patch Python** que altera só o necessário. Nunca reescreva o arquivo inteiro à mão.
3. `deploy_item.py` em _dev (aborta se alguém mexeu depois da exportação).
4. Conferir no navegador, de preferência com captura de tela.

## Regras do usuário

- **Só o que foi pedido, na página pedida.** "Em nenhum momento falei para aplicar na página 6." Se a mudança parecer útil em outras páginas, pergunte.
- **Não clique em slicers no navegador**: o Power BI salva o estado do slicer do usuário. Navegar entre páginas pode.
- Quando o usuário ajustou algo à mão ("dei uma ajustada"), **exporte de novo** antes de qualquer patch e preserve o ajuste.
- Página nova solicitada pelo usuário: crie no relatório; não altere notebook nem lakehouse para isso.

## Receitas

| Pedido | Como |
|---|---|
| Filtros alinhados "na altura 55" | Todos os slicers com height 55, mesmo x, espaçamento vertical igual; reduza a página se sobrar espaço |
| Filtro fixo invisível ("filtrar REGIME por Importação sem o usuário ver") | Filtro de página ou relatório com `isHiddenInViewMode`/`isLockedInViewMode`, ou slicer oculto já filtrado |
| Slicer só com "Sim" e "Não" | Filtro do visual excluindo BLANK |
| Tirar borda e sombra de todos os filtros | `visualContainerObjects.border/dropShadow show=false` em todos os slicers de todas as páginas |
| Replicar ajuste de uma página nas outras | Leia os `objects` da página de referência e copie só essas propriedades |
| Botão de navegação para outra página | `actionButton` com `action.type = PageNavigation` e `navigationSection = <pageId>` |
| Link para outro relatório no menu | Link do app (`/groups/me/apps/<app>/reports/<id>/<page>`) |
| Ocultar página antiga como backup | `visibility: HiddenInViewMode` no `page.json` |
| Título centralizado ao lado do logo | Mesmo `y` e `height` dos dois e centro vertical alinhado |

## Erros comuns

- Visual apontando para medida renomeada: "Não é possível exibir o visual". Rode a checagem estática Entity+Property contra o modelo.
- `displayName` dentro de `sortDefinition` é rejeitado pelo updateDefinition.
- Visual sem `z` correto fica atrás de uma forma e "não clica".
- Alterou o modelo e o relatório: publique o modelo primeiro.
