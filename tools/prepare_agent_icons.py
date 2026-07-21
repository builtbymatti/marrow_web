#!/usr/bin/env python3
"""Create transparent, cropped, nearest-neighbor agent logo assets."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageColor


def parse_color(value: str) -> tuple[int, int, int]:
    return ImageColor.getrgb(value)


def closest_to_ink(
    pixel: tuple[int, int, int],
    ink: tuple[int, int, int],
    paper: tuple[int, int, int],
) -> bool:
    ink_distance = sum((channel - target) ** 2 for channel, target in zip(pixel, ink))
    paper_distance = sum((channel - target) ** 2 for channel, target in zip(pixel, paper))
    return ink_distance <= paper_distance


def prepare(
    image: Image.Image,
    ink: tuple[int, int, int],
    paper: tuple[int, int, int],
    canvas_size: int,
    padding: int,
) -> Image.Image:
    source = image.convert("RGB")
    rgba = Image.new("RGBA", source.size)
    rgba.putdata(
        [
            (*ink, 255) if closest_to_ink(pixel, ink, paper) else (*paper, 0)
            for pixel in source.get_flattened_data()
        ]
    )

    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Image has no visible ink pixels")

    cropped = rgba.crop(bbox)
    available = canvas_size - (padding * 2)
    cropped.thumbnail((available, available), Image.Resampling.NEAREST)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (*paper, 0))
    offset = ((canvas_size - cropped.width) // 2, (canvas_size - cropped.height) // 2)
    canvas.paste(cropped, offset, cropped)
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("assets/agent-clear"))
    parser.add_argument("--ink", type=parse_color, default="#A50104")
    parser.add_argument("--paper", type=parse_color, default="#F3F3F3")
    parser.add_argument("--canvas-size", type=int, default=96)
    parser.add_argument("--padding", type=int, default=4)
    args = parser.parse_args()

    if args.canvas_size <= args.padding * 2:
        raise SystemExit("Canvas must be larger than twice the padding")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for source_path in args.inputs:
        if not source_path.is_file():
            raise SystemExit(f"Source file not found: {source_path}")
        with Image.open(source_path) as source:
            result = prepare(source, args.ink, args.paper, args.canvas_size, args.padding)
        output_path = args.output_dir / source_path.name
        result.save(output_path, optimize=True)
        print(f"{source_path} -> {output_path}")


if __name__ == "__main__":
    main()
