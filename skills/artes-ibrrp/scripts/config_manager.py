#!/usr/bin/env python3
"""Gerenciador de configuração local e pastas da skill artes-ibrrp.

Armazena links, preferências e credenciais opcionais exclusivamente fora do Git,
em %APPDATA%/artes-ibrrp (Windows) ou ~/.config/artes-ibrrp (Linux/macOS),
permitindo override via ARTES_IBRRP_CONFIG_DIR.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "brand_manual_url": None,
    "drive_folder_url": None,
    "drive_access_mode": "local_only",
    "local_root_dir": None,
    "canva_connected": False,
    "image_fallback_provider": "none",
    "image_fallback_api_key": None,
    "brand_manual_ttl_days": 7,
}

RESERVED_FOLDERS = {"_logos", "_imagemRef"}
INVALID_WIN_CHARS_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def get_config_dir() -> Path:
    """Retorna o diretório de configuração fora do repositório."""
    override = os.environ.get("ARTES_IBRRP_CONFIG_DIR")
    if override:
        return Path(override).expanduser().resolve()
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
        return base / "artes-ibrrp"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else Path.home() / ".config"
    return base / "artes-ibrrp"


def get_config_path() -> Path:
    return get_config_dir() / "config.json"


def get_brand_manual_path() -> Path:
    return get_config_dir() / "brand-manual.md"


def get_brand_manual_meta_path() -> Path:
    return get_config_dir() / "brand-manual.meta.json"


def load_config() -> dict[str, Any]:
    path = get_config_path()
    data = dict(DEFAULT_CONFIG)
    if path.exists():
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            data.update(loaded)
    return data


def save_config(cfg: dict[str, Any]) -> Path:
    cfg_dir = get_config_dir()
    cfg_dir.mkdir(parents=True, exist_ok=True)
    path = get_config_path()
    path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if os.name != "nt":
        os.chmod(path, 0o600)
    return path


def mask_secret(value: str | None) -> str | None:
    if not value:
        return None
    if len(value) <= 8:
        return "***"
    return f"{value[:4]}...{value[-4:]}"


def parse_bool(raw: str) -> bool:
    norm = raw.strip().lower()
    if norm in {"1", "true", "sim", "s", "yes", "y"}:
        return True
    if norm in {"0", "false", "nao", "não", "n", "no"}:
        return False
    raise argparse.ArgumentTypeError(f"Valor booleano inválido: {raw}")


def sanitize_segment(text: str, pascal: bool = False) -> str:
    """Remove acentos e caracteres inválidos no Windows preservando legibilidade."""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    cleaned = INVALID_WIN_CHARS_RE.sub(" ", ascii_text)
    tokens = [tok for tok in re.split(r"[\s_\-]+", cleaned.strip()) if tok]
    if not tokens:
        return "Arte"
    if pascal:
        return "".join(tok[:1].upper() + tok[1:] for tok in tokens)
    return "_".join(tokens)


def ensure_local_structure(root_dir: Path, ministry: str | None = None) -> dict[str, Any]:
    """Garante _logos, _imagemRef e opcionalmente a pasta do ministério."""
    root_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    for folder in sorted(RESERVED_FOLDERS):
        target = root_dir / folder
        if not target.exists():
            target.mkdir(parents=True, exist_ok=True)
            created.append(folder)

    if ministry:
        ministry_clean = sanitize_segment(ministry, pascal=False)
        m_dir = root_dir / ministry_clean
        if not m_dir.exists():
            m_dir.mkdir(parents=True, exist_ok=True)
            created.append(ministry_clean)

    ministries = sorted(
        p.name
        for p in root_dir.iterdir()
        if p.is_dir() and p.name not in RESERVED_FOLDERS and not p.name.startswith(".")
    )
    return {
        "root_dir": str(root_dir),
        "created": created,
        "ministries": ministries,
        "logos_empty": not any((root_dir / "_logos").iterdir()),
        "imagem_ref_empty": not any((root_dir / "_imagemRef").iterdir()),
    }


def compute_status(cfg: dict[str, Any]) -> dict[str, Any]:
    missing: list[str] = []
    if not cfg.get("brand_manual_url"):
        missing.append("brand_manual_url")

    has_drive = bool(cfg.get("drive_folder_url"))
    has_local = bool(cfg.get("local_root_dir"))
    if not has_drive and not has_local:
        missing.append("drive_folder_url_or_local_root_dir")

    bm_path = get_brand_manual_path()
    meta_path = get_brand_manual_meta_path()
    bm_exists = bm_path.exists()
    bm_stale = True
    needs_mcp_refresh = False
    last_updated = None

    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            last_updated = meta.get("last_updated")
            needs_mcp_refresh = bool(meta.get("needs_mcp_refresh", False))
            if last_updated and bm_exists:
                dt = datetime.fromisoformat(last_updated.replace("Z", "+00:00"))
                age_days = (datetime.now(timezone.utc) - dt).total_seconds() / 86400.0
                ttl = int(cfg.get("brand_manual_ttl_days") or 7)
                bm_stale = age_days > ttl
        except (ValueError, OSError, json.JSONDecodeError):
            bm_stale = True
    elif bm_exists:
        bm_stale = False

    local_info = None
    if has_local:
        root = Path(cfg["local_root_dir"]).expanduser()
        local_info = {
            "exists": root.exists(),
            "logos_exists": (root / "_logos").exists(),
            "imagem_ref_exists": (root / "_imagemRef").exists(),
            "ministries": sorted(
                p.name
                for p in root.iterdir()
                if p.is_dir() and p.name not in RESERVED_FOLDERS and not p.name.startswith(".")
            )
            if root.exists()
            else [],
        }

    return {
        "config_dir": str(get_config_dir()),
        "config_exists": get_config_path().exists(),
        "ready": len(missing) == 0,
        "missing_fields": missing,
        "canva_connected": bool(cfg.get("canva_connected")),
        "drive_access_mode": cfg.get("drive_access_mode", "local_only"),
        "brand_manual": {
            "url_configured": bool(cfg.get("brand_manual_url")),
            "cache_path": str(bm_path),
            "cache_exists": bm_exists,
            "last_updated": last_updated,
            "stale": bm_stale,
            "needs_mcp_refresh": needs_mcp_refresh,
        },
        "local_root": local_info,
    }


def cmd_setup(args: argparse.Namespace) -> int:
    cfg = load_config()
    print("=== Setup da Skill artes-ibrrp ===")
    print(f"Arquivo de configuração local (fora do Git): {get_config_path()}\n")

    current_bm = cfg.get("brand_manual_url") or ""
    bm_prompt = "1) Link do Manual da Marca no Canva"
    if current_bm:
        bm_prompt += f" [{current_bm}]"
    bm_val = input(f"{bm_prompt}: ").strip()
    if bm_val:
        cfg["brand_manual_url"] = bm_val

    current_drive = cfg.get("drive_folder_url") or ""
    drive_prompt = "2) Link da pasta do Google Drive (Enter se não tiver para usar pasta local)"
    if current_drive:
        drive_prompt += f" [{current_drive}]"
    drive_val = input(f"{drive_prompt}: ").strip()
    if drive_val:
        cfg["drive_folder_url"] = drive_val
        mode = input("   Modo do Google Drive ('public' ou 'mcp_oauth') [mcp_oauth]: ").strip().lower()
        cfg["drive_access_mode"] = mode if mode in {"public", "mcp_oauth"} else "mcp_oauth"
    else:
        cfg["drive_folder_url"] = None
        cfg["drive_access_mode"] = "local_only"

    need_local = not cfg.get("drive_folder_url")
    local_prompt = (
        "3) Caminho da pasta local no PC para salvar artes e referências"
        if need_local
        else "3) Pasta local espelho/cache no PC (opcional, Enter para pular)"
    )
    if cfg.get("local_root_dir"):
        local_prompt += f" [{cfg['local_root_dir']}]"
    local_val = input(f"{local_prompt}: ").strip()
    if local_val:
        cfg["local_root_dir"] = str(Path(local_val).expanduser().resolve())

    canva_default = "sim" if cfg.get("canva_connected") else "nao"
    canva_val = input(f"4) Conexão com Canva.com (MCP) disponível? (sim/nao) [{canva_default}]: ").strip()
    if canva_val:
        cfg["canva_connected"] = parse_bool(canva_val)

    fb_default = cfg.get("image_fallback_provider") or "none"
    fb_val = input(
        f"5) Provedor fallback de imagem caso o assistente não tenha gerador nativo (none/gemini/openai) [{fb_default}]: "
    ).strip().lower()
    if fb_val in {"none", "gemini", "openai"}:
        cfg["image_fallback_provider"] = fb_val

    if cfg.get("image_fallback_provider") in {"gemini", "openai"}:
        key_val = input("   Chave de API do provedor fallback (Enter para manter/pular): ").strip()
        if key_val:
            cfg["image_fallback_api_key"] = key_val

    saved = save_config(cfg)
    print(f"\nConfiguração salva em: {saved}")

    if cfg.get("local_root_dir"):
        info = ensure_local_structure(Path(cfg["local_root_dir"]))
        print(f"Estrutura local verificada em: {info['root_dir']}")
        print(" - Pasta _logos: insira nela os logotipos oficiais da igreja e dos ministérios.")
        print(" - Pasta _imagemRef: receberá elementos reutilizáveis e referências visuais.")

    return 0


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    print(json.dumps(compute_status(cfg), indent=2, ensure_ascii=False))
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    cfg = load_config()
    safe_cfg = dict(cfg)
    if not args.show_secrets:
        safe_cfg["image_fallback_api_key"] = mask_secret(cfg.get("image_fallback_api_key"))
    print(json.dumps(safe_cfg, indent=2, ensure_ascii=False))
    return 0


def cmd_set(args: argparse.Namespace) -> int:
    cfg = load_config()
    if args.brand_manual_url is not None:
        cfg["brand_manual_url"] = args.brand_manual_url or None
    if args.drive_folder_url is not None:
        cfg["drive_folder_url"] = args.drive_folder_url or None
    if args.drive_access_mode is not None:
        cfg["drive_access_mode"] = args.drive_access_mode
    if args.local_dir is not None:
        cfg["local_root_dir"] = str(Path(args.local_dir).expanduser().resolve()) if args.local_dir else None
    if args.canva_connected is not None:
        cfg["canva_connected"] = args.canva_connected
    if args.fallback_provider is not None:
        cfg["image_fallback_provider"] = args.fallback_provider
    if args.fallback_api_key is not None:
        cfg["image_fallback_api_key"] = args.fallback_api_key or None
    if args.ttl_days is not None:
        cfg["brand_manual_ttl_days"] = args.ttl_days

    saved = save_config(cfg)
    print(json.dumps({"saved": str(saved), "status": compute_status(cfg)}, indent=2, ensure_ascii=False))
    return 0


def cmd_ensure_folders(args: argparse.Namespace) -> int:
    cfg = load_config()
    root_raw = args.local_dir or cfg.get("local_root_dir")
    if not root_raw:
        print("Erro: nenhuma pasta local configurada. Informe --local-dir ou execute 'setup'.", file=sys.stderr)
        return 1
    info = ensure_local_structure(Path(root_raw).expanduser().resolve(), ministry=args.ministry)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def cmd_next_filename(args: argparse.Namespace) -> int:
    if not re.fullmatch(r"\d{8}", args.date):
        print("Erro: --date deve estar no formato YYYYMMDD (ex: 20261220).", file=sys.stderr)
        return 1

    cfg = load_config()
    root_raw = args.local_dir or cfg.get("local_root_dir")
    ministry_clean = sanitize_segment(args.ministry, pascal=False)
    name_clean = sanitize_segment(args.name, pascal=True)
    fmt_clean = INVALID_WIN_CHARS_RE.sub("", unicodedata.normalize("NFKD", args.format).encode("ascii", "ignore").decode("ascii")).strip().replace(" ", "-") or "FullHD16-9"
    ext = args.ext.lstrip(".").lower() or "png"

    if args.lock_version is not None:
        version = args.lock_version
    else:
        version = 0
        if root_raw:
            m_dir = Path(root_raw).expanduser().resolve() / ministry_clean
            if m_dir.exists():
                pattern = re.compile(
                    rf"^{re.escape(args.date)}_{re.escape(name_clean)}_v(\d+)_",
                    re.IGNORECASE,
                )
                found_versions = []
                for item in m_dir.iterdir():
                    if item.is_file():
                        match = pattern.match(item.name)
                        if match:
                            found_versions.append(int(match.group(1)))
                if found_versions:
                    version = max(found_versions) + 1

    filename = f"{args.date}_{name_clean}_v{version}_{fmt_clean}.{ext}"
    rel_path = f"{ministry_clean}/{filename}"
    full_path = str(Path(root_raw).expanduser().resolve() / ministry_clean / filename) if root_raw else None

    print(
        json.dumps(
            {
                "ministry": ministry_clean,
                "version": version,
                "filename": filename,
                "relative_path": rel_path,
                "full_path": full_path,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Configuração e gestão de pastas da skill artes-ibrrp")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="Assistente interativo de configuração inicial")
    sub.add_parser("status", help="Exibe status estruturado da configuração e cache")

    p_get = sub.add_parser("get", help="Exibe configuração atual")
    p_get.add_argument("--show-secrets", action="store_true", help="Exibe chaves sem mascaramento")

    p_set = sub.add_parser("set", help="Define campos de configuração por flags")
    p_set.add_argument("--brand-manual-url")
    p_set.add_argument("--drive-folder-url")
    p_set.add_argument("--drive-access-mode", choices=["public", "mcp_oauth", "local_only"])
    p_set.add_argument("--local-dir")
    p_set.add_argument("--canva-connected", type=parse_bool)
    p_set.add_argument("--fallback-provider", choices=["none", "gemini", "openai"])
    p_set.add_argument("--fallback-api-key")
    p_set.add_argument("--ttl-days", type=int)

    p_ensure = sub.add_parser("ensure-folders", help="Garante _logos, _imagemRef e pasta do ministério")
    p_ensure.add_argument("--local-dir", help="Sobrescreve local_root_dir configurado")
    p_ensure.add_argument("--ministry", help="Nome da pasta do ministério a garantir")

    p_next = sub.add_parser("next-filename", help="Calcula próximo nome padronizado de arte")
    p_next.add_argument("--ministry", required=True)
    p_next.add_argument("--date", required=True, help="Data do evento em YYYYMMDD")
    p_next.add_argument("--name", required=True, help="Nome identificador do evento/arte")
    p_next.add_argument("--format", required=True, help="Ex: FullHD16-9, Square1-1, Story9-16")
    p_next.add_argument("--ext", default="png")
    p_next.add_argument("--lock-version", type=int, help="Trava versão (ex: formatos derivados após aprovação)")
    p_next.add_argument("--local-dir", help="Sobrescreve local_root_dir configurado")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "setup": cmd_setup,
        "status": cmd_status,
        "get": cmd_get,
        "set": cmd_set,
        "ensure-folders": cmd_ensure_folders,
        "next-filename": cmd_next_filename,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
