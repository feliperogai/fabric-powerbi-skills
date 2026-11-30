"""Inventario (somente leitura) de quando cada item de um workspace atualiza.

Lista, por item: tipo, agenda (pipelines, notebooks, dataflows via Job Scheduler do Fabric;
modelos semanticos via refreshSchedule do Power BI) e a ultima execucao com status.

uso: python -I inventario_atualizacao.py <workspace_id> [<workspace_id> ...] [--csv saida.csv]
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "fabric-rest-toolkit" / "scripts"))
from fabric_api import fabric, listar, pbi  # noqa: E402

JOB_TYPES = {"DataPipeline": "Pipeline", "Notebook": "RunNotebook", "Dataflow": "Refresh",
             "SparkJobDefinition": "sparkjob", "CopyJob": "CopyJob"}


def agenda_fabric(ws, item, job):
    s, _, r = fabric("GET", f"/workspaces/{ws}/items/{item}/jobs/{job}/schedules")
    if s != 200:
        return "-"
    partes = []
    for sch in r.get("value", []):
        if not sch.get("enabled"):
            continue
        c = sch.get("configuration", {})
        quando = c.get("times") or (f"a cada {c.get('interval')} min" if c.get("interval") else "")
        dias = c.get("weekdays") or ""
        partes.append(f"{c.get('type')} {quando} {dias} ({c.get('localTimeZoneId', '')})".strip())
    return "; ".join(partes) or "sem agenda ativa"


def ultima_exec_fabric(ws, item):
    s, _, r = fabric("GET", f"/workspaces/{ws}/items/{item}/jobs/instances")
    if s != 200 or not r.get("value"):
        return "-", "-"
    j = sorted(r["value"], key=lambda x: x.get("startTimeUtc") or "")[-1]
    return j.get("startTimeUtc", "-"), j.get("status", "-")


def agenda_modelo(ws, ds):
    s, _, r = pbi("GET", f"/groups/{ws}/datasets/{ds}/refreshSchedule")
    if s != 200:
        return "Direct Lake / sem agenda" if s == 404 else f"erro {s}"
    if not r.get("enabled"):
        return "agenda desativada"
    return f"{','.join(r.get('days', []))} {','.join(r.get('times', []))} ({r.get('localTimeZoneId', '')})"


def ultima_exec_modelo(ws, ds):
    s, _, r = pbi("GET", f"/groups/{ws}/datasets/{ds}/refreshes?$top=1")
    if s != 200 or not r.get("value"):
        return "-", "-"
    v = r["value"][0]
    return v.get("endTime") or v.get("startTime", "-"), v.get("status", "-")


def main():
    args = sys.argv[1:]
    saida = None
    if "--csv" in args:
        i = args.index("--csv"); saida = args[i + 1]; args = args[:i] + args[i + 2:]
    if not args:
        raise SystemExit(__doc__)
    linhas = []
    for ws in args:
        for it in listar("fabric", f"/workspaces/{ws}/items"):
            t = it["type"]
            if t == "SemanticModel":
                ag = agenda_modelo(ws, it["id"]); quando, st = ultima_exec_modelo(ws, it["id"])
            elif t in JOB_TYPES:
                ag = agenda_fabric(ws, it["id"], JOB_TYPES[t]); quando, st = ultima_exec_fabric(ws, it["id"])
            else:
                continue
            linhas.append({"workspace": ws, "tipo": t, "item": it["displayName"], "agenda": ag,
                           "ultima_execucao": quando, "status": st})
    for l in sorted(linhas, key=lambda x: (x["tipo"], x["item"])):
        print(f"{l['tipo']:<14} {l['item'][:45]:<45} | {l['agenda'][:60]:<60} | {l['ultima_execucao']} {l['status']}")
    if saida:
        with open(saida, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()) if linhas else ["item"], delimiter=";")
            w.writeheader(); w.writerows(linhas)
        print("csv:", saida)


if __name__ == "__main__":
    main()
