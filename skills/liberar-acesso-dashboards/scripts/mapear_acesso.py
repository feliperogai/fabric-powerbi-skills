"""Diagnostico (somente leitura) do que um usuario precisa para abrir relatorios de um app do Power BI.

Para cada relatorio: modelo semantico -> leitura no modelo? -> conexao (SSO ou identidade fixa)
-> lakehouse de origem -> tabelas usadas -> roles do OneLake que cobrem cada tabela -> usuario esta nelas?

uso: python -I mapear_acesso.py --app "<nome do app>" --usuario email@empresa.com [--relatorios "BACKLOG,PRODUTIVIDADE"]
"""
import argparse
import base64
import json
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "fabric-rest-toolkit" / "scripts"))
from fabric_api import aguardar_lro, cfg, fabric, graph, pbi  # noqa: E402


def object_id(email):
    """Acha o objectId no Entra: primeiro como membro, depois como convidado (#EXT#)."""
    tenant_sufixo = cfg().get("guest_upn_sufixo", "")
    candidatos = [email]
    if tenant_sufixo:
        candidatos.append(email.replace("@", "_") + tenant_sufixo)
    for upn in candidatos:
        s, _, u = graph("GET", "/users/" + urllib.parse.quote(upn) + "?$select=id,displayName,userType,userPrincipalName")
        if s == 200:
            return u
    return None


def tabelas_do_modelo(ws, modelo):
    res = aguardar_lro(*fabric("POST", f"/workspaces/{ws}/items/{modelo}/getDefinition", {}))
    tabs, fontes = set(), set()
    for p in res["definition"]["parts"]:
        t = base64.b64decode(p["payload"]).decode("utf-8", "ignore")
        for bloco in re.split(r"\n\s*partition ", t)[1:]:
            ent = re.search(r"entityName:\s*(\S+)", bloco)
            sch = re.search(r"schemaName:\s*(\S+)", bloco)
            if ent:
                tabs.add(f"{sch.group(1) if sch else 'dbo'}/{ent.group(1)}")
        fontes |= set(re.findall(r"onelake\.dfs\.fabric\.microsoft\.com/([0-9a-f-]{36})/([0-9a-f-]{36})", t))
    return tabs, fontes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True)
    ap.add_argument("--usuario", required=True)
    ap.add_argument("--relatorios", default="")
    a = ap.parse_args()
    filtro = [r.strip().upper() for r in a.relatorios.split(",") if r.strip()]

    u = object_id(a.usuario)
    print("USUARIO:", json.dumps(u, ensure_ascii=False) if u else "nao encontrado no Entra")
    oid = u["id"] if u else None

    _, _, apps = pbi("GET", "/apps")
    app = next((x for x in apps["value"] if x["name"].strip().lower() == a.app.strip().lower()), None)
    if not app:
        raise SystemExit("App nao encontrado. Apps visiveis: " + ", ".join(x["name"] for x in apps["value"]))
    ws = app["workspaceId"]
    _, _, reps = pbi("GET", f"/groups/{ws}/reports")
    roles_cache = {}

    for r in reps["value"]:
        if filtro and r["name"].upper() not in filtro:
            continue
        ds, dws = r.get("datasetId"), r.get("datasetWorkspaceId") or ws
        print(f"\n=== {r['name']}  (modelo {ds})")
        _, _, usr = pbi("GET", f"/groups/{dws}/datasets/{ds}/users")
        meu = [x for x in usr.get("value", []) if (x.get("identifier") or "").lower() == a.usuario.lower()]
        print("  leitura no modelo:", meu[0]["datasetUserAccessRight"] if meu else "NAO (falta app/audiencia ou compartilhar o modelo)")
        _, _, con = fabric("GET", f"/workspaces/{dws}/items/{ds}/connections")
        tipos = {c.get("connectivityType") for c in (con or {}).get("value", [])}
        sso = "Automatic" in tipos
        print("  conexao:", tipos, "-> SSO: usuario precisa de acesso aos dados" if sso else "-> identidade fixa: dados nao exigem acesso do usuario")
        tabs, fontes = tabelas_do_modelo(dws, ds)
        for lws, lh in fontes:
            print(f"  lakehouse {lh} (workspace {lws})  tabelas: {sorted(tabs)}")
            if lh not in roles_cache:
                s, _, rr = fabric("GET", f"/workspaces/{lws}/items/{lh}/dataAccessRoles")
                roles_cache[lh] = rr.get("value", []) if s == 200 else []
            for t in sorted(tabs):
                cobre = []
                for role in roles_cache[lh]:
                    caminhos = [v for d in role["decisionRules"] for p in d["permission"]
                                if p["attributeName"] == "Path" for v in p["attributeValueIncludedIn"]]
                    if "*" in caminhos or f"/Tables/{t}" in caminhos:
                        membros = [m["objectId"] for m in role["members"].get("microsoftEntraMembers", [])]
                        via_item = role["members"].get("fabricItemMembers")
                        marca = "(JA ESTA)" if oid in membros else ("(so quem tem ReadAll no item)" if via_item and not membros else "")
                        cobre.append(f"{role['name']}{marca}")
                print(f"    {t}: {', '.join(cobre) if cobre else 'NENHUMA ROLE COBRE ESTA TABELA'}")


if __name__ == "__main__":
    main()
