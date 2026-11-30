---
name: governanca-workspaces-fabric
description: Use quando a dúvida é sobre funções de workspace (Admin, Member, Contributor, Viewer), grupos do Entra, compartilhamento de item, usuários convidados ou de outro tenant, workspace de testes ("sandbox"), alguém que não consegue criar item, ou como dar autonomia a uma pessoa sem quebrar a governança do Fabric.
---

# Governança de workspaces no Fabric

## Princípio

Acesso é dado no **menor nível que resolve**: item antes de workspace, Viewer antes de Contributor, grupo antes de pessoa. Toda mudança de permissão é recurso compartilhado e precisa de "sim" explícito.

## Funções do workspace

| Função | Pode | Não pode |
|---|---|---|
| Viewer | Ver itens; ler dados por SQL endpoint e relatórios (conforme OneLake security) | Editar, criar |
| Contributor | Criar e editar itens, rodar notebooks e pipelines | Gerenciar acesso, publicar app |
| Member | Tudo do Contributor + compartilhar itens, publicar e atualizar app | Remover admins, excluir workspace |
| Admin | Tudo | — |

Pontos que confundem:
- Dentro de um workspace, **não existe "admin que não vê o que o outro faz"**: toda função de edição enxerga todos os itens. Para isolar trabalho, use **workspaces separados** e Git para juntar.
- Contributor também lê **todos os dados** do lakehouse do workspace. A OneLake security restringe Viewer e quem tem acesso só ao item.
- Para **criar** itens do Fabric (notebook, lakehouse), a pessoa precisa da função no workspace **e** do tenant setting que libera a criação (às vezes limitado a um grupo de segurança), além de capacidade Fabric no workspace. Editar um item existente não exige o mesmo.

## Padrões recomendados

- **Por ambiente**: `<area>_dev` (time edita), `<area>_prd` (só o dono publica; leitores pelo app).
- **Dados × BI**: workspace de dados (lakehouses, pipelines) separado do de relatórios. Leitores nunca entram no workspace de dados: recebem o item compartilhado mais a role do OneLake.
- **Sandbox pessoal**: workspace próprio da pessoa como Admin, sem acesso a workspaces de produção. Ela lê dados por atalho ou compartilhamento de item. Não a coloque em grupo amplo só para resolver uma permissão de criação, porque o grupo pode dar acesso a todos os workspaces.
- **Grupos do Entra** por função (`bi-dev-editores`, `bi-leitores-financeiro`), não pessoas soltas.

## Convidados e dois tenants

- Convidado (B2B) tem UPN `nome_dominio#EXT#@tenant.onmicrosoft.com`. Use esse UPN no Graph e nas roles.
- Quem é **membro em um tenant e convidado em outro** precisa entrar no tenant certo (seletor de locatário). Excel, Power BI Desktop e conectores costumam usar o tenant de origem e dar "credenciais inválidas".
- Compartilhar modelo semântico com usuário externo usando-o no tenant dele depende de configuração de administrador nos **dois** tenants. Diga isso em vez de tentar contornar.

## Diagnóstico "não consigo ..."

1. Qual tenant e qual conta? (membro × convidado)
2. Função no workspace (`GET /groups/{ws}/users`) e permissões no item.
3. Licença (Pro/PPU) e capacidade do workspace.
4. Tenant settings relevantes: criação de itens Fabric, compartilhamento externo, exportação.
5. OneLake security, quando o problema é ler dados (skill `liberar-acesso-dashboards`).

## Não faça

- Não adicione ninguém como Admin ou Member "para destravar".
- Não altere tenant settings nem grupos do Entra sem aprovação de quem os administra.
