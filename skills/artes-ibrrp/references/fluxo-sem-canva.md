# Fluxo de Criação Sem Canva (`canva_connected = false`)

Use este fluxo quando não houver conexão com o Canva.com.

## Motor de Geração em Camadas

Escolha o melhor recurso disponível no ambiente do assistente:
1. **Ferramenta nativa / MCP do assistente:** ex.: `image-generator` no Antigravity ou outro MCP de imagem ativo.
2. **Fallback via script da skill:** `python scripts/generate_image_fallback.py` (usa Gemini Imagen ou OpenAI `gpt-image-1` conforme configurado em `config.json` ou variável de ambiente).
3. **SVGs vetoriais atômicos:** para ícones, selos, molduras, grafismos geométricos e composições vetoriais limpas, o próprio agente gera o código SVG diretamente.

## Passo a Passo de Produção

1. **Etapa 1 — Rascunho `16:9` em Baixa Resolução (`v0`, `v1`, ...):**
   - Para economizar tokens e tempo de iteração, gere a composição `16:9` inicialmente em **baixa resolução** (`--quality draft` no fallback, ou tamanho reduzido no gerador nativo).
   - **Tipografia estrita do Manual:** toda tipografia (seja em SVGs gerados em código ou em instruções de prompt para geração raster) deve usar **exclusivamente** as fontes oficiais definidas em `brand-manual.md`. É proibido usar fontes fora do Manual da Marca sem pedido específico e explícito do usuário; se uma fonte oficial não estiver disponível, interrompa e informe o usuário antes de substituir.
   - Mantenha textos e rostos estritamente dentro da faixa segura (`y = 150..930` proporcional, ou seja, evitando os `13.89%` superiores e `13.89%` inferiores).
   - Valide visualmente com `python scripts/check_safe_zone.py --image <rascunho> --format FullHD16-9 --output <preview>`.
   - Salve a amostra como `YYYYMMDD_<NOME_DA_ARTE>_v0_FullHD16-9.<ext>` (incrementando `v1`, `v2` a cada revisão).
2. **Etapa 2 — Rescale / Regeração em `FullHD16-9` (`1920×1080`):**
   - Somente após **aprovação explícita** do rascunho pelo usuário, faça o rescale ou regeração final fiel em `1920×1080` (`--quality final`), mantendo exatamente a **mesma versão `v<N>`** aprovada.
3. **Etapa 3 — Derivação de Formatos (`Square1-1` e `Story9-16`):**
   - **Recomposição (não crop):** nunca gere os demais formatos apenas recortando (crop) o `16:9`. Recomponha cada arte mantendo a mesma ideia, identidade, paleta, tipografia e elementos principais, porém **redimensionando e reposicionando** as informações e os elementos visuais para o melhor aproveitamento do espaço disponível dentro da zona segura de cada formato:
     - `Square1-1` (`1080×1080`) respeitando margem externa de `8%` (`86px`).
     - `Story9-16` (`1080×1920`) evitando topo `14%` (`269px`) e base `20%` (`384px`).
   - Mantenha exatamente o **mesmo número de versão `v<N>`** aprovado.
   - Salve elementos soltos reaproveitáveis que tenham sido gerados separadamente em `_imagemRef/`.
