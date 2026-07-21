<p align="center">
  <img src="assets/logo-wordmark.svg" width="190" alt="marrow" />
</p>

<p align="center">
  The launch site for Marrow, a private memory layer that turns screen context into structured notes for AI agents.
</p>

# marrow_web

A static, light-first product site built with semantic HTML, hand-authored CSS,
vanilla JavaScript, and restrained GSAP motion. It has no framework, build step,
analytics, or runtime package manager.

## Implementation

- An asymmetric editorial layout instead of a component-library landing page.
- Two-color alchemical artwork processed with reproducible dithering tools.
- Nearest-neighbor display assets that keep their pixel structure at browser scale.
- Motion that uses transforms, respects reduced-motion preferences, and leaves the
  page fully usable without JavaScript.
- English imprint and privacy pages with matching Markdown downloads.
- Local images and animation scripts. General Sans is delivered by Fontshare's
  official service under its font license.

## Run locally

```sh
python3 -m http.server 4173
```

Open [localhost:4173](http://localhost:4173). No environment variables or build
command are required.

## Repository map

```text
.
├── assets/                 Production artwork and dither sources
├── brand-assets/           Logo system, references, and brand notes
├── downloads/              Markdown versions of the legal pages
├── tools/                  Deterministic image pipelines and site checks
├── vendor/                 Licensed GSAP runtime files
├── index.html              Product page
├── imprint.html            Imprint
├── privacy.html            Privacy policy
├── styles.css              Layout and visual system
└── script.js               Progressive motion layer
```

## Asset pipeline

Install the one development dependency when you need to regenerate imagery:

```sh
python3 -m pip install -r requirements-dev.txt
```

The user-supplied process exports in `assets/process-user/` are hardened into
exact two-color display files with:

```sh
./tools/build_user_assets.sh
```

The alternate source pipeline applies levels, an 8 by 8 Bayer threshold, a
strict palette map, and nearest-neighbor upscaling:

```sh
./tools/build_process_assets.sh
```

Agent marks are cropped, mapped to Marrow red, and placed on transparent 96 px
canvases with:

```sh
./tools/build_agent_assets.sh
```

## Quality check

```sh
python3 tools/check_site.py
```

The check validates required pages, metadata, image alternatives, duplicate
IDs, local file references, and cross-page anchors. The same check runs on every
push and pull request.

## Deploy

Publish the repository root as a static site. GitHub Pages, Netlify, Vercel, and
any basic web server can serve it without a build command or output directory.

## License

Original code and assets are available under the [MIT License](LICENSE).
Third-party licenses and attributions are listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
