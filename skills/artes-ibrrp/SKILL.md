---
name: artes-ibrrp
description: Cria artes de divulgação de eventos da IBRRP (FullHD16-9 com gabarito de área segura, Square1-1 e Story9-16), com briefing estilo grill-me, gestão de pastas (_logos, _imagemRef, ministérios), cache/cron do Manual da Marca e suporte a fluxo com Canva MCP ou geração sem Canva.
---

# Artes IBRRP — Criação de Artes para Divulgação de Eventos

Execute os passos abaixo em ordem estrita. **Não pule etapas** e **não deduza informações ausentes**.

> **Regra obrigatória de tipografia:** Utilize **exclusivamente** as fontes definidas no Manual da Marca (`brand-manual.md`). É proibido usar qualquer fonte fora do Manual da Marca sem um **pedido específico e explícito** do usuário. Se uma fonte oficial não estiver disponível na ferramenta/ambiente, interrompa e informe o usuário antes de aplicar qualquer substituição.

## Passo 1 — Pré-voo de Configuração e Manual da Marca

1. Execute na pasta da skill:
   - `python scripts/config_manager.py status`
   - `python scripts/sync_brand_manual.py check`
2. Se `ready` for `false` (faltando `brand_manual_url` ou `drive_folder_url`/`local_root_dir`):
   - **Questione obrigatoriamente** o usuário antes de criar qualquer arte (prioridade absoluta para o **link do Manual da Marca no Canva** e para a **pasta do Google Drive** — pública ou via MCP OAuth — ou **pasta local no PC** + **conexão com Canva.com**).
   - Se o usuário fornecer pasta local, execute `python scripts/config_manager.py ensure-folders` para criar `_logos/` e `_imagemRef/` e peça para inserir os logos e imagens posteriormente se estiverem vazias.
   - Ofereça salvar via `python scripts/config_manager.py set ...` (ou `setup`), mantendo tudo em `%APPDATA%\artes-ibrrp\config.json` (Windows) ou `~/.config/artes-ibrrp/config.json` (Linux/macOS), fora do Git.
   - Se o usuário preferir não salvar, questione novamente a cada solicitação de arte.
3. Atualize e leia o cache do Manual da Marca (`brand-manual.md`):
   - Se `cache_exists` for `false`, `is_stale` for `true` ou `needs_mcp_refresh` for `true`: leia o link do Canva via Canva MCP (ou solicite PDF/exportação caso sem Canva), grave a síntese de paleta, tipografia, aplicação de logo e regras em `brand_manual_path` e execute `python scripts/sync_brand_manual.py mark-updated --source canva-mcp` (ou `pdf`/`manual`).
   - **Critério de conclusão:** `brand-manual.md` lido no contexto atual e configuração validada.

## Passo 2 — Entrevista de Briefing (`grill-me`)

Leia [`references/grill-me-briefing.md`](references/grill-me-briefing.md) e valide o prompt inicial do usuário:
- Exija os **6 campos obrigatórios** (Ministério do Evento, Nome do Evento, Informações do Evento, Data e Hora, Local do Evento, Descrição e Tom da Arte).
- Se faltar qualquer campo, **questione em rodadas objetivas no estilo `grill-me`** com recomendação explícita, incluindo as 3 confirmações rápidas opcionais (logo de `_logos/`, CTA/QR Code/valor e reaproveitamento de `_imagemRef/`).
- **Critério de conclusão:** todos os 6 campos confirmados explicitamente.

## Passo 3 — Pasta do Ministério e Ativos de Referência

1. Verifique as pastas existentes na raiz (via Google Drive MCP/público ou `local_root` retornado pelo `status`).
2. Se a pasta `<Ministerio>` **não existir** na raiz, questione o usuário e só crie após confirmação (`python scripts/config_manager.py ensure-folders --ministry "<Ministerio>"` no modo local).
3. Inspecione `_logos/` e `_imagemRef/` para listar logos aplicáveis e elementos visuais já existentes que possam ser reaproveitados.
- **Critério de conclusão:** pasta `<Ministerio>` pronta e logos/referências selecionados.

## Passo 4 — Produção da Amostra `FullHD16-9` (`v0`)

Consulte [`references/formatos-e-nomenclatura.md`](references/formatos-e-nomenclatura.md) e o gabarito [`assets/gabarito-16-9.svg`](assets/gabarito-16-9.svg) (em `1920×1080`, **mantenha textos e rostos dentro da área verde `y = 150..930`**).

- Se `canva_connected == true`: siga [`references/fluxo-canva.md`](references/fluxo-canva.md) (textos editáveis no Canva com fontes estritas do `brand-manual.md` + geração atômica de elementos em SVG ou PNG transparente).
- Se `canva_connected == false`: siga [`references/fluxo-sem-canva.md`](references/fluxo-sem-canva.md) (rascunho `16:9` em baixa resolução para economizar tokens, respeitando estritamente as fontes do `brand-manual.md`).

Calcule o nome padronizado com:
`python scripts/config_manager.py next-filename --ministry "<Ministerio>" --date YYYYMMDD --name "<NomeEvento>" --format FullHD16-9`

Se gerar imagem rasterizada, confira o enquadramento com:
`python scripts/check_safe_zone.py --image "<arquivo>" --format FullHD16-9 --output "<preview>"`

- **Critério de conclusão:** amostra `v0` apresentada ao usuário respeitando o Manual da Marca e a zona segura.

## Passo 5 — Ciclo de Revisão e Aprovação

- Aplique os ajustes pedidos pelo usuário incrementando a versão (`v1`, `v2`, ...) a cada nova amostra.
- Somente avance para o Passo 6 após **aprovação explícita** da amostra `16:9`.

## Passo 6 — Finalização e Derivação de Formatos

1. **Trave o número da versão `v<N>` aprovada** (não incremente ao gerar os demais formatos).
2. No fluxo sem Canva, faça o rescale/regeração final fiel do `16:9` para `FullHD16-9` (`1920×1080`).
3. Gere os formatos derivados mantendo a mesma versão `v<N>`. **Não faça um simples recorte (crop) do `16:9`**: recomponha o layout preservando a mesma ideia, identidade e elementos, mas **redimensionando e reposicionando** textos, hierarquia e ativos para o melhor aproveitamento do espaço disponível em cada proporção:
   - `Square1-1` (`1080×1080`, margem segura `8%` — ver [`assets/gabarito-square-1-1.svg`](assets/gabarito-square-1-1.svg))
   - `Story9-16` (`1080×1920`, evitar topo `14%` e base `20%` — ver [`assets/gabarito-story-9-16.svg`](assets/gabarito-story-9-16.svg))
   - Outros formatos solicitados, se houver.
4. Salve todos os arquivos finais diretamente em `<Ministerio>/YYYYMMDD_<NOME_DA_ARTE>_v<N>_<FORMATO>.<ext>` (use `--lock-version <N>` no `next-filename`) e salve novos elementos atômicos/soltos reutilizáveis em `_imagemRef/` com nomes claros.
- **Critério de conclusão:** `FullHD16-9`, `Square1-1`, `Story9-16` e ativos reutilizáveis salvos nos destinos corretos com a mesma versão `v<N>`.
