#!/usr/bin/env python3
"""Fallback opcional de geração de imagem via API (Gemini ou OpenAI) usando stdlib."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from config_manager import load_config


def call_gemini_imagen(api_key: str, prompt: str, aspect: str, quality: str) -> bytes:
    model = "imagen-3.0-fast-generate-001" if quality == "draft" else "imagen-3.0-generate-002"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={api_key}"
    payload = {
        "instances": [{"prompt": prompt}],
        "parameters": {
            "sampleCount": 1,
            "aspectRatio": aspect,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["predictions"][0]["bytesBase64Encoded"]
    return base64.b64decode(b64)


def call_openai_image(api_key: str, prompt: str, aspect: str, quality: str, transparent: bool) -> bytes:
    size_map = {
        "16:9": "1536x1024",
        "1:1": "1024x1024",
        "9:16": "1024x1536",
    }
    url = "https://api.openai.com/v1/images/generations"
    payload: dict[str, object] = {
        "model": "gpt-image-1",
        "prompt": prompt,
        "size": size_map[aspect],
        "quality": "low" if quality == "draft" else "high",
    }
    if transparent:
        payload["background"] = "transparent"
        payload["output_format"] = "png"

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["data"][0]["b64_json"]
    return base64.b64decode(b64)


def main() -> int:
    parser = argparse.ArgumentParser(description="Fallback de geração de imagem para assistentes sem gerador nativo")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--aspect", default="16:9", choices=["16:9", "1:1", "9:16"])
    parser.add_argument("--quality", default="draft", choices=["draft", "final"])
    parser.add_argument("--transparent", action="store_true")
    parser.add_argument("--provider", choices=["gemini", "openai"], help="Sobrescreve config.json")
    args = parser.parse_args()

    cfg = load_config()
    provider = args.provider or cfg.get("image_fallback_provider") or "none"
    if provider == "none":
        print(
            "Erro: nenhum provedor fallback configurado. Configure via config_manager.py setup ou use o gerador nativo do assistente.",
            file=sys.stderr,
        )
        return 1

    env_key = "GEMINI_API_KEY" if provider == "gemini" else "OPENAI_API_KEY"
    api_key = cfg.get("image_fallback_api_key") or os.environ.get(env_key)
    if not api_key:
        print(f"Erro: chave de API ausente para '{provider}'. Defina no config.json ou em {env_key}.", file=sys.stderr)
        return 1

    prompt = args.prompt
    if args.transparent and provider == "gemini":
        prompt = f"{prompt}. Fundo totalmente transparente / isolado em fundo limpo para recorte."

    try:
        if provider == "gemini":
            img_bytes = call_gemini_imagen(api_key, prompt, args.aspect, args.quality)
        else:
            img_bytes = call_openai_image(api_key, prompt, args.aspect, args.quality, args.transparent)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"Erro HTTP ({exc.code}) na API {provider}: {body}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Erro ao gerar imagem via {provider}: {exc}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(img_bytes)
    print(f"Imagem gerada com sucesso em: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
