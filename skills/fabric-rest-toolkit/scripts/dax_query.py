"""Roda uma consulta DAX (EVALUATE ...) em um ou mais modelos semanticos via executeQueries.

uso: python -I dax_query.py <arquivo.dax> <model_id> [<model_id> ...] [--raw]

Atencao: quando a consulta falha no motor (ex.: string > 32k), a API devolve 200 com
"rows": [] e um campo "error". Por isso o script imprime o erro mesmo com HTTP 200.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fabric_api import pbi  # noqa: E402


def consultar(dax, modelo):
    s, _, r = pbi("POST", f"/datasets/{modelo}/executeQueries",
                  {"queries": [{"query": dax}], "serializerSettings": {"includeNulls": True}})
    if s != 200:
        return None, f"HTTP {s}: {r}"
    res = r["results"][0]
    if "error" in res:
        return None, json.dumps(res["error"], ensure_ascii=False)
    tab = res["tables"][0]
    if "error" in tab:
        return None, json.dumps(tab["error"], ensure_ascii=False)
    return tab["rows"], None


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--raw"]
    if len(args) < 2:
        raise SystemExit(__doc__)
    dax = pathlib.Path(args[0]).read_text(encoding="utf-8")
    for m in args[1:]:
        linhas, erro = consultar(dax, m)
        if erro:
            print(m[:8], "ERRO", erro[:1500])
        else:
            print(m[:8], json.dumps(linhas, ensure_ascii=False))
