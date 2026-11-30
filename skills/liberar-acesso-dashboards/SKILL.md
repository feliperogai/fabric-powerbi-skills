---
name: liberar-acesso-dashboards
description: Use quando alguém pede para liberar, conferir ou explicar o acesso de um usuário (ou lista de e-mails) a dashboards do Power BI / Fabric. Cobre aplicativo, permissão no modelo semântico, lakehouse e roles de segurança do OneLake, e também usuário que "não consegue ver", visual em branco, "erro ao buscar dados" ou "credencial inválida".
---

# Liberar acesso a dashboards (app + modelo + OneLake)

## Princípio

Um relatório só abre com dados quando as **quatro camadas** estão liberadas. O app sozinho não basta quando o modelo é Direct Lake com SSO: o usuário lê o lakehouse com a própria identidade.

| Camada | Onde se libera | Como conferir |
|---|---|---|
| 1. App / audiência | App do workspace de produção → Audiência | Usuário vê o relatório no menu do app |
| 2. Modelo semântico (Read) | Vem junto com o app; ou Compartilhar modelo | `GET /groups/{ws}/datasets/{id}/users` |
| 3. Lakehouse (item Read, **sem** ReadAll) | Lakehouse → Gerenciar permissões | Interface (a API de item é só para admin) |
| 4. Role do OneLake que cobre **cada tabela** do modelo | Lakehouse → Gerenciar segurança do OneLake | `GET .../dataAccessRoles` |

Se a conexão do modelo for **identidade fixa** (conexão de nuvem com conta de serviço), as camadas 3 e 4 não se aplicam ao usuário final.

## Fluxo

1. **Identificar os relatórios**: pelo print do menu do app ou pelos nomes. Confirme se é o app de produção ou o `[DEV]`.
2. **Diagnosticar (só leitura)**:
   `python -I scripts/mapear_acesso.py --app "<nome do app>" --usuario <email> --relatorios "A,B"`
   A saída mostra por relatório: leitura no modelo, SSO ou fixo, tabelas e roles que cobrem cada tabela, com `(JA ESTA)` quando o usuário já está nela.
3. **Montar a resposta**: diga o que já existe e o que falta, camada por camada. Destaque tabelas sem nenhuma role (ninguém fora dos admins consegue lê-las).
4. **Pedir aprovação**: roles do OneLake são recurso compartilhado. Pergunte antes de alterar e liste exatamente o que vai mudar (roles, role nova e caminhos).
5. **Aplicar** (após o "sim"):
   `python -I scripts/onelake_roles.py --ws <ws_lakehouse> --lakehouse <id> --object-id <oid> --roles r1,r2 [--criar-role nome:/Tables/schema/tabela]`
   O script grava `roles_antes_*.json` e confere que só o usuário entrou e nada mais mudou.
6. **Avisar o que não dá para verificar**: o compartilhamento do lakehouse (camada 3) e a propagação, que pode levar alguns minutos. Peça para o usuário testar.

## Regras

- Escopo é **só o que foi pedido**: liberou um usuário, não adicione outros leitores "por coerência". Se notar outros sem acesso, pergunte.
- Prefira **adicionar a uma role existente** que já cobre exatamente as tabelas. Crie role nova só quando nenhuma cobre a tabela, com o nome do dashboard ou da área (`vendas`, `financeiro`).
- Nunca use `ReadAll` no lakehouse para "resolver rápido": isso joga o usuário na `DefaultReader` (`*`) e ele passa a ver o lakehouse inteiro.
- Nunca use o PUT em lote de `dataAccessRoles`: ele substitui todas as roles. Use o POST de role única com `If-Match` (etag), como o script faz.
- Não clique em "Solicitar acesso" nem altere grupos do Entra sem aprovação.

## Pegadinhas que já aconteceram

| Sintoma | Causa / ação |
|---|---|
| Graph não acha `nome@empresa.com` | É convidado: UPN `nome_empresa.com#EXT#@tenant.onmicrosoft.com` |
| Usuário no app, visual "não foi possível carregar" | Faltam as camadas 3 e 4 (Direct Lake SSO) |
| Usuário vê alguns visuais e outros não | Uma das tabelas do modelo não está em nenhuma role dele |
| Excel / consulta externa: "credenciais inválidas" | Usuário de dois tenants (membro em um, convidado no outro): precisa entrar com a conta do tenant certo. O compartilhamento entre tenants depende do admin |
| Usuário edita notebook mas não cria | Configuração do tenant limita quem cria itens do Fabric (grupo de segurança), ou falta capacidade no workspace. Não o coloque em grupo amplo sem avaliar a governança (skill `governanca-workspaces-fabric`) |

## Resposta padrão ao usuário (curta)

```
Para <usuário> abrir <dashboards>:
- App: <ok / falta incluir na audiência X>
- Modelos: <ok, já tem leitura>
- OneLake (lakehouse <nome>): <roles> ← falta
- Ponto de atenção: <tabela sem role / lakehouse precisa estar compartilhado>
Quer que eu aplique?
```
