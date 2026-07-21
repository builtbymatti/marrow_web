#!/usr/bin/env python3
"""Convert neutral source art into Marrow's deterministic two-color dither."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageColor, ImageOps


BAYER_8X8 = (
    (0, 48, 12, 60, 3, 51, 15, 63),
    (32, 16, 44, 28, 35, 19, 47, 31),
    (8, 56, 4, 52, 11, 59, 7, 55),
    (40, 24, 36, 20, 43, 27, 39, 23),
    (2, 50, 14, 62, 1, 49, 13, 61),
    (34, 18, 46, 30, 33, 17, 45, 29),
    (10, 58, 6, 54, 9, 57, 5, 53),
    (42, 26, 38, 22, 41, 25, 37, 21),
)


@dataclass(frozen=True)
class DitherSettings:
    ink: tuple[int, int, int]
    paper: tuple[int, int, int]
    black_point: int
    white_point: int
    gamma: float
    threshold: float
    strength: float
    crop_threshold: int
    crop_padding: float
    max_size: int
    pixel_scale: int
    transparent: bool


def parse_color(value: str) -> tuple[int, int, int]:
    return ImageColor.getrgb(value)


def crop_source(image: Image.Image, threshold: int, padding_ratio: float) -> Image.Image:
    gray = ImageOps.grayscale(image)
    subject_mask = gray.point(lambda value: 255 if value < threshold else 0)
    bbox = subject_mask.getbbox()
    if bbox is None:
        return image.copy()

    left, top, right, bottom = bbox
    padding = round(max(right - left, bottom - top) * padding_ratio)
    expanded = (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )
    return image.crop(expanded)


def resize_source(image: Image.Image, max_size: int) -> Image.Image:
    if max(image.size) <= max_size:
        return image
    resized = image.copy()
    resized.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return resized


def ordered_dither(image: Image.Image, settings: DitherSettings) -> Image.Image:
    source = resize_source(
        crop_source(image.convert("RGB"), settings.crop_threshold, settings.crop_padding),
        settings.max_size,
    )
    output_size = source.size
    work_size = (
        max(1, round(source.width / settings.pixel_scale)),
        max(1, round(source.height / settings.pixel_scale)),
    )
    gray = ImageOps.grayscale(source).resize(work_size, Image.Resampling.BOX)
    width, height = gray.size
    luminance = gray.tobytes()

    ink_rgba = (*settings.ink, 255)
    paper_rgba = (*settings.paper, 0 if settings.transparent else 255)
    pixels = bytearray(width * height * 4)
    level_range = settings.white_point - settings.black_point

    for index, value in enumerate(luminance):
        x = index % width
        y = index // width
        normalized = min(1.0, max(0.0, (value - settings.black_point) / level_range))
        normalized = normalized**settings.gamma
        bayer = (BAYER_8X8[y & 7][x & 7] + 0.5) / 64.0
        local_threshold = min(0.98, max(0.02, settings.threshold + (bayer - 0.5) * settings.strength))
        color = ink_rgba if normalized < local_threshold else paper_rgba
        offset = index * 4
        pixels[offset : offset + 4] = bytes(color)

    dithered = Image.frombytes("RGBA", (width, height), bytes(pixels))
    return dithered.resize(output_size, Image.Resampling.NEAREST)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Apply levels, gamma, an 8x8 Bayer threshold, and a strict Marrow gradient map.",
    )
    parser.add_argument("inputs", nargs="+", type=Path, help="Source image files")
    parser.add_argument("--output-dir", type=Path, default=Path("assets/process-branded"))
    parser.add_argument("--suffix", default="-dither", help="Filename suffix before .png")
    parser.add_argument("--ink", default="#A50104", type=parse_color)
    parser.add_argument("--paper", default="#F3F3F3", type=parse_color)
    parser.add_argument("--black-point", default=18, type=int)
    parser.add_argument("--white-point", default=249, type=int)
    parser.add_argument("--gamma", default=1.08, type=float)
    parser.add_argument("--threshold", default=0.66, type=float)
    parser.add_argument("--strength", default=0.28, type=float)
    parser.add_argument("--crop-threshold", default=246, type=int)
    parser.add_argument("--crop-padding", default=0.045, type=float)
    parser.add_argument("--max-size", default=1400, type=int)
    parser.add_argument(
        "--pixel-scale",
        default=5,
        type=int,
        help="Source pixels represented by one ordered-dither cell before nearest-neighbor upscaling",
    )
    parser.add_argument("--transparent", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.white_point <= args.black_point:
        raise SystemExit("--white-point must be greater than --black-point")
    if not 0 <= args.threshold <= 1:
        raise SystemExit("--threshold must be between 0 and 1")
    if not 0 <= args.strength <= 1:
        raise SystemExit("--strength must be between 0 and 1")
    if args.pixel_scale < 1:
        raise SystemExit("--pixel-scale must be at least 1")

    settings = DitherSettings(
        ink=args.ink,
        paper=args.paper,
        black_point=args.black_point,
        white_point=args.white_point,
        gamma=args.gamma,
        threshold=args.threshold,
        strength=args.strength,
        crop_threshold=args.crop_threshold,
        crop_padding=args.crop_padding,
        max_size=args.max_size,
        pixel_scale=args.pixel_scale,
        transparent=args.transparent,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for source_path in args.inputs:
        if not source_path.is_file():
            raise SystemExit(f"Source file not found: {source_path}")
        with Image.open(source_path) as source:
            result = ordered_dither(source, settings)
        output_path = args.output_dir / f"{source_path.stem}{args.suffix}.png"
        result.save(output_path, optimize=True)
        print(f"{source_path} -> {output_path} ({result.width}x{result.height})")


if __name__ == "__main__":
    main()
