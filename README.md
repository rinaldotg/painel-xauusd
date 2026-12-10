# Painel XAUUSD – Semáforo de entrada

Painel para operar ouro (XAUUSD) sem entrar na hora errada. Ele mostra:

- um semáforo (vermelho, amarelo ou verde) para notícias dos EUA, aberturas e fechamentos de sessão, rollover e fim de semana;
- relógios de Brasília, Sydney, Tóquio, Londres, Nova York e do servidor MT5;
- uma linha do tempo de 24h com as kill zones;
- as próximas notícias, com contagem regressiva.

**Agenda automática:** o GitHub Actions (`.github/workflows/atualizar-agenda.yml`) roda todo dia, baixa a agenda da semana (feed público da ForexFactory, só USD de impacto alto e médio) e grava `events.json`. Para rodar na hora, abra a aba **Actions**, clique em **Atualizar agenda de notícias** e depois em **Run workflow**.

Não é recomendação de investimento.
