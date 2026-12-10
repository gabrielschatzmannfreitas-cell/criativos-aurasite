"""Gera só as IMAGENS (sem texto) que vão dentro dos criativos montados no Figma
e recorta as telas dos mockups do AuraSite. Textos, logo e layout são montados no Figma.

Os prompts ficam em assets_figma.json: para uma nova leva de referências, edite
esse arquivo (um item por imagem) e rode o script.

Saída: Criativos_Figma/assets/
Uso:
  python gerar_assets_figma.py                         # gera tudo (qualidade medium)
  python gerar_assets_figma.py --only foto_story       # só algumas imagens
  python gerar_assets_figma.py --quality high          # final
  python gerar_assets_figma.py --sem-api               # só recorta as telas dos mockups
"""
import argparse
import base64
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

BASE = Path(__file__).parent
OUT = BASE / "Criativos_Figma" / "assets"
MOCK = BASE / "Mockups"
CONFIG = BASE / "assets_figma.json"

SEM_TEXTO = " Absolutamente nenhum texto, letra, número, logotipo ou marca d'água na imagem."


def load_env():
    f = BASE / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if v.strip():
                os.environ[k.strip()] = v.strip().strip('"')


def gerar(nome, item, quality, key, model):
    r = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "prompt": item["prompt"] + SEM_TEXTO,
              "size": item.get("tamanho", "1024x1024"), "quality": quality, "n": 1},
        timeout=600,
    )
    if r.status_code != 200:
        return nome, f"ERRO {r.status_code}: {r.text[:300]}"
    (OUT / f"{nome}.png").write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
    return nome, "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", default="medium", choices=["low", "medium", "high", "auto"])
    ap.add_argument("--only", nargs="*", help="nomes das imagens em assets_figma.json")
    ap.add_argument("--sem-api", action="store_true", help="só recorta as telas")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))

    for nome, t in cfg.get("telas", {}).items():
        arq = MOCK / t["mockup"]
        if not arq.exists():
            print(f"aviso: mockup não encontrado: {arq.name}")
            continue
        Image.open(arq).convert("RGB").crop(tuple(t["caixa"])).save(OUT / f"{nome}.png")
        print("recorte", nome)
    if a.sem_api:
        return

    load_env()
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key or key.startswith("cole_"):
        sys.exit("Coloque sua chave em OPENAI_API_KEY no arquivo .env")
    model = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-2")
    imagens = cfg.get("imagens", {})
    nomes = a.only or list(imagens)
    faltando = [n for n in nomes if n not in imagens]
    if faltando:
        sys.exit(f"Não estão em assets_figma.json: {', '.join(faltando)}")
    with ThreadPoolExecutor(4) as ex:
        for nome, st in ex.map(lambda n: gerar(n, imagens[n], a.quality, key, model), nomes):
            print(nome, st, flush=True)


if __name__ == "__main__":
    main()
