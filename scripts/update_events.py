"""Baixa a agenda da semana (ForexFactory/FairEconomy) e grava events.json.

Mantém só eventos dos EUA (USD) de impacto Alto e Médio. Eventos futuros que já
estavam no arquivo continuam lá, então a agenda vai se acumulando semana a semana.
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

FEEDS = [
    "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "https://nfs.faireconomy.media/ff_calendar_nextweek.json",
]
OUT = os.path.join(os.path.dirname(__file__), "..", "events.json")

# Tradução dos nomes mais comuns para português
PT = {
    "CPI m/m": "CPI EUA (mensal)", "CPI y/y": "CPI EUA (anual)",
    "Core CPI m/m": "Núcleo do CPI (mensal)", "PPI m/m": "PPI EUA (mensal)",
    "Core PPI m/m": "Núcleo do PPI (mensal)", "Non-Farm Employment Change": "Payroll (NFP)",
    "Unemployment Rate": "Taxa de desemprego", "Average Hourly Earnings m/m": "Salário médio por hora",
    "Retail Sales m/m": "Vendas no varejo", "Core Retail Sales m/m": "Vendas no varejo (núcleo)",
    "Unemployment Claims": "Pedidos de seguro-desemprego", "Federal Funds Rate": "Decisão de juros FOMC",
    "FOMC Statement": "Comunicado do FOMC", "FOMC Press Conference": "Coletiva do presidente do Fed",
    "FOMC Meeting Minutes": "Ata do FOMC", "FOMC Economic Projections": "Projeções do FOMC",
    "Advance GDP q/q": "PIB EUA (prévia)", "Prelim GDP q/q": "PIB EUA (2ª estimativa)",
    "Final GDP q/q": "PIB EUA (3ª estimativa)", "Core PCE Price Index m/m": "Núcleo do PCE",
    "ISM Manufacturing PMI": "ISM industrial", "ISM Services PMI": "ISM de serviços",
    "JOLTS Job Openings": "Vagas de emprego (JOLTS)", "ADP Non-Farm Employment Change": "ADP emprego privado",
    "CB Consumer Confidence": "Confiança do consumidor (CB)",
    "Prelim UoM Consumer Sentiment": "Sentimento do consumidor Michigan (prévia)",
    "Durable Goods Orders m/m": "Pedidos de bens duráveis", "Trade Balance": "Balança comercial",
}
IMP = {"High": "high", "Medium": "med"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "painel-xauusd/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    now = datetime.now(timezone.utc)
    try:
        old = json.load(open(OUT, encoding="utf-8")).get("events", [])
    except Exception:
        old = []

    fresh, got_any = [], False
    for url in FEEDS:
        try:
            items = fetch(url)
            got_any = True
        except Exception as e:  # semana seguinte às vezes ainda não existe
            print("aviso:", url, e)
            continue
        for it in items:
            if it.get("country") != "USD" or it.get("impact") not in IMP:
                continue
            try:
                t = datetime.fromisoformat(it["date"]).astimezone(timezone.utc)
            except Exception:
                continue
            title = it.get("title", "")
            fresh.append({
                "t": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "name": PT.get(title, title),
                "imp": IMP[it["impact"]],
                "forecast": it.get("forecast") or "",
                "previous": it.get("previous") or "",
                "fomc": title.startswith("FOMC") or title == "Federal Funds Rate",
            })

    if not got_any:
        print("nenhum feed respondeu; arquivo mantido")
        return

    # semanas cobertas pelo feed substituem o que havia; o resto antigo fica
    if fresh:
        lo = min(e["t"] for e in fresh)[:10]
        hi = max(e["t"] for e in fresh)[:10]
        old = [e for e in old if not (lo <= e["t"][:10] <= hi)]
    cutoff = (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    events = sorted({(e["t"], e["name"]): e for e in old + fresh if e["t"] >= cutoff}.values(),
                    key=lambda e: e["t"])

    json.dump({"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "ForexFactory (FairEconomy feed)",
               "events": events}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(events), "eventos gravados")


if __name__ == "__main__":
    main()
