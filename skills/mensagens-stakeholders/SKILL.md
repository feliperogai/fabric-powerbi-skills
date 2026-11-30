---
name: mensagens-stakeholders
description: Use quando o usuário pede para escrever, responder, resumir ou melhorar uma mensagem de Teams, e-mail ou chamado sobre o trabalho de dados/BI (acesso liberado, entrega de página, pedido de validação, explicação de regra, recomendação técnica, resumo de solicitação), ou para "corrigir meu texto".
---

# Mensagens para stakeholders

## Princípio

O usuário quer textos **diretos, curtos e com cara de gente**. Escreva o texto pronto para colar; **nunca envie** (nem por conector).

## Formato por canal

| Canal | Forma |
|---|---|
| **Teams** | 2 a 6 linhas, tom de conversa ("Oie, Ana!"), sem títulos, no máximo uma lista curta. Pode usar "fiz", "subi", "dá uma olhada?" |
| **E-mail** | Saudação, 1 frase de contexto, o que foi feito (lista curta), próximo passo / pedido de validação, assinatura. Sem jargão técnico desnecessário |
| **Resposta a chamado / solicitação** | O que foi pedido (1 linha), o que foi feito, o que falta e de quem depende |
| **"Corrija meu texto"** | Mantenha a voz e a estrutura do usuário; corrija ortografia e clareza. Não reescreva do zero |

## Estrutura padrão (entrega)

```
Oie, <nome>! <O que foi feito em 1 frase>.
- <item 1>
- <item 2>
<Pedido: pode validar X? / Próximo passo: Y>.
```

## Regras

- **Só o porquê essencial.** "Explique muito pouco": um motivo por decisão, sem passo a passo técnico.
- **Números corretos**: confira se colunas e anos não estão trocados (ano corrente × anterior). Se citar métricas, liste as **fontes e medidas** usadas quando pedirem validação do resultado.
- **Recomendações com escolha**: quando a recomendação técnica tira autonomia do usuário de negócio (ex.: refazer no lakehouse em vez de no modelo), deixe claro que é **recomendação**, com prós, contras e prazo, e que a decisão é do cliente.
- **Acesso liberado**: diga o que foi liberado, o link do app e o que fazer se não abrir. Não exponha IDs internos nem o nome de roles se o destinatário não precisa saber.
- **Sem promessas que você não verificou** ("está tudo certo"). Diga "pode validar?".
- Em português do Brasil, a menos que o destinatário seja de fora.

## Ajustes que o usuário costuma pedir

| Pedido | Ajuste |
|---|---|
| "mais resumido / menos detalhado" | Corte pela metade; mantenha só o resultado e o pedido |
| "mais natural para o Teams" | Tire títulos e bullets longos; frases curtas |
| "parecer humano" | Sem frases de robô ("Segue abaixo o detalhamento..."); use o tom do usuário |
| "não tá faltando X na msg?" | Releia o pedido original e confira item por item antes de reenviar |
