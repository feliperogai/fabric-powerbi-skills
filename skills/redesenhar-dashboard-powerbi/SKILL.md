---
name: redesenhar-dashboard-powerbi
description: Use quando o usuário pede para "melhorar", "deixar mais organizado / mais fácil de entender", "ser criativo" ou "deixar mais bonito" um dashboard Power BI existente (NPS, Aging, RDO, One Page, Processo Preso) ou para montar um dashboard simples novo a partir de uma tabela.
---

# Redesenhar dashboard Power BI

## Princípio

Melhorar = **mais claro para quem lê**, com os mesmos números. O "antes" fica guardado, o "depois" é construído ao lado, e nada que o usuário usa hoje some sem ele decidir.

## Fluxo

1. **Entender antes de desenhar**: leia o modelo (tabelas, medidas, o que está em uso) e as páginas atuais. Responda para si: quem usa, que decisão toma e qual a pergunta principal de cada página.
2. **Organizar o modelo primeiro** quando estiver bagunçado (skill `organizar-modelo-semantico`), ou trocar fonte de outro tenant (skill `conexoes-refresh-fabric`).
3. **Propor** em poucas linhas: páginas novas, o que cada uma responde, os visuais e o que sai. Para pedidos grandes, espere o "pode seguir".
4. **Construir em _dev**: páginas novas e páginas antigas **ocultas como backup** (`HiddenInViewMode`), não apagadas.
5. **Validar**: totais das páginas novas = totais das antigas; todas as páginas sem erro; prints para o usuário ver.

## Diretrizes visuais (preferências do usuário)

- **Hierarquia por página**: linha de KPIs (big numbers) → tendência → detalhe (tabela ou pareto).
- **Menos "quadriculado"**: sem sombras, sem bordas cinzas em volta de cada visual, espaçamento uniforme, alinhamento em grade.
- **Filtros** em uma coluna ou faixa alinhada, mesma altura (55), mesmo espaçamento, sem borda; no canto, a data de atualização do modelo.
- **Título da página** centralizado na mesma linha do logo.
- **HTML Content** para tabelas ricas, paretos com barras, cards com farol e listas com "+N". Respeite o limite de 30k caracteres (skill `medidas-html-powerbi`).
- **Cores com significado**: verde/vermelho só para bom/ruim; explique o critério (meta, média) ou não use. Se o usuário pedir "só uma linha simples", não acrescente média nem anotação.
- **Fontes legíveis**: cards do dia com fonte maior; drill de semana/mês com menos rótulos.
- **Textos**: títulos que dizem o que o visual responde; sem subtítulo e descrição longa se o usuário pedir para remover.

## Dashboard simples a partir de uma tabela

Para "um BI simples": uma página com a tabela bem formatada (busca por chave, filtro "hoje"), 2 a 4 cards no topo e nada além do pedido. Sem medida, se o usuário disser "nem precisa de medida".

## Entrega

- Prints de antes e depois (ou lista de páginas novas e ocultas).
- O que foi validado e o que falta (deploy para prod, acesso, refresh).
