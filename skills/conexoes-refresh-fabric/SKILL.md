---
name: conexoes-refresh-fabric
description: Use quando o refresh de um modelo semântico falha, quando um modelo funciona em um workspace e não em outro depois do deploy, quando um relatório não carrega o esquema ou dá "credenciais inválidas", ou quando é preciso trocar a fonte (SQL / Import → Direct Lake, outro tenant → lakehouse próprio) ou vincular conexão de nuvem, gateway ou SharePoint. Também para otimizar refresh lento.
---

# Conexões e refresh no Fabric

## Mapa rápido de diagnóstico

| Sintoma | Causa provável | Ação |
|---|---|---|
| Refresh ok no workspace de origem, falha após deploy | Conexão não vinculada no destino (credenciais não vão com o deploy) | Configurações do modelo → Conexões de nuvem → vincular a uma conexão compartilhada |
| "Não é possível carregar o modelo / esquema" | Modelo sem permissão de leitura nos dados (SSO) ou fonte sem credencial | Conferir conexões do item e o acesso do usuário (skill `liberar-acesso-dashboards`) |
| Tabela calculada sobre Direct Lake falha no deploy | Direct Lake + SSO bloqueia colunas/tabelas calculadas | Use medida ou calc group; conexão explícita só com aprovação |
| SharePoint falha | Conta da credencial sem acesso à pasta | O usuário entra com a conta que abre a pasta (Gerenciar conexões → Editar credenciais) |
| Consulta Power Query falha quando o arquivo não existe | M sem tratamento | `try ... otherwise #table(...)` vazio para o refresh não falhar |
| Refresh lento / alto consumo de CU | Import de tabela grande, transformação no Power Query, colunas sem uso | Levar a transformação para o lakehouse, Direct Lake, remover colunas, refresh incremental |

## Regras

- **Vincular conexão, criar conexão de nuvem e trocar credencial são alterações compartilhadas**: peça aprovação, diga qual conta vai ser usada e o que ela expõe.
- **Login e senha são do usuário.** Quando precisar de credencial, peça que ele entre no navegador do app e avise quando terminar.
- Prefira **conexão de nuvem** (sem gateway) para SQL endpoint e OneLake do Fabric. Gateway só para fontes on-premises.
- Direct Lake on OneLake com conexão `Automatic` = SSO: o leitor precisa de acesso aos dados.

## Trocar fonte para Direct Lake (ex.: tabela de outro tenant → lakehouse próprio)

1. Exporte o modelo (baseline) e liste o que a tabela antiga tem: colunas usadas, colunas calculadas, relacionamentos e medidas.
2. Adicione a tabela Direct Lake do lakehouse próprio e recrie os relacionamentos e as colunas que existiam (no lakehouse, se forem calculadas).
3. Aponte medidas e visuais para a nova tabela e remova a antiga só com aprovação.
4. Faça refresh completo e compare totais e quebras antes/depois.

## Estudo de capacidade (só analisar)

Para "atualizar de 30 em 30 minutos" ou "por que a VM do gateway consome tanto":
- estime o custo do refresh atual (duração × frequência) no Capacity Metrics;
- verifique sobreposição de agendas e limites de refresh;
- liste os riscos (throttling, fila, impacto em outros relatórios) e as alternativas (Direct Lake, incremental, pipeline em horários alternados);
- **não altere agendas** sem pedido.
