"""Gera os criativos do AuraSite com a API de imagens da OpenAI e já entrega no tamanho final.

Fluxo: gera na proporção certa (4:5 ou 9:16), salva o original em Criativos_Gerados/
e o arquivo pronto (redimensionado) em Criativos_Prontos/<formato>/.

Uso:
  python gerar_criativos.py --only 01 --quality low        # teste barato de 1 criativo
  python gerar_criativos.py --only 03 04 --quality medium  # só alguns
  python gerar_criativos.py --quality medium               # todos
  python gerar_criativos.py --formato stories              # 1080x1920
  python gerar_criativos.py --formato feed stories         # os dois
  python gerar_criativos.py --so-redimensionar             # reaproveita originais, sem gastar API

Qualidade: low (rascunho barato), medium (padrão), high (final, mais caro).
Lê OPENAI_API_KEY do arquivo .env.
"""
import argparse
import base64
import io
import json
import mimetypes
import os
import sys
from pathlib import Path

import requests
from PIL import Image

BASE = Path(__file__).parent
MARCA_DIR = BASE / "Marca"
MOCK_DIR = BASE / "Mockups"
OUT_DIR = BASE / "Criativos_Gerados"
FINAL_DIR = BASE / "Criativos_Prontos"

# formato -> (tamanho gerado pela API, tamanho final, descrição para o prompt)
FORMATOS = {
    "feed": {
        "gerar": "1024x1280",
        "final": (1080, 1350),
        "dica": "Formato 4:5 (Feed do Instagram e Facebook, 1080x1350).",
    },
    "stories": {
        "gerar": "1008x1792",
        "final": (1080, 1920),
        "dica": "Formato 9:16 (Stories e Reels, 1080x1920). Deixe livres os 14% do topo e os 20% do rodapé, onde a interface do app cobre a imagem: nada importante nessas áreas, exceto o fundo.",
    },
}


def load_env():
    f = BASE / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if v.strip():
                    os.environ[k.strip()] = v.strip().strip('"')


def achar_logo():
    for ext in ("png", "jpg", "jpeg", "webp"):
        f = MARCA_DIR / f"logo.{ext}"
        if f.exists():
            return f
    return MARCA_DIR / "logo.png"


REF_FILES = {
    "logo": achar_logo(),
    "lavanda": MOCK_DIR / "Helena Carvalho_ Bem-Estar Holístico.png",
    "natureza": MOCK_DIR / "Tela de Spa da Terapeuta Holística.png",
    "mistico": MOCK_DIR / "Espaço Lua Serena_ Terapias Integrativas.png",
}


def build_prompt(c, formato):
    dica = FORMATOS[formato]["dica"]
    # cta vazio = criativo sem botão e sem faixa de chamada
    botao = f'- Botão: "{c["cta"]}"' if c.get("cta") else "- NÃO inclua botão, faixa, tarja nem texto de chamada para ação."
    return f"""Crie um criativo de anúncio para Instagram e Facebook da marca AuraSite, um site de terapeuta holística feito por IA.

FORMATO: {dica} Componha a arte já pensando nessa proporção, de forma ENXUTA: poucos elementos, bastante respiro, uma única ideia principal. Mantenha todo texto, logotipo, botão e o celular do mockup dentro de uma margem segura de pelo menos 6% em cada borda, para que nada seja cortado ao redimensionar. Se o layout abaixo parecer ter elementos demais para o formato, simplifique: reduza decoração de fundo e itens secundários, nunca os textos pedidos.

IMAGENS ENVIADAS: a primeira imagem "logo" serve APENAS para copiar o logotipo AuraSite (estrela lilás + nome em serifa). Os mockups enviados mostram como o site da terapeuta aparece no celular: quando o layout pedir um celular com o site, reproduza fielmente a tela do mockup correspondente. NÃO copie o layout, a composição nem o estilo das imagens de referência: siga o LAYOUT descrito abaixo.

LAYOUT E DIREÇÃO DE ARTE: {c['layout']}

LOGOTIPO: pequeno e discreto no topo ou num canto, exatamente como na imagem de logo.

TEXTOS QUE DEVEM APARECER NA ARTE (copie exatamente, em português do Brasil, com todos os acentos corretos e sem erros de ortografia):
- Título: "{c['headline']}"
- Subtítulo: "{c['sub']}"
{botao}
Elementos extras só se o layout os descrever (rótulos, balões, etiquetas), com o texto exatamente como escrito no layout. Não invente nenhum outro texto.

REGRAS: nada de travessões. Nunca escreva a palavra "cura". Sem promessas de cura, tratamento, diagnóstico ou ganhos financeiros. Sem antes e depois de corpo ou saúde. Mulheres devem parecer brasileiras, naturais e acolhedoras. Hierarquia clara, legível no celular, aspecto de anúncio profissional e moderno."""


def generate(c, formato, model, quality, key, n):
    files = []
    for k in c["refs"]:
        p = REF_FILES[k]
        if not p.exists():
            print(f"   aviso: referência '{k}' não encontrada ({p.relative_to(BASE)}), seguindo sem ela")
            continue
        mt = mimetypes.guess_type(p.name)[0] or "image/png"
        files.append(("image[]", (p.name, p.read_bytes(), mt)))
    data = {
        "model": model,
        "prompt": build_prompt(c, formato),
        "size": FORMATOS[formato]["gerar"],
        "quality": quality,
        "n": str(n),
    }
    r = requests.post(
        "https://api.openai.com/v1/images/edits",
        headers={"Authorization": f"Bearer {key}"},
        data=data,
        files=files,
        timeout=600,
    )
    if r.status_code != 200:
        raise RuntimeError(f"{r.status_code}: {r.text[:500]}")
    return [base64.b64decode(i["b64_json"]) for i in r.json()["data"]]


def finalizar(raw_png, formato, destino):
    """Corta (se precisar) para a proporção exata e redimensiona para o tamanho final."""
    w, h = FORMATOS[formato]["final"]
    im = Image.open(io.BytesIO(raw_png)).convert("RGB")
    alvo = w / h
    atual = im.width / im.height
    if abs(atual - alvo) > 0.002:  # corte central mínimo só se a proporção não bater
        if atual > alvo:
            nw = round(im.height * alvo)
            x = (im.width - nw) // 2
            im = im.crop((x, 0, x + nw, im.height))
        else:
            nh = round(im.width / alvo)
            y = (im.height - nh) // 2
            im = im.crop((0, y, im.width, y + nh))
    im = im.resize((w, h), Image.LANCZOS)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino, "PNG", optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="prefixos de id, ex: 01 04")
    ap.add_argument("--quality", default="medium", choices=["low", "medium", "high", "auto"])
    ap.add_argument("--formato", nargs="+", default=["feed"], choices=list(FORMATOS))
    ap.add_argument("--variacoes", type=int, default=1)
    ap.add_argument("--so-redimensionar", action="store_true",
                    help="não chama a API, só refaz os arquivos prontos a partir dos originais")
    a = ap.parse_args()

    copies = json.loads((BASE / "copies.json").read_text(encoding="utf-8"))
    if a.only:
        copies = [c for c in copies if any(c["id"].startswith(p) for p in a.only)]
    OUT_DIR.mkdir(exist_ok=True)

    if a.so_redimensionar:
        for c in copies:
            for f in a.formato:
                for raw in sorted(OUT_DIR.glob(f"{c['id']}_{f}_v*.png")):
                    finalizar(raw.read_bytes(), f, FINAL_DIR / f / raw.name)
                    print(f"pronto {f}/{raw.name}")
        return

    load_env()
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key or key.startswith("cole_"):
        sys.exit("Coloque sua chave em OPENAI_API_KEY no arquivo .env")
    model = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-2")

    print(f"{len(copies)} criativos, formatos {a.formato}, modelo {model}, qualidade {a.quality}")
    for c in copies:
        for f in a.formato:
            print(f"-> {c['id']} [{f}] ...", flush=True)
            try:
                imgs = generate(c, f, model, a.quality, key, a.variacoes)
            except Exception as e:
                print(f"   ERRO: {e}")
                continue
            for i, b in enumerate(imgs, 1):
                nome = f"{c['id']}_{f}_v{i}.png"
                (OUT_DIR / nome).write_bytes(b)
                finalizar(b, f, FINAL_DIR / f / nome)
                print(f"   pronto {f}/{nome}")


if __name__ == "__main__":
    main()
