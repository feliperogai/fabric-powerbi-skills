"""Cliente minimo para as APIs do Fabric, Power BI e Microsoft Graph usando o token do Azure CLI.

Configuracao (nesta ordem de prioridade):
  1. variaveis de ambiente FABRIC_TENANT_ID e AZ_CLI
  2. config/ambiente.local.json na raiz do repositorio (nao versionado)

Uso como biblioteca:
    from fabric_api import fabric, pbi, graph, cfg
    status, headers, body = fabric("GET", "/workspaces")
"""
import json
import os
import pathlib
import subprocess
import time
import urllib.error
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parents[3]
RECURSOS = {
    "fabric": "https://api.fabric.microsoft.com",
    "pbi": "https://analysis.windows.net/powerbi/api",
    "graph": "https://graph.microsoft.com",
    "sql": "https://database.windows.net/",
}
BASES = {
    "fabric": "https://api.fabric.microsoft.com/v1",
    "pbi": "https://api.powerbi.com/v1.0/myorg",
    "graph": "https://graph.microsoft.com/v1.0",
}


def cfg():
    arq = RAIZ / "config" / "ambiente.local.json"
    dados = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    dados["tenant_id"] = os.environ.get("FABRIC_TENANT_ID", dados.get("tenant_id"))
    dados["az_cli"] = os.environ.get("AZ_CLI", dados.get("az_cli", "az"))
    if not dados.get("tenant_id") or dados["tenant_id"].startswith("00000000"):
        raise SystemExit("Defina tenant_id em config/ambiente.local.json ou FABRIC_TENANT_ID.")
    return dados


_cache = {}


def token(recurso):
    """Token do recurso para o tenant configurado. Sempre passa --tenant: nunca muda a conta padrao do az."""
    if recurso not in _cache:
        c = cfg()
        _cache[recurso] = subprocess.check_output(
            [c["az_cli"], "account", "get-access-token", "--tenant", c["tenant_id"],
             "--resource", RECURSOS[recurso], "--query", "accessToken", "-o", "tsv"],
            text=True).strip()
    return _cache[recurso]


def _req(api, metodo, url, corpo=None, cabecalhos=None):
    if not url.startswith("http"):
        url = BASES[api] + url
    h = {"Authorization": "Bearer " + token(api), "Content-Type": "application/json"}
    h.update(cabecalhos or {})
    dados = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(url, data=dados, headers=h, method=metodo)
    try:
        with urllib.request.urlopen(r) as resp:
            b = resp.read()
            return resp.status, dict(resp.headers), (json.loads(b) if b else None)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode(errors="ignore")[:2000]


def fabric(metodo, url, corpo=None, cabecalhos=None):
    return _req("fabric", metodo, url, corpo, cabecalhos)


def pbi(metodo, url, corpo=None, cabecalhos=None):
    return _req("pbi", metodo, url, corpo, cabecalhos)


def graph(metodo, url, corpo=None, cabecalhos=None):
    return _req("graph", metodo, url, corpo, cabecalhos)


def aguardar_lro(status, headers, body):
    """Resolve operacoes longas (202 + x-ms-operation-id) e devolve o resultado final."""
    if status != 202:
        return body
    op = headers.get("x-ms-operation-id") or headers.get("X-Ms-Operation-Id")
    while True:
        time.sleep(3)
        _, _, st = fabric("GET", f"/operations/{op}")
        if st and st.get("status") in ("Succeeded", "Failed"):
            break
    if st["status"] == "Failed":
        raise RuntimeError(json.dumps(st))
    s, _, res = fabric("GET", f"/operations/{op}/result")
    return res if s == 200 else st


def listar(api, url):
    """Pagina uma listagem (value + continuationUri / @odata.nextLink)."""
    out = []
    while url:
        s, _, d = _req(api, "GET", url)
        if s != 200:
            raise RuntimeError(f"{s} {d}")
        out += d.get("value", [])
        url = d.get("continuationUri") or d.get("@odata.nextLink")
    return out
