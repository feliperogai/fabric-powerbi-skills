---
name: app-powerbi-audiencias
description: Use quando for publicar ou atualizar um aplicativo (app) do Power BI / Fabric, configurar audiências, seções e navegação do menu, links entre relatórios do app, link de primeiro acesso para usuários novos, ou quando alguém "não vê o relatório no app".
---

# App do Power BI: publicação, audiências e navegação

## Princípio

O app é a **porta de entrada dos leitores**: ninguém de negócio deve precisar de acesso ao workspace. A audiência controla **qual relatório cada grupo vê**. Os dados por trás ainda dependem do modelo e do OneLake (skill `liberar-acesso-dashboards`).

## Como funciona

- Um workspace = um app. O app mostra uma "foto" do workspace: mudanças em relatórios só chegam aos leitores quando alguém clica em **Atualizar app**. Mudança só de dados aparece na hora.
- **Audiências**: cada uma tem conteúdo visível e pessoas ou grupos. Quem está em uma audiência ganha leitura nos modelos dos relatórios que ela vê.
- **Navegação**: seções (com ou sem submenu), ordem dos itens, links externos e relatórios ocultos de uma audiência.
- Itens novos do workspace **não entram** automaticamente nas audiências existentes. Marque em cada uma.

## Fluxo para publicar / atualizar

1. Confira no workspace de **produção** que relatórios e modelos estão certos (deploy feito, refresh ok).
2. Em Editar app → Conteúdo, inclua os itens novos. Em Navegação, organize as seções.
3. Em Audiência, marque quem vê o quê. Prefira grupos do Entra a pessoas.
4. Clique em **Atualizar app** e avise que a mudança vale para todos os leitores.
5. Teste com um usuário leitor (ou "visualizar como") cada audiência.

Publicar ou atualizar o app é ação do dono do workspace (Member/Admin). Prepare a lista de mudanças e peça confirmação.

## Links

| Para | Formato |
|---|---|
| Relatório dentro do app | `https://app.fabric.microsoft.com/groups/me/apps/<appId>/reports/<reportId>/<pageId>?ctid=<tenantId>` |
| Primeiro acesso de usuário novo | Link do app (`/groups/me/apps/<appId>`); na primeira abertura o app é instalado para ele |
| Botão/menu em um relatório que leva a outro relatório do app | O link do app acima, não o link do workspace (o leitor não tem acesso ao workspace) |

## "Não vejo o relatório no app"

1. O relatório está no conteúdo do app **e** marcado na audiência da pessoa?
2. Clicaram em Atualizar app depois de incluir?
3. A pessoa está no grupo da audiência? (Grupo aninhado pode demorar a propagar.)
4. O link enviado é do app ou do workspace?
5. Vê o relatório mas sem dados: problema de modelo/OneLake, não de app.

## Mensagem de acesso liberado

Use a skill `mensagens-stakeholders`: o que foi liberado, o link do app e o que fazer se não abrir. Sem IDs internos.
