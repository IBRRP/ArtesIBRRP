# Formatos, Pastas e Nomenclatura

## Estrutura de Pastas na Raiz (Google Drive ou Pasta Local)

```text
<Raiz_Artes_IBRRP>/
├── _logos/          # Logotipos oficiais da igreja e dos ministérios
├── _imagemRef/      # Elementos soltos / atômicos gerados para reaproveitamento
├── Jovens/          # Exemplo de pasta de ministério
├── Mulheres/        # Exemplo de pasta de ministério
└── ...
```

- Se o ministério informado no briefing não existir na raiz, **questione** o usuário e só então crie a pasta correspondente.
- Sempre nomeie os arquivos salvos em `_imagemRef/` de forma clara e descritiva (ex.: `fundo-textura-dourada.png`, `icone-biblia-aberta.svg`).

## Padrão de Nome dos Arquivos de Arte

Salve os arquivos **diretamente** dentro da pasta do ministério (sem criar subpasta por evento):

```text
<Ministerio>/YYYYMMDD_<NOME_DA_ARTE>_v<NUMERO>_<FORMATO>.<ext>
```

- `YYYYMMDD`: data de referência do evento (ex.: `20261220`).
- `<NOME_DA_ARTE>`: identificador claro sem acentos ou caracteres inválidos no Windows (ex.: `CultoDeNatal`).
- `v<NUMERO>`: começa sempre em `v0` na primeira amostra e incrementa (`v1`, `v2`, ...) a cada revisão solicitada **antes** da aprovação.
- **Regra de trava de versão:** após a aprovação da arte `FullHD16-9`, **o número da versão não muda** ao gerar os demais formatos (ex.: se `v2` foi aprovado, os derivados serão `_v2_Square1-1` e `_v2_Story9-16`).

Use `python scripts/config_manager.py next-filename ...` para calcular o nome padronizado automaticamente.

## Formatos Padrão e Áreas Seguras

| Código `<FORMATO>` | Dimensões (px) | Proporção | Zona Segura Obrigatória |
| --- | --- | --- | --- |
| `FullHD16-9` | `1920×1080` | `16:9` | Faixa central `y = 150..930` (`780px` de altura). Evitar textos e rostos nos `150px` (`13.89%`) do topo e da base. |
| `Square1-1` | `1080×1080` | `1:1` | Margem mínima de `8%` (`86px`) em todos os lados (`86..994`). |
| `Story9-16` | `1080×1920` | `9:16` | Evitar topo `14%` (`0..269px`) e base `20%` (`1536..1920px`). Área segura `y = 269..1536`. |

*(Outros formatos solicitados devem seguir nomes lógicos sem dois-pontos `:` — ex.: `A4Retrato`, `Banner3x1`.)*

> **Regra de recomposição (não crop):** ao derivar `Square1-1`, `Story9-16` ou outros formatos a partir do `FullHD16-9` aprovado, nunca faça um simples recorte (crop). Mantenha o mesmo conceito e identidade visual, mas **redimensione e reposicione** as informações e os elementos para aproveitar melhor o espaço disponível dentro da zona segura de cada proporção.
