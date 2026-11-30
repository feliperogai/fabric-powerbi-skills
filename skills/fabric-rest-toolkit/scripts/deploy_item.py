"""Publica uma alteracao em um item do Fabric com trava de seguranca.

Fluxo:
  1. exporta o item de novo (fresh)
  2. compara com a pasta de baseline (a exportacao que voce analisou). Se mudou, ABORTA:
     alguem editou o item depois da sua analise
  3. roda o script de patch sobre a copia fresh (python -I patch.py <pasta>)
  4. updateDefinition e, se --refresh, refresh completo do modelo

uso: python -I deploy_item.py <workspace_id> <item_id> --baseline <pasta> --patch <patch.py> [--refresh]

Use somente em itens de DEV. Producao e publicada pelo dono do ambiente.
"""
import argparse
import base64
import hashlib
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from export_item import exportar  # noqa: E402
from fabric_api import aguardar_lro, fabric, pbi  # noqa: E402


def hashes(pasta):
    pasta = pathlib.Path(pasta)
    return {str(f.relative_to(pasta)): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in pasta.rglob("*") if f.is_file()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ws")
    ap.add_argument("item")
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--patch", required=True)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    fresh = pathlib.Path(a.baseline).with_name(pathlib.Path(a.baseline).name + "_fresh")
    exportar(a.ws, a.item, fresh)
    hb, hf = hashes(a.baseline), hashes(fresh)
    if hb != hf:
        dif = sorted(set(hb.items()) ^ set(hf.items()))
        print("MUDOU DESDE A ANALISE - abortando. Arquivos diferentes:")
        for nome, _ in dif:
            print("  ", nome)
        sys.exit(1)
    print("sem mudancas desde a analise")

    subprocess.run([sys.executable, "-I", a.patch, str(fresh)], check=True)

    partes = [{"path": str(f.relative_to(fresh)).replace("\\", "/"),
               "payload": base64.b64encode(f.read_bytes()).decode(),
               "payloadType": "InlineBase64"}
              for f in fresh.rglob("*") if f.is_file() and f.name != ".platform"]
    aguardar_lro(*fabric("POST", f"/workspaces/{a.ws}/items/{a.item}/updateDefinition",
                         {"definition": {"parts": partes}}))
    print(f"updateDefinition: ok ({len(partes)} partes)")

    if a.refresh:
        url = f"/groups/{a.ws}/datasets/{a.item}/refreshes"
        pbi("POST", url, {"type": "full"})
        while True:
            time.sleep(5)
            _, _, r = pbi("GET", url + "?$top=1")
            ult = r["value"][0]
            if ult["status"] != "Unknown":
                break
        print("refresh:", ult["status"], ult.get("serviceExceptionJson", ""))


if __name__ == "__main__":
    main()
