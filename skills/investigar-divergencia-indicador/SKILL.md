---
name: investigar-divergencia-indicador
description: Use quando um número do Power BI não bate. Por exemplo, "deveria dar 9%", dois relatórios mostrando valores diferentes para o mesmo indicador, valor que caiu de um dia para o outro, filtro de unidade ou região que não bate, card diferente entre páginas, filtro que volta vazio ou valores "Sim" e "Não" que filtram a mesma coisa.
---

# Investigar divergência de indicador

## Princípio

Encontre a causa **antes** de mexer. Toda diferença tem uma explicação concreta: fonte, filtro, data, granularidade, arredondamento ou carga. Ajustar até bater, sem saber por quê, só cria um segundo erro.

## Ordem de investigação

1. **Reproduzir**: anote o valor exato do card (print ou `dax_query.py`) e o valor esperado, com o mesmo filtro (período, unidade, tipo).
2. **Carga**: quando a tabela e o modelo foram atualizados pela última vez? Veja o histórico de refresh do modelo e do pipeline. Valor que "caiu" costuma ser carga parcial, reprocessamento ou registro reclassificado.
3. **Fonte**: os dois relatórios leem a mesma tabela e a mesma coluna? É comum uma coluna antiga e uma nova conviverem (`segmento` × `segmento_oficial`), ou uma tabela de outro ambiente.
4. **Regra**: compare as medidas lado a lado, com a expressão completa e também as medidas que ela chama.
5. **Filtros**: de página e de relatório, slicer oculto, interação entre visuais, calc group sempre ativo, relacionamento inativo ou ambíguo, dimensão sem relacionamento.
6. **Granularidade**: contagem de linhas × entidades distintas; join que duplica.
7. **Datas**: qual coluna de data; YTD até o mês filtrado ou até hoje; "mês atual − 1"; fuso horário.
8. **Arredondamento**: diferença de 0,1 p.p. quando uma base arredonda as partes antes de somar.
9. **Query independente** no lakehouse (skill `queries-validacao-lakehouse`) para decidir qual dos dois está certo.

## Diagnóstico entregue

```
Causa: <uma frase>
Evidência: <números: card X, query Y, diferença Z vem de ...>
Correção proposta: <o que muda e em qual item de dev>
Impacto: <outras páginas ou medidas que usam a mesma regra>
```

Espere o "sim" e corrija em dev. Se a causa estiver nos dados (notebook, carga), diga isso e não altere o notebook: o dono do pipeline corrige.

## Padrões que se repetem

| Sintoma | Causa típica |
|---|---|
| Dois relatórios diferem em 0,1 em um recorte | Arredondamento de partes antes de somar ou fontes diferentes: mesma fonte e mesma regra resolvem |
| Filtro "Não" volta vazio | A regra do filtro conflita com a regra do indicador. Redefina com o solicitante o que significa Sim e Não |
| "Sim" e "Não" filtram a mesma coisa | Calc group ou medida ignorando o valor selecionado: teste cada valor isolado |
| Filtro de unidade não pega todas as unidades | A dimensão não tem todas as unidades de todas as fatos: monte a dimensão a partir da união das bases |
| Valor duplicado no slicer (ABC × Abc) | Grafias com acento não são unificadas pelo motor: padronize na origem ou com calc group |
| Relatório sem valores depois do deploy | Coluna renomeada ou substituída na origem, e o modelo de produção ainda usa a antiga |
| Média igual a 0 ou absurda | A base inclui registros fora do escopo (não elegíveis, cancelados): falta o filtro de elegibilidade |
| Card diferente entre página resumo e página detalhe | Filtros de página diferentes ou outra medida com nome parecido |

## Não faça

- Não altere o modelo de produção para "testar".
- Não mude o arredondamento de tudo por causa de uma tela. Confirme o escopo antes.
