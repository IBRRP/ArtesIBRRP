#!/usr/bin/env python3
"""Gera imagem de conferência com overlay das áreas seguras por formato."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print(
        "Erro: biblioteca Pillow não encontrada. Instale com: pip install pillow",
        file=sys.stderr,
    )
    raise SystemExit(1)


FORMAT_SPECS = {
    "FullHD16-9": {
        "size": (1920, 1080),
        "safe_box": (0, 150, 1920, 930),  # faixa verde exata: y=150..930 (780px)
    },
    "Story9-16": {
        "size": (1080, 1920),
        "safe_box": (0, 269, 1080, 1536),  # evita topo 14% e base 20%
    },
    "Square1-1": {
        "size": (1080, 1080),
        "safe_box": (86, 86, 994, 994),  # margem 8% em todos os lados
    },
}


def apply_overlay(image_path: Path, fmt: str, output_path: Path) -> None:
    spec = FORMAT_SPECS[fmt]
    target_w, target_h = spec["size"]
    sx1, sy1, sx2, sy2 = spec["safe_box"]

    base = Image.open(image_path).convert("RGBA")
    if base.size != (target_w, target_h):
        base = base.resize((target_w, target_h), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Regiões externas (fora da área segura) em vermelho semitransparente
    danger_fill = (200, 30, 30, 110)
    if sy1 > 0:
        draw.rectangle([0, 0, target_w, sy1], fill=danger_fill)
    if sy2 < target_h:
        draw.rectangle([0, sy2, target_w, target_h], fill=danger_fill)
    if sx1 > 0:
        draw.rectangle([0, sy1, sx1, sy2], fill=danger_fill)
    if sx2 < target_w:
        draw.rectangle([sx2, sy1, target_w, sy2], fill=danger_fill)

    # Área segura em verde leve + borda nítida
    draw.rectangle([sx1, sy1, sx2 - 1, sy2 - 1], fill=(122, 193, 0, 35), outline=(122, 193, 0, 230), width=4)

    composed = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    composed.save(output_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sobrepõe gabarito de área segura para conferência visual")
    parser.add_argument("--image", required=True, help="Imagem de entrada")
    parser.add_argument("--format", required=True, choices=list(FORMAT_SPECS.keys()))
    parser.add_argument("--output", required=True, help="Caminho da imagem de conferência")
    args = parser.parse_args()

    apply_overlay(Path(args.image), args.format, Path(args.output))
    print(f"Preview de área segura gerado em: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
