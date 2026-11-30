"""Exporta a definicao de um item do Fabric (modelo semantico, relatorio, notebook...) para uma pasta. Somente leitura.

uso: python -I export_item.py <workspace_id> <item_id> <pasta_saida>
"""
import base64
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fabric_api import aguardar_lro, fabric  # noqa: E402


def exportar(ws, item, saida):
    res = aguardar_lro(*fabric("POST", f"/workspaces/{ws}/items/{item}/getDefinition", {}))
    if not isinstance(res, dict) or "definition" not in res:
        raise SystemExit(f"getDefinition falhou: {res}")
    saida = pathlib.Path(saida)
    shutil.rmtree(saida, ignore_errors=True)
    for p in res["definition"]["parts"]:
        alvo = saida / p["path"]
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(base64.b64decode(p["payload"]))
    return len(res["definition"]["parts"])


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    n = exportar(*sys.argv[1:])
    print(f"exportadas {n} partes -> {sys.argv[3]}")
