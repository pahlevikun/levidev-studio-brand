# Levidev Studio — `assets/` (documented tree)

**Public reference** for brand SVGs, GBP uploads, kit collateral, posts, letterhead, and JSON-LD snippets. Root README and shareable links should use paths under `assets/`. An optional internal `final/` tree may mirror this layout; when both exist, `final/` can win for regeneration — sync into `assets/` before publishing links.

Legal name **PT. Levidev Studio Digital** appears on letterhead only, not in logo SVGs.

## Layout

| Path | Purpose |
|------|---------|
| **Root `*.svg`** | Canonical lockups (`icon-only-*`, `full-icon-*`, `wordmark-*`, `wordmark-text-*`, `banner-*`, `cover-*`). |
| `marks/` | Wordmark variants aligned with root SVGs (light/dark and animated). |
| `gbp/` | Google Business Profile PNG/SVG exports. **Banner previews** as `banner*.svg` beside `banner.png` / `banner-light.png`. |
| `kit/` | Brand kit (platform icons, social cards, boards, HTML previews). Open `kit/presentation-board.html` from this folder. |
| `posts/` | GBP post images (`services-*`, `start-*`, EN/ID). |
| `letterhead/` | A4 HTML/PDF/SVG kopsurat — see `letterhead/README.md`. |
| `linkedin-banner/` | LinkedIn company page cover (1128×191): `company-cover.svg`, 2x `company-cover.png`, and the `build.py` that generates both. |
| `youtube-banner/` | YouTube channel art (2048×1152) and channel icon (800×800): `channel-banner.svg`/`.png`, `channel-icon.png`, and the `build.py` that generates them. |
| `schema-*.jsonld` | Structured data snippets for the site. |

## Naming cheat sheet (canonical root → GBP PNG)

| Canonical (`assets/` root) | `assets/gbp/` PNG (static source) |
|---------------------------|-----------------------------------|
| `icon-only-light.svg` | `icon-only.png`, `logo-symbol.png` |
| `icon-only-dark.svg` | `icon-only-dark.png`, `logo-symbol-dark.png` |
| `full-icon-light.svg` | `logo-wordmark.png` |
| `full-icon-dark.svg` | `logo-dark.png` |
| `wordmark-light.svg` | `wordmark.png` |
| `wordmark-dark.svg` | `wordmark-dark.png` |
| `wordmark-text-light.svg` / `marks/wordmark-text-light.svg` | `logo-text-light.png` |
| `wordmark-text-dark.svg` / `marks/wordmark-text-dark.svg` | `logo-text-dark.png` |
| `wordmark-text-wide-light.svg` / `marks/wordmark-wide-light.svg` | `wordmark-text-wide-light.png` |
| `wordmark-text-wide-dark.svg` / `marks/wordmark-wide-dark.svg` | `wordmark-text-wide-dark.png` |
| `banner-dark.svg` | `banner.png` |
| `banner-light.svg` | `banner-light.png` |
| `cover-en.svg` | `cover-en.png` |
| `cover-id.svg` | `cover-id.png` |

## Hero / GBP banners (904×256)

| Static | Animated (CSS in `<defs><style>`; tagline **Smartest way forward**) |
|--------|---------------------------------------------------------------------|
| `assets/banner-dark.svg` | `assets/banner-animated-dark.svg` |
| `assets/banner-light.svg` | `assets/banner-animated-light.svg` |

**`assets/gbp/` mirrors** for preview next to GBP PNGs:

| Static | Animated |
|--------|----------|
| `assets/gbp/banner.svg` | `assets/gbp/banner-animated.svg` |
| `assets/gbp/banner-light.svg` | `assets/gbp/banner-light-animated.svg` |

Upload raster: `assets/gbp/banner.png`, `assets/gbp/banner-light.png` (from the matching **static** SVG via `rsvg-convert` at 904×256).

Animated banners keep full opacity at frame 0 so static IDE preview stays readable; motion is rose float, cursor blink, and service-row emphasis (see `@keyframes` in the animated SVGs).

## LinkedIn company cover (1128×191)

Upload `assets/linkedin-banner/company-cover.png` (2256×382). The copy sits right of x=336 and between y=30 and y=160, clear of the page logo in the bottom-left and of the phone crop. `preview-page.png` is a mock of the page with the dark and light icon; its logo position is an estimate, not a LinkedIn measurement.

Rebuild from `assets/linkedin-banner/`: `uv run build.py <fonts_dir> <simple_icons_dir>` (inputs listed at the top of `build.py`). Text is outlined to paths, so the SVG needs no fonts.

## YouTube channel art (2048×1152)

Upload `assets/youtube-banner/channel-banner.png` (banner) and `assets/youtube-banner/channel-icon.png` (icon, from `icon-only-dark.svg`). Copy and mark sit inside the 1235×338 safe area every device shows (x 406–1641, y 407–745); stack tiles and tool cards fill the 2048×423 desktop band; the lattice and glow fill the rest for TV.

Rebuild from `assets/youtube-banner/`: `uv run build.py <fonts_dir> <simple_icons_dir>` (same inputs as the LinkedIn build).

## Quick open

- Letterhead blank: `assets/letterhead/letterhead-blank.html`
- Letterhead sample: `assets/letterhead/letterhead-sample.html`
- Kit board: `assets/kit/presentation-board.html`
- GBP cover ID: `assets/gbp/cover-id.png`
- GBP banner (dark, animated): `assets/gbp/banner-animated.svg`
- GBP banner (light, static PNG): `assets/gbp/banner-light.png`

## Validation

After edits, run `xmllint --noout` on touched SVGs. Re-render GBP PNGs with `rsvg-convert` from the matching canonical SVG. Letterhead PDFs: Chrome headless (see `letterhead/README.md`).
