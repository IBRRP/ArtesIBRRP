# ArtesIBRRP — Skill de Criação de Artes para Eventos

Skill multiplataforma (padrão aberto **Agent Skills**) para criação de artes de divulgação de eventos da IBRRP, compatível com **Claude Code**, **Codex** e **Antigravity**, com foco principal no **Windows 11** (e suporte a Linux/macOS).

## O que esta skill faz

- **Configuração segura fora do repositório:** solicita e salva o link do Manual da Marca (Canva), o link da pasta do Google Drive (ou pasta local) e o status da conexão com o Canva.com em `%APPDATA%\artes-ibrrp\` (Windows) ou `~/.config/artes-ibrrp/` (Linux/macOS).
- **Cache e atualização agendada do Manual da Marca:** mantém uma síntese local em `brand-manual.md` fora do Git, com suporte a tarefa agendada (Task Scheduler no Windows / `crontab` no Linux/macOS).
- **Briefing estruturado (`grill-me`):** exige os 6 campos essenciais do evento sem deduzir informações faltantes e confirma logo, CTA/QR Code e referências.
- **Organização padronizada:** estrutura `_logos/`, `_imagemRef/` e pastas por `<Ministerio>/`, nomeando arquivos como `YYYYMMDD_<NOME_DA_ARTE>_v<NUMERO>_<FORMATO>.<ext>`.
- **Gabarito e zonas seguras:** cria primeiro a amostra `FullHD16-9` (`1920×1080`) respeitando a área segura (`y = 150..930`) e, após aprovação, gera `Square1-1` (`1080×1080`) e `Story9-16` (`1080×1920`) na mesma versão.
- **Dois fluxos de produção:**
  - **Com Canva conectado (MCP):** textos editáveis no Canva + ativos atômicos (SVG ou PNG transparente) salvos em `_imagemRef/`.
  - **Sem Canva:** rascunho `16:9` em baixa resolução → aprovação → rescale/regeração em `FullHD16-9` → derivação dos formatos.

## Instalação

### Opção 1 — Via `npx skills` (Recomendado)

```bash
npx skills add IBRRP/ArtesIBRRP
```

### Opção 2 — Instalação Manual (Clone)

Clone este repositório e copie a pasta `skills/artes-ibrrp/` para o diretório de skills do seu assistente:

- **Windows 11 (PowerShell):**
  - Claude Code: `Copy-Item -Recurse .\skills\artes-ibrrp $env:USERPROFILE\.claude\skills\artes-ibrrp`
  - Codex: `Copy-Item -Recurse .\skills\artes-ibrrp $env:USERPROFILE\.codex\skills\artes-ibrrp`
  - Antigravity / padrão `.agents`: `Copy-Item -Recurse .\skills\artes-ibrrp $env:USERPROFILE\.agents\skills\artes-ibrrp`
- **Linux / macOS:**
  - Copie `skills/artes-ibrrp` para `~/.claude/skills/artes-ibrrp`, `~/.codex/skills/artes-ibrrp` ou `~/.agents/skills/artes-ibrrp`.

## Setup Inicial

Execute o assistente de configuração na sua máquina (Python 3.9+):

```bash
python skills/artes-ibrrp/scripts/config_manager.py setup
```

Durante o setup, serão solicitados:
1. **Link do Manual da Marca no Canva** (ex.: `https://www.canva.com/design/<DESIGN_ID>/view`);
2. **Link da pasta do Google Drive** (pública ou via MCP OAuth) ou **caminho de uma pasta local no PC** (caso não forneça o Drive, a estrutura `_logos/` e `_imagemRef/` será criada automaticamente na pasta local informada);
3. **Conexão com o Canva.com** (`sim`/`não` — indica se o assistente possui Canva MCP conectado);
4. *(Opcional)* Provedor e chave de API para fallback de geração de imagens (`gemini` ou `openai`) caso o assistente não possua gerador nativo.

> **Segurança:** Nenhum link privado, caminho local ou chave de API é gravado dentro do repositório Git. Tudo fica armazenado exclusivamente em `%APPDATA%\artes-ibrrp\config.json` (Windows) ou `~/.config/artes-ibrrp/config.json` (Linux/macOS).

### Agendamento de atualização do Manual da Marca (Opcional)

Para registrar uma verificação periódica automática (semanal por padrão):

```bash
python skills/artes-ibrrp/scripts/sync_brand_manual.py install-schedule --interval weekly
```

Para remover o agendamento:

```bash
python skills/artes-ibrrp/scripts/sync_brand_manual.py uninstall-schedule
```

### Dependência opcional para conferência visual de área segura

O script `check_safe_zone.py` utiliza `Pillow` para gerar imagens de conferência com o gabarito sobreposto:

```bash
pip install pillow
```
