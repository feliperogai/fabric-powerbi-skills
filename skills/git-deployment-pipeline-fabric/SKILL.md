---
name: git-deployment-pipeline-fabric
description: Use quando o assunto é integração do workspace Fabric com Git (GitHub / Azure DevOps), como commit, atualizar tudo, conflitos, "criar nova ramificação", branch out e reverter para um commit, ou pipelines de implantação (dev → test → prod, regras de implantação, item que não vai junto, parâmetros por ambiente).
---

# Git e pipelines de implantação no Fabric

## Dois mecanismos, papéis diferentes

| Mecanismo | Para quê |
|---|---|
| **Integração Git do workspace** | Versionar itens (TMDL, PBIR, notebooks, pipelines), histórico, revisão por PR, reverter |
| **Pipeline de implantação** | Promover itens entre estágios (dev → test → prod) com regras por ambiente |

Padrão comum: o workspace de dev conectado ao Git (branch `main` ou `dev`). Produção recebe pelo pipeline de implantação, ou por outro workspace conectado a uma branch de release.

## Git no workspace

- **Commit**: envia as mudanças do workspace para a branch. **Atualizar tudo** traz para o workspace o que mudou na branch.
- O workspace só pode fazer commit quando está **atualizado com a branch**. Se a branch andou (outro workspace ou alguém fez commit), é preciso atualizar antes.
- **Conflito** (mesmo item mudou dos dois lados): o Fabric oferece aceitar o lado do workspace ou o do Git. Quando os dois lados têm trabalho a preservar, a saída é **"branch out"** / nova ramificação: salva o estado do workspace em outra branch e depois junta por PR. É isso que aparece como "criar nova ramificação para salvar".
- **Reverter um item**: no Git, volte o arquivo do item para o commit desejado (revert ou PR) e faça **Atualizar** no workspace. Reverta só o item afetado, não o workspace inteiro.
- **Mover relatório entre workspaces** mantendo a governança: o workspace de destino conecta-se à mesma branch e pasta (ou a outra branch com PR) e faz Atualizar. Quem desenvolve fica no workspace próprio; o dono promove.
- Não versione segredos. Conexões e credenciais não vão para o Git.
- Nunca use `force push` na branch conectada a um workspace.

## Pipeline de implantação

- Compare os estágios antes de implantar ("diferenças" por item) e implante **só os itens selecionados** quando não for tudo.
- **Regras de implantação** trocam, por estágio, a fonte do modelo (lakehouse/SQL endpoint de prod), parâmetros e conexões. Sem regra, o modelo de prod aponta para o dado de dev.
- **Autobinding**: o relatório implantado se liga ao modelo do mesmo estágio, se ele também foi implantado. Implante o modelo junto ou antes.
- Itens que exigem atenção: lakehouse (só a estrutura, não os dados), notebooks (lakehouse padrão e IDs fixos), pipelines (conexões), dataflows (credenciais) e app (é atualizado à parte).
- Depois de implantar: refresh do modelo (Import), conferir conexões no estágio novo e **Atualizar app**.

## Checklist antes de levar para produção

- [ ] Diferenças revisadas (só o que deve ir)
- [ ] Regras de implantação / parâmetros de prod configurados
- [ ] Revisão de notebooks e pipelines feita (skill `revisar-pipeline-notebook`)
- [ ] Ordem: dados → modelos → relatórios → app
- [ ] Plano de volta: commit ou estágio anterior identificado

Implantar em produção é ação do dono do ambiente. Prepare a lista e o checklist e peça para ele executar ou aprovar (skill `fluxo-dev-prod-fabric`).
