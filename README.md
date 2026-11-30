# fabric-powerbi-skills

Skills do [Claude Code](https://claude.com/claude-code) para o trabalho do dia a dia com **Microsoft Fabric** e **Power BI**: liberar acessos, organizar modelos semânticos, construir indicadores e medidas HTML, editar relatórios sem o Desktop, validar números no lakehouse e levar tudo de dev para produção com segurança.

## Skills

| Skill | Para quê |
|---|---|
| [`fabric-rest-toolkit`](skills/fabric-rest-toolkit/SKILL.md) | Scripts base: exportar e publicar itens, rodar DAX, consultar o SQL endpoint, chamar as APIs do Fabric, Power BI e Graph |
| [`liberar-acesso-dashboards`](skills/liberar-acesso-dashboards/SKILL.md) | O que um usuário precisa para abrir um dashboard (app → modelo → lakehouse → roles do OneLake) e aplicar com snapshot |
| [`organizar-modelo-semantico`](skills/organizar-modelo-semantico/SKILL.md) | Pastas, descrições, ocultar o que não usa e renomes em snake_case sem quebrar os visuais |
| [`padroes-dax-indicadores`](skills/padroes-dax-indicadores/SKILL.md) | Pareto por processo, D+N, filtros Sim/Não com calc group, mês fechado, regras de Direct Lake |
| [`medidas-html-powerbi`](skills/medidas-html-powerbi/SKILL.md) | Medidas para o HTML Content: limite de 32k caracteres, `<style>` com classes, trava de tamanho |
| [`editar-relatorio-pbir`](skills/editar-relatorio-pbir/SKILL.md) | Editar páginas, visuais, filtros e botões no formato PBIR por API |
| [`redesenhar-dashboard-powerbi`](skills/redesenhar-dashboard-powerbi/SKILL.md) | Melhorar um dashboard mantendo o "antes" como backup |
| [`queries-validacao-lakehouse`](skills/queries-validacao-lakehouse/SKILL.md) | Queries T-SQL / Spark SQL autoexplicativas que reproduzem um card |
| [`investigar-divergencia-indicador`](skills/investigar-divergencia-indicador/SKILL.md) | Roteiro para descobrir por que um número não bate |
| [`conexoes-refresh-fabric`](skills/conexoes-refresh-fabric/SKILL.md) | Refresh com falha, conexões de nuvem, SharePoint, troca de fonte para Direct Lake, capacidade |
| [`fluxo-dev-prod-fabric`](skills/fluxo-dev-prod-fabric/SKILL.md) | Limites de escopo, Git, comparação dev × prod, revisão para deploy |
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
