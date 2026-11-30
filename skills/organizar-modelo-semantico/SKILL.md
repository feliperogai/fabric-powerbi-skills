---
name: organizar-modelo-semantico
description: Use quando o pedido é "organizar", "deixar padrão", "esconder o que não usa", "colocar descrição" ou "padronizar nomes" de um modelo semântico do Power BI / Fabric já existente, sem quebrar os visuais do relatório. Inclui medidas espalhadas em várias tabelas, pastas e nomes em snake_case.
---

# Organizar modelo semântico existente sem quebrar o relatório

Complementa a skill `modelo-semantico-padrao` (padrões para medidas **novas**). Esta cuida de **reorganizar** o que já existe.

## Princípio

"Organizar" **não apaga nada e não muda número nenhum**. Toda organização termina com os valores de todas as medidas idênticos antes e depois, e com todo visual do relatório apontando para um objeto que existe.

## Fluxo

1. **Snapshot**: exporte modelo e relatório (`fabric-rest-toolkit/export_item.py`) e guarde como baseline. Rode uma consulta DAX com **todas** as medidas (em lotes) e salve os valores.
2. **Inventário de uso**: percorra o PBIR (`visual.json`, filtros de página e relatório, `queryRef`, `Entity`/`Property`) e monte medida → páginas. Siga as dependências: uma medida usada só por outra medida usada **também conta como usada**.
3. **Plano**: mostre a tabela do que muda (pastas, ocultar, descrições, renomes) antes de aplicar quando o pedido for amplo.
4. **Aplicar em _dev** com `deploy_item.py` (trava de baseline).
5. **Validar**: valores de antes = valores de depois (diferença zero), e checagem estática de que toda referência do relatório existe no modelo novo. Abra as páginas no navegador procurando "Erro ao buscar os dados".

## Layout de pastas (displayFolder)

```
01. <tema>            ← um tema por assunto (Vendas, Estoque, Atendimento...)
   Quantidade / Percentual / Tempo médio (h) / Média / Valor (R$) / Acumulado no ano
                      ← subpastas por tipo só quando o tema tem mais de 6 medidas
90. Visuais (HTML e textos)\<página>
99. Sem uso (nenhuma página usa)   ← nunca apague: mova para cá
```

- Descrição (`///`) em **toda** medida, coluna e tabela. Mantenha as que já existem.
- Oculte: chaves (`id_*`, `chave_*`, `sk_*`), colunas de ordenação, colunas numéricas de fato (o modelo usa só medidas explícitas) e colunas técnicas de carga (`dt_atualizacao`, `dt_carga`, colunas de join).
- "Oculte o que não usa" = toda coluna que o relatório não usa diretamente, mais as medidas sem uso (na pasta 99).
- Colunas de fato ganham pasta por assunto.

## Renomear (só quando pedido, ex.: "tudo minúsculo com _")

- Renomeie **medidas e tabelas criadas no DAX**, não colunas da fonte (a não ser que o usuário peça).
- snake_case sem acento, `%` → `pct`, tire prefixos `1. `.
- Reescreva as referências DAX com um **tokenizador** (não use replace solto): ele precisa achar `[medida]`, `'tabela'[col]`, fontes de `LocalDateTable` e relacionamentos.
- Ajuste o PBIR: `Entity`, `Property` de Measure, `queryRef`, `nativeQueryRef` e metadata. Coloque `displayName` = nome antigo nas projeções para o rótulo do visual não mudar. O PBIR rejeita `displayName` dentro de `sortDefinition`.
- Mover medida de tabela também exige ajustar `Entity` no relatório.

## Não faça

- Não mude DAX, formato ou regra "aproveitando que está mexendo".
- Não apague medida, tabela ou coluna. Sem uso vai para a pasta 99.
- Não mexa em produção nem em notebook. Organização é no modelo `_dev`.

## Diferenças que não são erro

Depois do deploy acontece um refresh. Tabelas calculadas com `TODAY()` e imports desatualizados mudam de valor. Explique essas diferenças em vez de reverter os renomes.

## Checklist de entrega

- [ ] Valores antes = depois (todas as medidas)
- [ ] 0 referências quebradas no relatório
- [ ] Todas as páginas abrem sem erro
- [ ] Resumo: X medidas em Y pastas, Z ocultas, W em "99. Sem uso", N descrições novas
