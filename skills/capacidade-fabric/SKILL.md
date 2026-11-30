---
name: capacidade-fabric
description: Use quando a dúvida é sobre consumo da capacidade do Fabric (CU, throttling, "capacidade estourada", relatórios lentos em certos horários), sobre o impacto de aumentar a frequência de atualização (ex.: a cada 30 minutos), sobre o custo de um refresh ou notebook, ou sobre a VM do gateway on-premises com CPU/memória alta.
---

# Capacidade do Fabric e gateway

## Princípio

Estudo de capacidade **só analisa e estima**. Nenhuma agenda, SKU ou configuração é alterada sem pedido. A resposta traz números do Capacity Metrics, não impressões.

## Como a capacidade cobra

- Tudo consome **CU (capacity units)**. Operações **interativas** (consultas de relatório) são suavizadas em minutos; operações em **segundo plano** (refresh, notebook, pipeline) são suavizadas em 24 horas.
- Quando o consumo suavizado passa de 100%, o Fabric aplica **throttling em etapas**: primeiro atrasa consultas interativas, depois as rejeita, e por fim rejeita também trabalhos em segundo plano. Uma carga pesada de madrugada pode deixar os relatórios lentos durante o dia, por causa da suavização.
- Fonte oficial do consumo: app **Microsoft Fabric Capacity Metrics** (por item, por operação, por janela de tempo).

## Estudo "atualizar a cada N minutos"

1. No Capacity Metrics, pegue o CU de **uma** execução de cada item da cadeia (pipeline, notebook, refresh do modelo).
2. Projete: CU por execução × execuções por dia, somado ao consumo atual de fundo.
3. Compare com a capacidade da SKU (CU/s × 86.400 por dia) e veja a folga nos horários de pico.
4. Riscos: sobreposição (próxima execução começa antes da anterior acabar), fila de refresh, throttling dos relatórios e limite de refreshes por dia em Import.
5. Alternativas mais baratas: Direct Lake (não precisa de refresh de dados), refresh incremental, atualizar só a tabela que muda, janela de horário comercial em vez de 24h.

Entregue uma tabela: cenário atual × cenário proposto, CU/dia, % da capacidade e risco.

## Gateway on-premises (VM com consumo alto)

1. **Quem usa**: liste as fontes e conexões do gateway e quais modelos e dataflows passam por ele. Itens que leem do Fabric (OneLake, SQL endpoint) **não precisam** de gateway: mova-os para conexão de nuvem.
2. **Quando**: cruze os picos de CPU e memória da VM com as agendas de refresh (skill `inventario-atualizacao-fabric`).
3. **O quê**: Power Query pesado (merges, ordenações, colunas calculadas no M) roda **na VM do gateway**. Logs do gateway (`GatewayPerformance`, `QueryExecutionReport`) mostram as consultas mais caras.
4. **Ações**:
   - escalonar agendas;
   - empurrar transformação para a fonte ou para o lakehouse;
   - remover colunas;
   - usar refresh incremental;
   - dimensionar a VM (CPU, RAM, disco SSD para o spool);
   - montar um cluster de gateways.
5. Mantenha o gateway atualizado e na mesma região dos dados.

## Não faça

- Não pause nem redimensione a capacidade.
- Não mude agendas de outros times; proponha.
