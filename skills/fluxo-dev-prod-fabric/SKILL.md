---
name: fluxo-dev-prod-fabric
description: Use quando estiver prestes a fazer qualquer alteração em itens do Fabric / Power BI (modelo, relatório, notebook, pipeline, dataflow, conexão), ao comparar dev com prod, ao preparar ou revisar deploy para produção via Git ou pipeline, ao reverter uma alteração indevida ou ao mover um relatório entre workspaces.
---

# Fluxo dev → prod e limites de escopo

## Regra de ouro

**Trabalhe só em dev (workspaces e itens `*_dev`).** Produção é publicada pelo dono do ambiente, pelo Git ou pelo pipeline de implantação. Mesmo quando a correção "é só uma linha", entregue em dev e diga o que falta levar.

Exceção: o dono do ambiente diz explicitamente "pode corrigir direto em produção". Vale para aquele pedido, não para os próximos.

## O que nunca fazer sem ordem explícita

| Ação | Por quê |
|---|---|
| Editar notebook ou pipeline de dados para entregar um recurso de relatório | A camada de dados costuma ter outro dono. Aprovar uma proposta **não** autoriza mexer em notebook. Entregue no modelo/relatório e peça o dado ao dono |
| Apagar qualquer coisa | Organizar não é apagar. Mova para backup / "99. Sem uso" / página oculta |
| Mexer em planilhas de apoio (SharePoint, Excel de parâmetros) | São dados do negócio, mantidos pelas áreas |
| Mudar roles, conexões, permissões, grupos, configurações do tenant | Recurso compartilhado: peça aprovação |
| Enviar e-mail ou mensagem | Escreva o texto; quem envia é a pessoa |
| Clicar em "Solicitar acesso" ou fazer login | Logins e senhas são da pessoa |

## Fluxo padrão

1. Exportar o item de dev (baseline).
2. Alterar com patch + `deploy_item.py` (aborta se o item mudou).
3. Validar: valores, páginas abrindo, nada fora do escopo alterado.
4. Relatar: o que mudou, o que foi validado, **o que falta para produção** (deploy, refresh, acessos).

## Comparar dev x prod

- Exporte os dois e compare por arquivo: medidas (nome + expressão), tabelas, relacionamentos, páginas e visuais.
- Para "passe tudo de prod para dev corrigido": prod é a fonte, aplique as correções por cima e compare de novo até zerar a diferença.
- Diferença de valor entre os dois: veja primeiro data de refresh e fonte (dev pode apontar para outro lakehouse).

## Git e workspaces

- Mover relatório para outro workspace de dev mantendo a governança: commit no Git do workspace de origem, conectar o destino à mesma branch/pasta e "Atualizar tudo". A pessoa desenvolve no workspace dela, e o dono leva para o dev central e depois para prod.
- Reverter alteração indevida: volte o item para o commit anterior (ex.: "reverter só o relatório X para o commit abc123"), não o workspace inteiro.
- "Ter que criar nova ramificação para salvar": acontece quando há conflito com a branch remota. Explique e não force push.

## Revisão para deploy (só analisar)

Quando pedirem "analise para deploy" ou "veja erros que poderão acontecer", **não altere nada**. Liste:
- dependências (tabelas, conexões, parâmetros de ambiente apontando para dev);
- caminhos e IDs fixos de dev no código;
- drop/create de tabela Delta (causa "tabela não encontrada" intermitente: use `overwrite`/`MERGE`);
- credenciais e conexões que precisam existir em prod;
- ordem de deploy (lakehouse → notebook/pipeline → modelo → relatório → app).
