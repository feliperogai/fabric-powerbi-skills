---
name: fabric-rest-toolkit
description: Use quando precisar ler ou alterar itens do Microsoft Fabric / Power BI por API (exportar modelo semântico ou relatório, publicar updateDefinition, rodar DAX via executeQueries, consultar o SQL endpoint, refresh, listar apps, usuários e permissões), principalmente quando o MCP do Fabric está logado em outro tenant ou não cobre a operação.
---

# Fabric REST toolkit

Scripts em `scripts/` que falam com as APIs do Fabric, do Power BI e do Graph usando o token do Azure CLI. São a base das outras skills deste repositório.

## Configuração (uma vez)

1. Copie `config/ambiente.example.json` para `config/ambiente.local.json` (fica fora do Git) e preencha `tenant_id`, os workspaces e o SQL endpoint.
2. Faça `az login --tenant <tenant> --allow-no-subscriptions`. **Nunca troque a conta padrão do az**: os scripts sempre passam `--tenant`.
3. Rode tudo com `python -I` (modo isolado).

## Quando usar qual

| Preciso de... | Comando |
|---|---|
| Ver a definição de um modelo ou relatório (TMDL / PBIR) | `python -I scripts/export_item.py <ws> <item> <pasta>` |
| Publicar uma alteração em item de **dev** | `python -I scripts/deploy_item.py <ws> <item> --baseline <pasta> --patch <patch.py> [--refresh]` |
| Conferir valor de medida / reproduzir erro de visual | `python -I scripts/dax_query.py consulta.dax <model_id>` |
| Validar contra a fonte (T-SQL no SQL endpoint) | `powershell -File scripts/sql_endpoint.ps1 -File consulta.sql [-Server ...] [-Database lk_x]` (é `-Database`, não `-Db`: `-db` conflita com o alias de `-Debug`) |
| Chamada avulsa (apps, usuários, roles) | `from fabric_api import fabric, pbi, graph, listar` |

## Endpoints mais usados

| O quê | API |
|---|---|
| Itens do workspace | `fabric GET /workspaces/{ws}/items` |
| getDefinition / updateDefinition | `fabric POST /workspaces/{ws}/items/{id}/getDefinition` (LRO 202 → `/operations/{id}/result`) |
| Conexões de um modelo (SSO x identidade fixa) | `fabric GET /workspaces/{ws}/items/{id}/connections` |
| Roles de segurança OneLake | `fabric GET/POST /workspaces/{ws}/items/{lakehouse}/dataAccessRoles` |
| Apps e relatórios do app | `pbi GET /apps`, `/apps/{id}/reports` |
| Usuários do workspace / do modelo | `pbi GET /groups/{ws}/users`, `/groups/{ws}/datasets/{id}/users` |
| Fontes do modelo | `pbi GET /groups/{ws}/datasets/{id}/datasources` |
| Refresh | `pbi POST /groups/{ws}/datasets/{id}/refreshes` `{"type":"full"}` |
| Usuário convidado no Entra | `graph GET /users/{nome}_{dominio}%23EXT%23@{tenant}.onmicrosoft.com` |

## Regras de segurança

- `deploy_item.py` só em itens **_dev**. Produção é publicada pelo dono do ambiente (via Git / pipeline).
- O deploy aborta se o item mudou desde a sua exportação de baseline. Nunca contorne isso: exporte de novo e refaça a análise.
- Guarde a baseline antes de qualquer patch: ela é o seu "desfazer".
- Se uma consulta em produção for negada pela política de permissões, não procure outro caminho: trabalhe no dev ou peça ao usuário.
- Leitura (`GET`, `getDefinition`, `executeQueries`) é livre. Escrita em recurso compartilhado (roles, conexões, permissões, renomear) precisa de "sim" explícito do usuário.

## Erros comuns

| Sintoma | Causa |
|---|---|
| `executeQueries` devolve 200 com `rows: []` | Leia o campo `error` (o `dax_query.py` já imprime) |
| `getDefinition` responde 202 | É LRO: espere `/operations/{id}` ficar `Succeeded` e leia `/result` |
| MCP do Fabric lista workspaces de outra empresa | O MCP está em outro tenant: use estes scripts com `--tenant` |
| Graph 404 buscando `nome@empresa.com` | O usuário é convidado: o UPN é `nome_empresa.com#EXT#@tenant.onmicrosoft.com` |
| Graph 403 em `$search` / `$filter` | Falta permissão de diretório: busque pelo UPN direto |
| `InsufficientScopes` em `/admin/...` | API de administrador do Fabric: peça ao admin ou confira pela interface |
