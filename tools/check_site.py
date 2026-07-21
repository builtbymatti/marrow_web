#!/usr/bin/env python3
"""Run dependency-free structural checks against the static Marrow site."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = tuple(sorted(ROOT.glob("*.html")))
REQUIRED_FILES = (
    ROOT / "index.html",
    ROOT / "imprint.html",
    ROOT / "privacy.html",
    ROOT / "downloads" / "imprint.md",
    ROOT / "downloads" / "privacy.md",
)
REMOTE_SCHEMES = {"http", "https", "mailto", "tel", "data"}
PROHIBITED_COPY = {"\u2013": "en dash", "\u2014": "em dash"}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.references: list[tuple[str, str]] = []
        self.images_without_alt: list[str] = []
        self.has_description = False
        self.has_lang = False
        self.title_depth = 0
        self.title_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "html" and values.get("lang"):
            self.has_lang = True
        if tag == "meta" and values.get("name") == "description" and values.get("content"):
            self.has_description = True
        if tag == "title":
            self.title_depth += 1
        if element_id := values.get("id"):
            self.ids.append(element_id)
        if tag == "img" and "alt" not in values:
            self.images_without_alt.append(values.get("src") or "<missing src>")
        for attribute in ("href", "src"):
            if value := values.get(attribute):
                self.references.append((attribute, value))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self.title_depth:
            self.title_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.title_depth:
            self.title_text.append(data)


def parse_page(path: Path) -> PageParser:
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def local_target(page: Path, reference: str) -> tuple[Path, str] | None:
    parsed = urlsplit(reference)
    if parsed.scheme in REMOTE_SCHEMES or reference.startswith("//"):
        return None
    target_path = page if not parsed.path else (page.parent / unquote(parsed.path)).resolve()
    return target_path, unquote(parsed.fragment)


def main() -> int:
    errors: list[str] = []
    parsers: dict[Path, PageParser] = {}

    for required in REQUIRED_FILES:
        if not required.is_file():
            errors.append(f"missing required file: {required.relative_to(ROOT)}")

    for page in HTML_FILES:
        parser = parse_page(page)
        parsers[page.resolve()] = parser
        page_name = page.relative_to(ROOT)

        if not parser.has_lang:
            errors.append(f"{page_name}: missing html lang attribute")
        if not parser.has_description:
            errors.append(f"{page_name}: missing meta description")
        if not "".join(parser.title_text).strip():
            errors.append(f"{page_name}: missing document title")
        for image in parser.images_without_alt:
            errors.append(f"{page_name}: image has no alt attribute: {image}")

        duplicates = sorted({value for value in parser.ids if parser.ids.count(value) > 1})
        for duplicate in duplicates:
            errors.append(f"{page_name}: duplicate id #{duplicate}")

        text = page.read_text(encoding="utf-8")
        for character, label in PROHIBITED_COPY.items():
            if character in text:
                errors.append(f"{page_name}: contains a prohibited {label}")

    for page, parser in parsers.items():
        for attribute, reference in parser.references:
            target = local_target(page, reference)
            if target is None:
                continue
            target_path, fragment = target
            page_name = page.relative_to(ROOT)
            if not target_path.exists():
                errors.append(f"{page_name}: broken {attribute} reference: {reference}")
                continue
            if fragment and target_path.suffix.lower() == ".html":
                target_parser = parsers.get(target_path.resolve()) or parse_page(target_path)
                if fragment not in target_parser.ids:
                    errors.append(f"{page_name}: missing anchor #{fragment} in {target_path.name}")

    for markdown in ROOT.rglob("*.md"):
        if "source" in markdown.relative_to(ROOT).parts:
            continue
        text = markdown.read_text(encoding="utf-8")
        for character, label in PROHIBITED_COPY.items():
            if character in text:
                errors.append(f"{markdown.name}: contains a prohibited {label}")

    if errors:
        print("Site checks failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"Site checks passed for {len(HTML_FILES)} HTML pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
