---
name: documentacao-tecnica-indicador
description: Use quando o usuário pede a documentação técnica de um indicador ou dashboard (NPS, Aging, Taxa de Contato etc.) seguindo um documento modelo .docx existente, com prints do modelo semântico, do pipeline e do relatório.
---

# Documentação técnica de indicador (seguindo o modelo)

## Princípio

O documento novo é **idêntico em estrutura** ao modelo que o usuário passou (seções, ordem, estilos, tabelas, cabeçalho e rodapé). Muda só o conteúdo. Os prints são **telas reais**, nunca ilustrações inventadas.

## Fluxo

1. **Ler o modelo** (`.docx`): extraia as seções, os títulos e as tabelas (pandoc / unzip). Liste a estrutura para usar como checklist.
2. **Levantar o conteúdo do indicador novo**:
   - origem: pipeline/notebook → tabelas do lakehouse (schema.tabela, colunas usadas, frequência de atualização);
   - modelo semântico: tabelas, relacionamentos, medidas principais (nome, regra, DAX resumido);
   - relatório: páginas, visuais, filtros e regras de negócio;
   - acessos: app, roles do OneLake;
   - responsáveis e glossário.
   Tudo vem do item real (`export_item.py`, `dataAccessRoles`, agendas de refresh). Não invente horário de atualização: consulte.
3. **Prints**: peça ao usuário para entrar no Fabric no navegador do app e capture as telas do pipeline, do modelo semântico, do SQL endpoint e das páginas do relatório. Se o painel estiver pequeno, peça para alargar.
4. **Gerar o .docx** copiando o modelo (unzip → editar `word/document.xml` → zip) para herdar estilos. Valide renderizando para PDF e olhando as páginas.
5. **Entregar** o arquivo na pasta do projeto, com o caminho e o botão de download.

## Checklist de conteúdo

- [ ] Objetivo do indicador e público
- [ ] Fórmula em linguagem de negócio + medidas DAX
- [ ] Fontes (lakehouse, tabelas, colunas) e frequência de atualização
- [ ] Fluxo de dados (pipeline → lakehouse → modelo → relatório → app)
- [ ] Páginas e filtros do relatório
- [ ] Regras e exceções (nulos, filiais, tipos de processo)
- [ ] Acessos necessários
- [ ] Prints reais em cada seção que o modelo tem print

## Não faça

- Não mude a formatação do modelo "para ficar melhor".
- Não use dados de exemplo no lugar dos reais. Se faltar informação, marque `[PENDENTE: ...]` e liste no fim da resposta.
