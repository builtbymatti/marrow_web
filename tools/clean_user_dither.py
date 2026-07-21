#!/usr/bin/env python3
"""Harden supplied dither exports into two exact colors and stable display cells."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageColor


def parse_color(value: str) -> tuple[int, int, int]:
    return ImageColor.getrgb(value)


def nearest_color(
    pixel: tuple[int, int, int],
    ink: tuple[int, int, int],
    paper: tuple[int, int, int],
) -> tuple[int, int, int]:
    ink_distance = sum((channel - target) ** 2 for channel, target in zip(pixel, ink))
    paper_distance = sum((channel - target) ** 2 for channel, target in zip(pixel, paper))
    return ink if ink_distance <= paper_distance else paper


def harden(
    image: Image.Image,
    ink: tuple[int, int, int],
    paper: tuple[int, int, int],
    cell_size: int,
) -> Image.Image:
    source = image.convert("RGB")
    mapped = Image.new("RGB", source.size)
    mapped.putdata([nearest_color(pixel, ink, paper) for pixel in source.get_flattened_data()])

    if cell_size == 1:
        return mapped

    logical_size = (
        max(1, round(mapped.width / cell_size)),
        max(1, round(mapped.height / cell_size)),
    )
    logical = mapped.resize(logical_size, Image.Resampling.NEAREST)
    return logical.resize(mapped.size, Image.Resampling.NEAREST)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("assets/process-display"))
    parser.add_argument("--ink", type=parse_color, default="#A50104")
    parser.add_argument("--paper", type=parse_color, default="#F3F3F3")
    parser.add_argument("--cell-size", type=int, default=3)
    args = parser.parse_args()

    if args.cell_size < 1:
        raise SystemExit("--cell-size must be at least 1")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for source_path in args.inputs:
        if not source_path.is_file():
            raise SystemExit(f"Source file not found: {source_path}")
        with Image.open(source_path) as source:
            result = harden(source, args.ink, args.paper, args.cell_size)
        output_path = args.output_dir / source_path.name
        result.save(output_path, optimize=True)
        print(f"{source_path} -> {output_path}")


if __name__ == "__main__":
    main()
