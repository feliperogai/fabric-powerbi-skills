"""Adiciona um usuario a roles do OneLake (e opcionalmente cria uma role nova) com snapshot e conferencia.

ALTERA RECURSO COMPARTILHADO: rode so depois do "sim" explicito do usuario.

uso:
  python -I onelake_roles.py --ws <ws_lakehouse> --lakehouse <id> --object-id <oid> --roles backlog,produtividade
  python -I onelake_roles.py ... --criar-role processoPreso:/Tables/fato/processo_saldo_preso[,/Tables/fato/outra]

Gera roles_antes_<data>.json e roles_depois_<data>.json na pasta atual (o "antes" e o seu desfazer).
"""
import argparse
import copy
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "fabric-rest-toolkit" / "scripts"))
from fabric_api import cfg, fabric  # noqa: E402


def gravar_role(ws, lh, role, etag=None):
    corpo = {k: role[k] for k in ("name", "kind", "decisionRules", "members") if k in role}
    cab = {"If-Match": etag} if etag else {}
    return fabric("POST", f"/workspaces/{ws}/items/{lh}/dataAccessRoles?dataAccessRoleConflictPolicy=Overwrite&preview=true",
                  corpo, cab)[:1]


def membros(role):
    return sorted(m["objectId"] for m in role["members"].get("microsoftEntraMembers", []))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", required=True)
    ap.add_argument("--lakehouse", required=True)
    ap.add_argument("--object-id", required=True)
    ap.add_argument("--roles", default="")
    ap.add_argument("--criar-role", default="", help="nome:/Tables/schema/tabela[,/Tables/...]")
    a = ap.parse_args()
    tenant = cfg()["tenant_id"]
    eu = {"tenantId": tenant, "objectId": a.object_id}
    carimbo = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    s, _, antes = fabric("GET", f"/workspaces/{a.ws}/items/{a.lakehouse}/dataAccessRoles")
    if s != 200:
        raise SystemExit(f"nao consegui ler as roles: {s} {antes}")
    pathlib.Path(f"roles_antes_{carimbo}.json").write_text(json.dumps(antes, indent=1), encoding="utf-8")
    por_nome = {r["name"]: r for r in antes["value"]}

    for nome in [n.strip() for n in a.roles.split(",") if n.strip()]:
        if nome not in por_nome:
            print(nome, "-> role nao existe, pulando")
            continue
        r = copy.deepcopy(por_nome[nome])
        lista = r["members"].setdefault("microsoftEntraMembers", [])
        if a.object_id in [m["objectId"] for m in lista]:
            print(nome, "-> ja era membro")
            continue
        lista.append(eu)
        print(nome, "->", gravar_role(a.ws, a.lakehouse, r, r.get("etag")))

    if a.criar_role:
        nome, caminhos = a.criar_role.split(":", 1)
        if nome in por_nome:
            raise SystemExit(f"role {nome} ja existe: use --roles {nome}")
        nova = {"name": nome, "kind": "Policy",
                "decisionRules": [{"effect": "Permit", "permission": [
                    {"attributeName": "Path", "attributeValueIncludedIn": caminhos.split(",")},
                    {"attributeName": "Action", "attributeValueIncludedIn": ["Read"]}]}],
                "members": {"microsoftEntraMembers": [eu], "fabricItemMembers": []}}
        print(nome, "(nova) ->", gravar_role(a.ws, a.lakehouse, nova))

    _, _, depois = fabric("GET", f"/workspaces/{a.ws}/items/{a.lakehouse}/dataAccessRoles")
    pathlib.Path(f"roles_depois_{carimbo}.json").write_text(json.dumps(depois, indent=1), encoding="utf-8")
    dep = {r["name"]: r for r in depois["value"]}
    print("\nConferencia (so o usuario pode ter entrado; nada mais pode mudar):")
    for nome, b in por_nome.items():
        d = dep.get(nome)
        if not d:
            print(f"  {nome}: SUMIU!")
            continue
        add, rem = set(membros(d)) - set(membros(b)), set(membros(b)) - set(membros(d))
        ok = d["decisionRules"] == b["decisionRules"] and d["members"].get("fabricItemMembers") == b["members"].get("fabricItemMembers") and not rem and add <= {a.object_id}
        print(f"  {nome}: {'OK' if ok else 'DIFERENTE'}  +{len(add)} -{len(rem)}")
    for nome in set(dep) - set(por_nome):
        print(f"  {nome}: NOVA  membros={membros(dep[nome])}")


if __name__ == "__main__":
    main()
