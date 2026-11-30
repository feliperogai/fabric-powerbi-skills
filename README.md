# fabric-powerbi-skills

Skills do [Claude Code](https://claude.com/claude-code) para o trabalho do dia a dia com **Microsoft Fabric** e **Power BI**: liberar acessos, organizar modelos semânticos, construir indicadores e medidas HTML, editar relatórios sem o Desktop, validar números no lakehouse e levar tudo de dev para produção com segurança.

## Skills

São 24 skills genéricas, que servem para qualquer empresa. Nenhuma depende de tabela, relatório ou pessoa específica: os IDs do seu ambiente ficam só em `config/ambiente.local.json`.

### Base

| Skill | Para quê |
|---|---|
| [`fabric-rest-toolkit`](skills/fabric-rest-toolkit/SKILL.md) | Scripts base: exportar e publicar itens, rodar DAX, consultar o SQL endpoint, chamar as APIs do Fabric, Power BI e Graph |
| [`fluxo-dev-prod-fabric`](skills/fluxo-dev-prod-fabric/SKILL.md) | Limites de escopo (só dev, nada apagado, aprovação para recurso compartilhado), comparação dev × prod, revisão para deploy |
| [`git-deployment-pipeline-fabric`](skills/git-deployment-pipeline-fabric/SKILL.md) | Git do workspace (commit, atualizar, conflitos, branch out, reverter) e pipelines de implantação com regras por estágio |

### Dados (lakehouse, pipelines, capacidade)

| Skill | Para quê |
|---|---|
| [`lakehouse-delta-direct-lake`](skills/lakehouse-delta-direct-lake/SKILL.md) | Schemas, atalhos, escrita Delta segura, OPTIMIZE/VACUUM, SQL endpoint, reframe e fallback do Direct Lake |
| [`revisar-pipeline-notebook`](skills/revisar-pipeline-notebook/SKILL.md) | Revisão só de leitura de notebook, pipeline e dataflow antes do deploy; duplicar trocando a origem |
| [`inventario-atualizacao-fabric`](skills/inventario-atualizacao-fabric/SKILL.md) | Quando cada tabela, pipeline e modelo atualiza (script lê as agendas reais) |
| [`conexoes-refresh-fabric`](skills/conexoes-refresh-fabric/SKILL.md) | Refresh com falha, conexões de nuvem, gateway, SharePoint, troca de fonte para Direct Lake |
| [`capacidade-fabric`](skills/capacidade-fabric/SKILL.md) | Consumo de CU, throttling, estudo de "atualizar a cada N minutos", VM do gateway |

### Modelo semântico

| Skill | Para quê |
|---|---|
| [`modelo-semantico-padrao`](skills/modelo-semantico-padrao/SKILL.md) | Padrão de nomes, tabela `Medidas`, pastas, descrição, calendário, regras de Direct Lake |
| [`organizar-modelo-semantico`](skills/organizar-modelo-semantico/SKILL.md) | Reorganizar um modelo existente (pastas, descrições, ocultar, renomes) sem quebrar os visuais |
| [`padroes-dax-indicadores`](skills/padroes-dax-indicadores/SKILL.md) | Pareto por entidade, D+N, filtros Sim/Não com calc group, meses fechados, branco como código |
| [`performance-modelo-semantico`](skills/performance-modelo-semantico/SKILL.md) | Refresh e visuais lentos, tamanho do modelo, Import × Direct Lake × DirectQuery, incremental |
| [`seguranca-rls-ols`](skills/seguranca-rls-ols/SKILL.md) | RLS dinâmico, OLS, segurança de linha no OneLake e no SQL endpoint |

### Relatórios e apps

| Skill | Para quê |
|---|---|
| [`editar-relatorio-pbir`](skills/editar-relatorio-pbir/SKILL.md) | Editar páginas, visuais, filtros e botões no formato PBIR por API |
| [`redesenhar-dashboard-powerbi`](skills/redesenhar-dashboard-powerbi/SKILL.md) | Melhorar um dashboard mantendo o "antes" como backup |
| [`medidas-html-powerbi`](skills/medidas-html-powerbi/SKILL.md) | Medidas para o HTML Content: limite de 32k caracteres, `<style>` com classes, trava de tamanho |
| [`visuais-deneb`](skills/visuais-deneb/SKILL.md) | Visuais Vega-Lite/Vega, slicer que afeta só parte do visual, hierarquias |
| [`app-powerbi-audiencias`](skills/app-powerbi-audiencias/SKILL.md) | Publicar e atualizar app, audiências, navegação, links e primeiro acesso |

### Acesso e governança

| Skill | Para quê |
|---|---|
| [`liberar-acesso-dashboards`](skills/liberar-acesso-dashboards/SKILL.md) | O que um usuário precisa para abrir um dashboard (app → modelo → lakehouse → roles do OneLake) e aplicar com snapshot |
| [`governanca-workspaces-fabric`](skills/governanca-workspaces-fabric/SKILL.md) | Funções de workspace, grupos, convidados e dois tenants, sandbox, "não consigo criar item" |

### Números, documentação e comunicação

| Skill | Para quê |
|---|---|
| [`queries-validacao-lakehouse`](skills/queries-validacao-lakehouse/SKILL.md) | Queries T-SQL / Spark SQL autoexplicativas que reproduzem um card |
| [`investigar-divergencia-indicador`](skills/investigar-divergencia-indicador/SKILL.md) | Roteiro para descobrir por que um número não bate |
| [`documentacao-tecnica-indicador`](skills/documentacao-tecnica-indicador/SKILL.md) | Documentação .docx seguindo um modelo existente, com prints reais |
| [`mensagens-stakeholders`](skills/mensagens-stakeholders/SKILL.md) | Mensagens de Teams e e-mail diretas e curtas |

## Instalação

### Como plugin (recomendado)

No Claude Code:

```
/plugin marketplace add <seu-usuario>/fabric-powerbi-skills
/plugin install fabric-powerbi-skills@fabric-powerbi-skills
```

### Como skills pessoais

Copie as pastas de `skills/` para `~/.claude/skills/`.

## Configuração dos scripts

1. Instale o [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) e faça `az login --tenant <seu-tenant> --allow-no-subscriptions`.
2. Copie `config/ambiente.example.json` para `config/ambiente.local.json` e preencha o tenant, os workspaces e o SQL endpoint. Esse arquivo está no `.gitignore`.
3. Opcional: use as variáveis `FABRIC_TENANT_ID` e `AZ_CLI` no lugar do arquivo.
4. Python 3.10+ (só biblioteca padrão). Rode os scripts com `python -I`.

## Princípios que todas as skills seguem

- **Dev primeiro.** Alterações só em itens `_dev`. Produção é publicada pelo dono do ambiente.
- **Nada é apagado.** O que sai vai para backup: pasta "99. Sem uso", página oculta ou snapshot JSON.
- **Recurso compartilhado precisa de "sim".** Isso vale para roles do OneLake, conexões, permissões e grupos.
- **Número validado.** Toda medida nova ou alterada é conferida contra o lakehouse.
- **Escopo exato.** Faça só o que foi pedido, na página pedida.

## Estrutura

```
.claude-plugin/        plugin.json + marketplace.json
config/                ambiente.example.json (o .local.json fica fora do Git)
skills/<nome>/SKILL.md uma skill por pasta
skills/<nome>/scripts/ scripts de apoio, quando houver
```
