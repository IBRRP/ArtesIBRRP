# Fluxo de Criação com Canva Conectado (`canva_connected = true`)

Use este fluxo quando o assistente tiver acesso ao **Canva.com** via MCP.

## Princípios Obrigatórios

1. **Textos 100% editáveis no Canva (fontes estritas do Manual):** nunca rasterize títulos, datas, horários ou locais dentro de imagens geradas. Todo texto deve ser inserido como camada de texto editável no Canva, usando **exclusivamente** as fontes e cores definidas em `brand-manual.md`. Nunca utilize fontes externas ou decorativas fora do Manual da Marca sem um pedido específico e explícito do usuário; se alguma fonte oficial não estiver disponível no ambiente, informe o usuário antes de substituir.
2. **Geração Atômica de Elementos:** qualquer imagem gerada para compor a arte deve ser criada na **menor parte lógica possível** e montada no Canva, **jamais** tudo fundido em uma única imagem.
   - *Exemplo:* para compor "uma xícara sobre um pires com líquido quente e fumaça", gere e suba separadamente:
     1. `xicara.svg` (ou `.png`)
     2. `pires.svg` (ou `.png`)
     3. `liquido-quente.svg` (ou `.png`)
     4. `fumaca.svg` (ou `.png`)
   - Salve cada ativo reutilizável em `_imagemRef/` com nome claro e descritivo (ex.: `icone-xicara-cafe.svg`, `textura-papel-linho.png`).

## Matriz de Escolha de Formato de Asset

| Tipo de Elemento | Melhor Escolha | Por quê |
| --- | --- | --- |
| Formas definidas, ícones, divisores e ilustrações chapadas | **SVG** | Permite trocar uma ou várias cores diretamente no Canva para bater com a paleta do Manual da Marca. |
| Padrões, texturas ou fotos | **Molduras (Frames) / Grades + Filtros / Ajustar no Canva** | Aplicar uma textura, estampa ou foto dentro de um formato é mais limpo usando Molduras/Grades nativas e ajustes em raster (PNG/JPG). |
| Ilustrações com muitas cores ou gradientes/efeitos complexos | **PNG com fundo transparente** | SVGs muito detalhados ou com gradientes complexos muitas vezes não expõem todas as cores no editor do Canva. |
| Gráficos simples de biblioteca | **Elementos nativos do Canva** | Já funcionam como vetores editáveis com troca de cor na barra superior. |

## Passo a Passo de Produção

1. **Criar `FullHD16-9` (`1920×1080`):**
   - Respeite o gabarito `assets/gabarito-16-9.svg`: mantenha todos os textos e rostos dentro da faixa verde (`y = 150..930`).
   - Gere e faça upload dos ativos atômicos necessários para o Canva (e salve cópia limpa em `_imagemRef/`).
   - Monte o design `v0` no Canva com textos editáveis e paleta/tipografia do `brand-manual.md`.
2. **Aprovação e Versionamento:**
   - Exporte a prévia `v0` e apresente ao usuário.
   - A cada revisão solicitada antes da aprovação, incremente a versão (`v1`, `v2`, ...).
   - **Se o Canva MCP não permitir ajuste fino de sobreposição/camadas em algum detalhe:** deixe todos os elementos atômicos e textos editáveis já posicionados no design, entregue o link do design no Canva e informe exatamente o ajuste de camada a finalizar.
3. **Pós-aprovação:**
   - Exporte o `FullHD16-9` aprovado para `<Ministerio>/YYYYMMDD_<NOME_DA_ARTE>_v<N>_FullHD16-9.<ext>`.
   - **Trave a versão `v<N>`** (não incremente!) e crie os formatos derivados `Square1-1` (`1080×1080`) e `Story9-16` (`1080×1920`).
   - **Recomposição (não crop):** mesmo ao partir de `resize-design` ou de um novo canvas no Canva, **nunca apenas recorte** o `16:9`. Reorganize, redimensione e reposicione as camadas editáveis de texto e os ativos atômicos para aproveitar da melhor forma o espaço útil e respeitar a zona segura de cada formato.
   - Exporte os formatos derivados para a mesma pasta `<Ministerio>/`.
