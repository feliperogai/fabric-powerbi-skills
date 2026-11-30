---
name: investigar-divergencia-indicador
description: Use quando um número do Power BI não bate. Exemplos: "deveria dar 9%", dois relatórios com valores diferentes (Cockpit × Inteligência de Mercado), o valor caiu de um dia para o outro, filtro de filial não bate, card diferente da página principal, filtro que volta vazio ou "Sim" e "Não" filtrando a mesma coisa.
---

# Investigar divergência de indicador

## Princípio

Encontre a causa **antes** de mexer. Uma diferença tem uma explicação concreta: fonte, filtro, data, granularidade, arredondamento ou carga. "Ajustar até bater" sem saber o motivo cria um segundo erro.

## Ordem de investigação

1. **Reproduzir**: pegue o valor exato do card (print ou `dax_query.py`) e o valor esperado, no mesmo filtro (período, filial, regime, tipo).
2. **Carga**: quando a tabela foi atualizada? (`MAX(data de atualização)`, histórico de refresh do modelo e do pipeline.) Valor que "caiu" costuma ser carga parcial, reprocessamento ou registro reclassificado.
3. **Fonte**: os dois relatórios leem a mesma tabela e a mesma coluna? (`SEGMENTACAO` × `SEGMENTACAO_OFICIAL`, tabela de outro tenant × do nosso lakehouse.)
4. **Regra**: compare as medidas lado a lado (expressão completa, inclusive as medidas que ela chama).
5. **Filtros**: página, relatório, slicer oculto, interação entre visuais, calc group sempre ativo, relacionamento inativo ou ambíguo, dimensão sem relacionamento.
6. **Granularidade**: contagem de linhas × processos distintos; join que duplica.
7. **Datas**: qual coluna de data; YTD até o mês filtrado ou até hoje; "mês atual − 1"; fuso horário.
8. **Arredondamento**: diferenças de 0,1 p.p. entre bases que somam partes arredondadas.
9. **Query independente** no lakehouse (skill `queries-validacao-lakehouse`) para dizer qual dos dois está certo.

## Diagnóstico entregue ao usuário

```
Causa: <uma frase>
Evidência: <números: card X, query Y, diferença Z vem de ...>
Correção proposta: <o que muda, em qual item de dev>
Impacto: <outras páginas/medidas que usam a mesma regra>
```

Depois espere o "sim" e corrija em dev. Se a causa estiver nos dados (notebook, carga), diga e não altere o notebook.

## Casos que já aconteceram

| Sintoma | Causa |
|---|---|
| Cockpit 0,1 p.p. diferente da Inteligência de Mercado em uma filial | Arredondamento de partes antes de somar: mesma fonte e mesma regra resolvem |
| Filtro "Não" volta vazio | Regra do filtro conflitava com a regra do indicador (primeira prévia). Redefinir o significado de Sim/Não com o usuário |
| "Sim" e "Não" filtram a mesma coisa | Calc group ou medida ignorando o valor selecionado; teste cada valor isolado |
| Filtro de unidade não pega todas as filiais | A dimensão de unidade não tinha todas as unidades de todas as bases: crie a dimensão a partir da união das bases |
| Valor duplicado no slicer (EXPORTAÇÃO × Exportação) | Maiúscula/minúscula com acento não é unificada pelo motor: padronize via calc group ou medida (em Direct Lake, tabela calculada é bloqueada) |
| Dashboard em prod sem valores após deploy | Campo renomeado na base (SEGMENTACAO → SEGMENTACAO_OFICIAL) e o modelo ainda usava o antigo |
| Média de acessos 0 | Base sem filtro de processo faturado / `FL_FA_CALCULAVEL` |

## Não faça

- Não altere o modelo de produção para "testar".
- Não remova o arredondamento de tudo por causa de uma tela. Pergunte o escopo ("não arredonde nada nessa tela" foi revertido depois).
