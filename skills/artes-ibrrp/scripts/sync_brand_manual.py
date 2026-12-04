#!/usr/bin/env python3
"""Sincronização em cache e agendamento (cron / Task Scheduler) do Manual da Marca."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config_manager import (
    get_brand_manual_meta_path,
    get_brand_manual_path,
    load_config,
)

TASK_NAME = "ArtesIBRRP-SyncBrandManual"


def load_meta() -> dict[str, Any]:
    meta_path = get_brand_manual_meta_path()
    if meta_path.exists():
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def save_meta(meta: dict[str, Any]) -> Path:
    meta_path = get_brand_manual_meta_path()
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta_path


def extract_canva_design_id(url: str | None) -> str | None:
    if not url:
        return None
    match = re.search(r"/design/([A-Za-z0-9_-]+)", url)
    return match.group(1) if match else None


def check_state() -> dict[str, Any]:
    cfg = load_config()
    bm_path = get_brand_manual_path()
    meta = load_meta()
    ttl_days = int(cfg.get("brand_manual_ttl_days") or 7)
    last_updated = meta.get("last_updated")
    age_days: float | None = None
    is_stale = True

    if bm_path.exists() and last_updated:
        try:
            dt = datetime.fromisoformat(last_updated.replace("Z", "+00:00"))
            age_days = round((datetime.now(timezone.utc) - dt).total_seconds() / 86400.0, 2)
            is_stale = age_days > ttl_days
        except ValueError:
            is_stale = True
    elif bm_path.exists() and not last_updated:
        is_stale = False

    return {
        "exists": bm_path.exists(),
        "brand_manual_path": str(bm_path),
        "brand_manual_url": cfg.get("brand_manual_url"),
        "design_id": extract_canva_design_id(cfg.get("brand_manual_url")),
        "last_updated": last_updated,
        "age_days": age_days,
        "ttl_days": ttl_days,
        "is_stale": is_stale,
        "needs_mcp_refresh": bool(meta.get("needs_mcp_refresh", False)),
        "source": meta.get("source"),
    }


def cmd_check(_: argparse.Namespace) -> int:
    print(json.dumps(check_state(), indent=2, ensure_ascii=False))
    return 0


def cmd_mark_updated(args: argparse.Namespace) -> int:
    cfg = load_config()
    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    meta = {
        "last_updated": now_iso,
        "source": args.source,
        "brand_manual_url": cfg.get("brand_manual_url"),
        "needs_mcp_refresh": False,
    }
    save_meta(meta)
    print(json.dumps({"status": "updated", "meta": meta}, indent=2, ensure_ascii=False))
    return 0


def cmd_sync(_: argparse.Namespace) -> int:
    cfg = load_config()
    url = cfg.get("brand_manual_url")
    if not url:
        print(
            json.dumps(
                {
                    "status": "missing_url",
                    "message": "brand_manual_url não configurado. Execute config_manager.py setup.",
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    design_id = extract_canva_design_id(url)
    canva_bin = shutil.which("canva")
    if canva_bin and design_id:
        try:
            proc = subprocess.run(
                [canva_bin, "api", "get", f"/v1/designs/{design_id}"],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                meta = load_meta()
                meta["last_checked_cli"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
                meta["needs_mcp_refresh"] = True
                meta["cli_design_metadata_ok"] = True
                save_meta(meta)
                print(
                    json.dumps(
                        {
                            "status": "cli_checked_mcp_refresh_flagged",
                            "design_id": design_id,
                            "message": "Metadados obtidos via canva CLI; síntese detalhada de páginas marcada para refresh via Canva MCP.",
                        },
                        indent=2,
                        ensure_ascii=False,
                    )
                )
                return 0
        except OSError:
            pass

    # Fallback padrão: sinaliza para o assistente atualizar via Canva MCP na próxima execução
    meta = load_meta()
    meta["last_sync_attempt"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    meta["brand_manual_url"] = url
    meta["needs_mcp_refresh"] = True
    save_meta(meta)
    print(
        json.dumps(
            {
                "status": "needs_mcp_refresh",
                "brand_manual_url": url,
                "design_id": design_id,
                "message": "Cache marcado para atualização via Canva MCP (ou exportação manual) na próxima execução da skill.",
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_install_schedule(args: argparse.Namespace) -> int:
    script_path = Path(__file__).resolve()
    python_exe = sys.executable

    if os.name == "nt":
        freq_map = {
            "daily": ("DAILY", []),
            "weekly": ("WEEKLY", ["/D", "MON"]),
            "monthly": ("MONTHLY", ["/D", "1"]),
        }
        sc, extra = freq_map[args.interval]
        cmd_str = f'"{python_exe}" "{script_path}" sync'
        schtasks_cmd = [
            "schtasks",
            "/Create",
            "/F",
            "/TN",
            TASK_NAME,
            "/SC",
            sc,
            *extra,
            "/ST",
            "09:00",
            "/TR",
            cmd_str,
        ]
        proc = subprocess.run(schtasks_cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            print(proc.stderr or proc.stdout, file=sys.stderr)
            return proc.returncode
        print(
            json.dumps(
                {
                    "platform": "windows",
                    "task_name": TASK_NAME,
                    "interval": args.interval,
                    "command": cmd_str,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    cron_map = {
        "daily": "0 9 * * *",
        "weekly": "0 9 * * 1",
        "monthly": "0 9 1 * *",
    }
    cron_expr = cron_map[args.interval]
    cron_line = f'{cron_expr} "{python_exe}" "{script_path}" sync # {TASK_NAME}'
    existing = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=False)
    lines = [
        line
        for line in (existing.stdout.splitlines() if existing.returncode == 0 else [])
        if TASK_NAME not in line
    ]
    lines.append(cron_line)
    new_cron = "\n".join(lines) + "\n"
    proc = subprocess.run(["crontab", "-"], input=new_cron, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        return proc.returncode
    print(json.dumps({"platform": "posix", "cron": cron_line}, indent=2, ensure_ascii=False))
    return 0


def cmd_uninstall_schedule(_: argparse.Namespace) -> int:
    if os.name == "nt":
        proc = subprocess.run(
            ["schtasks", "/Delete", "/F", "/TN", TASK_NAME],
            capture_output=True,
            text=True,
            check=False,
        )
        print(json.dumps({"platform": "windows", "removed": proc.returncode == 0}, indent=2))
        return 0

    existing = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=False)
    if existing.returncode != 0:
        print(json.dumps({"platform": "posix", "removed": False}, indent=2))
        return 0
    lines = [line for line in existing.stdout.splitlines() if TASK_NAME not in line]
    new_cron = ("\n".join(lines) + "\n") if lines else ""
    subprocess.run(["crontab", "-"], input=new_cron, text=True, capture_output=True, check=False)
    print(json.dumps({"platform": "posix", "removed": True}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sincronização e agendamento do Manual da Marca")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Verifica estado do cache local brand-manual.md")
    sub.add_parser("sync", help="Executa verificação/marcação de atualização do Manual da Marca")

    p_mark = sub.add_parser("mark-updated", help="Registra que brand-manual.md foi atualizado")
    p_mark.add_argument("--source", choices=["canva-mcp", "pdf", "manual"], required=True)

    p_inst = sub.add_parser("install-schedule", help="Instala agendamento periódico (Windows/Linux/macOS)")
    p_inst.add_argument("--interval", choices=["daily", "weekly", "monthly"], default="weekly")

    sub.add_parser("uninstall-schedule", help="Remove agendamento periódico")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "check": cmd_check,
        "sync": cmd_sync,
        "mark-updated": cmd_mark_updated,
        "install-schedule": cmd_install_schedule,
        "uninstall-schedule": cmd_uninstall_schedule,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
