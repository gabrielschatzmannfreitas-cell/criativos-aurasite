# Criativos AuraSite

Projeto para produzir criativos de anúncio (Instagram/Facebook) do **AuraSite**, um criador de sites com IA para terapeutas holísticas. Tudo é escrito em português do Brasil.

## Fluxo padrão: referência → Figma → PNG igual à referência

Sempre que pedirem para criar criativos:

1. **Verificar a marca antes de tudo.** Confira se existem:
   - `Marca/logo.png` (ou `.jpg`): logotipo AuraSite (estrela lilás + nome em serifa). Se faltar, avise e peça o arquivo; não invente o logo.
   - `Mockups/`: telas do site no celular (lavanda = Helena Carvalho, natureza = Tela de Spa, místico = Espaço Lua Serena).
   - `copies.json`: textos aprovados (headline, sub, CTA, texto principal). Use esses textos ou peça novos; não invente promessas.
   Se algo faltar, liste o que falta antes de seguir.
2. **Ler as referências** em `Criativos Referência/` (podem estar em subpastas). Cada imagem é um criativo a reproduzir: copie a composição, a proporção, a hierarquia de texto, as cores e o estilo, trocando o conteúdo pelo do AuraSite.
3. **Gerar só as imagens sem texto** que o layout precisa (fotos, cenários, ilustrações): descreva cada uma em `assets_figma.json` e rode `python gerar_assets_figma.py`. As telas dos mockups saem recortadas em `Criativos_Figma/assets/` (use `--sem-api` se só precisar delas). Se não houver chave OpenAI, use a geração de imagem do próprio Figma.
4. **Montar no Figma** (MCP do Figma, skills `figma-use` / `figma-generate-design`): um frame por referência, no tamanho final (feed 1080x1350, stories 1080x1920, ou a proporção exata da referência). Textos como camadas de texto reais, com acentos corretos; logo e telas dos mockups como imagens. Compare com a referência por screenshot e ajuste até ficar igual.
5. **Exportar** cada frame em PNG 1x para `Criativos_Prontos/<formato>/` com nome `NN-slug_<formato>_v1.png`.

## Alternativa sem Figma

`python gerar_criativos.py` gera a arte inteira (com texto) direto pela API de imagens da OpenAI a partir de `copies.json`. Mais rápido, porém com menos controle de texto e layout. Ver o cabeçalho do script para as opções.

## Regras de conteúdo

- Nunca usar a palavra "cura" nem prometer cura, tratamento, diagnóstico ou ganho financeiro.
- Sem travessões nos textos.
- Sem antes e depois de corpo ou saúde.
- Mulheres com aparência brasileira, natural e acolhedora.
- Stories: deixar livres os 14% do topo e 20% do rodapé.

## Estrutura

| Caminho | O que é | Vai para o Git? |
|---|---|---|
| `Marca/` | logo e arquivos da marca | sim |
| `Mockups/` | telas do site no celular | sim |
| `copies.json` | textos dos criativos | sim |
| `assets_figma.json` | prompts das imagens sem texto | sim |
| `Criativos Referência/` | referências da leva atual | não |
| `Criativos_Figma/assets/`, `Criativos_Gerados/`, `Criativos_Prontos/` | saídas geradas | não |
| `.env` | chave da OpenAI (copiar de `.env.example`) | não |
