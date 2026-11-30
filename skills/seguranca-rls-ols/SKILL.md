---
name: seguranca-rls-ols
description: Use quando cada leitor deve ver só uma parte dos dados (gestor vê só a própria unidade, vendedor só os próprios clientes) ou quando colunas e tabelas devem ficar escondidas para alguns perfis. Cobre RLS e OLS no modelo semântico, segurança de linha no OneLake e no SQL endpoint, e a escolha entre elas.
---

# Segurança de linha e de objeto (RLS / OLS)

## Onde aplicar

| Camada | Protege | Quando usar |
|---|---|---|
| **RLS no modelo semântico** | O que o leitor vê nos relatórios daquele modelo | Caso padrão para relatórios |
| **OLS no modelo** | Tabelas ou colunas inteiras (ex.: salário) | Perfis que não podem nem ver que a coluna existe |
| **OneLake security (roles com filtro de linha/coluna)** | O dado em qualquer motor que leia o OneLake (Spark, SQL endpoint, Direct Lake) | Mesma regra para relatórios e acesso direto aos dados |
| **RLS no SQL endpoint / warehouse** | Consultas T-SQL | Acesso por SQL; atenção: faz modelos Direct Lake sobre o SQL endpoint caírem para DirectQuery |

Regra: aplique **o mais perto do dado** que atende todos os consumos, e não duplique a mesma regra em camadas diferentes sem necessidade.

## RLS dinâmico no modelo (padrão)

1. Tabela de segurança `dSegurancaUsuario` (email, unidade), mantida na origem, não à mão no modelo.
2. Relacionamento `dSegurancaUsuario[unidade]` → `dUnidade[unidade]` (ou filtro na role).
3. Role "Leitor" com o filtro:
   ```dax
   'dSegurancaUsuario'[email] = USERPRINCIPALNAME ()
   ```
4. Exceções (diretoria vê tudo): role separada sem filtro, ou linha especial ("*") tratada no DAX.
5. Atribua pessoas ou grupos às roles no serviço (Segurança do modelo).

Cuidados:
- `USERPRINCIPALNAME()` devolve o UPN. Para **convidados**, o UPN pode ser `nome_dominio#EXT#@...`: guarde as duas formas ou normalize.
- Workspace Admin, Member e Contributor **não são filtrados** por RLS. Teste com Viewer.
- Direção de filtro: a segurança precisa propagar da dimensão para as fatos; relacionamentos bidirecionais podem vazar ou bloquear demais.

## OLS

Definida por role, por tabela ou coluna (`metadataPermission: none` no TMDL / Tabular Editor). Visuais que usam o objeto escondido **quebram** para quem não tem acesso: crie páginas por perfil ou medidas que não dependam da coluna.

## Validação

- "Exibir como função" no serviço, com um usuário de cada perfil.
- Consulta DAX com `EVALUATE` e `CustomData`/impersonação (`executeQueries` com `impersonatedUserName`) comparando totais por perfil.
- Teste o caso de **usuário sem linha** na tabela de segurança: ele deve ver nada, não tudo.

## Não faça

- Não use RLS como única proteção quando os leitores também têm acesso ao lakehouse ou ao SQL endpoint: proteja também essa camada.
- Não crie role por pessoa. Use dados de segurança + uma role dinâmica.
- Alterar roles e atribuições é mudança de segurança: peça aprovação.
