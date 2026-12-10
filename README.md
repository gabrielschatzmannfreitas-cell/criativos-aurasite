# Criativos AuraSite

Gera criativos de anúncio do AuraSite a partir de referências: você coloca as imagens de referência, o Claude Code monta cada uma no Figma com a marca, os textos e os mockups do AuraSite, e exporta o PNG final igual à referência.

## Instalação

1. Instale o Python 3.10+ e rode:
   ```
   pip install -r requirements.txt
   ```
2. Copie `.env.example` para `.env` e coloque a sua chave da OpenAI em `OPENAI_API_KEY`.
3. Coloque o logo do AuraSite em `Marca/logo.png`.
4. No Claude Code, conecte o plugin do Figma (para montar os criativos no Figma).

## Como usar

1. Coloque as imagens de referência em `Criativos Referência/`.
2. Abra o Claude Code nesta pasta e peça, por exemplo:
   > Gera os criativos das referências novas no Figma e exporta.
3. O Claude segue o fluxo descrito em [`CLAUDE.md`](CLAUDE.md): confere a marca, gera as imagens sem texto, monta no Figma e exporta para `Criativos_Prontos/`.

## Scripts

- `gerar_assets_figma.py`: gera fotos, cenários e ilustrações **sem texto** (prompts em `assets_figma.json`) e recorta as telas dos mockups.
- `gerar_criativos.py`: gera a arte completa direto pela OpenAI a partir de `copies.json` (sem Figma).

Referências, saídas geradas e o `.env` ficam fora do Git.
