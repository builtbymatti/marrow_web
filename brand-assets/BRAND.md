# marrow brand reference

The production site is the primary implementation reference. This directory
keeps the supporting identity assets and selected source frames that informed
it.

## Core palette

| Role | Value | Use |
| --- | --- | --- |
| Marrow red | `#A50104` | Primary action, logo, and kept-state accent |
| Marrow dark | `#0C090D` | Primary text and raw-state accent |
| Marrow off-white | `#F3F3F3` | Page surface and image paper color |
| Muted gray | `#655F62` | Secondary copy |

## Typography

General Sans is the only type family used by the site. The working range is
200 to 600. Display typography relies on scale, line length, and spacing rather
than a separate headline face.

The website loads General Sans from Fontshare's official delivery service. Raw
font files are not stored here because the ITF Free Font License does not allow
public redistribution or independent font serving.

## Logo

The mark and lowercase wordmark are used without a tile or container. On light
surfaces, the primary color is Marrow red. Preserve the SVG aspect ratio and do
not stretch the lockup.

Production-ready logo files live in `../assets/`. Original SVG exports remain
in `logos/svg/`.

## Artwork

The visual language pairs clean product typography with two-color alchemical
engravings. Dither cells must remain hard-edged. Use nearest-neighbor scaling
and exact palette mapping instead of CSS filters or browser interpolation.

- `artwork/exploration/` contains the exploratory artwork frame.
- `reference-frames/` contains selected Figma presentation frames.
- `agent_logos_dithered/` contains the supplied agent-mark exports.
- `social/profile-pictures/` contains square identity crops.

The production dither inputs, outputs, and their rebuild scripts live in
`../assets/` and `../tools/`.
