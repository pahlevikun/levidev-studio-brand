# Levidev Studio brand family

Canonical git home for the **25 product identity kits**, the **generator pipeline**, and the parent **Levidev Studio** mark. Product repos pull from here via `sync_to_repos.py` / `brand_pr.sh`; do not treat the local `Levidev-Brand-Kits/` folder as source of truth anymore.

## Layout

| Path | Purpose |
|------|---------|
| [`assets/`](assets/) | Parent studio kit (same content as [`levidev/assets/`](levidev/assets/)) — logos, themes, presentation board |
| [`levidev/`](levidev/) | Studio product folder + README for the parent brand |
| `applydiff/`, `stowly/`, … | One folder per catalog product (`stowly` → repo `tabshelf`) |
| [`index.html`](index.html) | Browser gallery of all identities |
| [`icon-themes.html`](icon-themes.html) | Light / dark icon comparison |
| `build.py`, `themes.py`, … | Generator (inputs from [`../brand-lab/`](../brand-lab/)) |
| `sync_to_repos.py`, `brand_pr.sh`, `apply_platform_icons.py` | Roll out to sibling product repos under `../` |
| `zip/` | Per-product archives (regenerate with `pack.py` when validation passes) |

## Upstream

- **Shapes & picks:** `../brand-lab/volume-02/logos/`
- **Catalog (promises, steps, colors):** `../brand-lab/catalog.json`
- **Platform contracts & SVG tooling:** `../logo-kit-svg/scripts/`

## Build (from this repo root)

Requires Python 3, Pillow, fonttools, rsvg-convert (librsvg), and sibling `brand-lab` checked out.

```bash
python3 build.py platform
python3 build.py details
python3 themes.py
python3 finish-themes.py
python3 dark_icons.py
python3 studio.py          # refreshes levidev/ and assets/
python3 theme-pages.py     # English presentation HTML + typography block
python3 polish-pages.py
python3 pack.py              # zips + catalog.json (may fail iOS size audit; kits still valid)
```

Copy `levidev/assets/` into root `assets/` after `studio.py` if you only synced the `levidev/` tree.

## Language

Presentation boards, HTML kit pages, SVG banner taglines, and concept sheet labels are **English** (including workflow steps on banners). Companion serif in boards is Fraunces; labels are outlined Lekuk.

## Studio README snippet

![Levidev Studio](assets/logo-animated.svg)

[View light and dark logos](assets/kit/presentation-board.html)

See [`levidev/README.md`](levidev/README.md) for the parent mark narrative.