# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools", "uharfbuzz"]
# ///
"""Build the Levidev Studio LinkedIn company cover as SVG (text outlined to paths) and 2x PNG.

Usage: uv run build.py <fonts_dir> <simple_icons_dir>
Fonts: figtree-latin-500-normal.woff and geist-mono-500.woff (the site repo keeps
them in assets/og-fonts), plus figtree-latin-300-normal.woff from Fontsource.
Icons: Simple Icons SVGs named <slug>.svg. PNG export needs rsvg-convert.
"""

import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

W, H = 1128, 191
PNG_SCALE = 2
HERE = Path(__file__).resolve().parent

# levidev.studio dark-theme tokens.
GROUND = "#0f0d0b"
FIELD = "#17130f"
FIELD_WARM = "#241b1b"
CARD = "#241e19"
CARD_SIDE = "#0a0807"
CREAM = "#ece4d2"
MUTED = "#a39a88"
ROSE = "#98585c"
ROSE_LIGHT = "#dca3a0"
PLUM = "#8a4a74"
PLUM_LIGHT = "#c9a0bd"

# LinkedIn draws the page logo over the bottom-left corner, and phones show roughly
# the middle 900px with the logo further right. Copy stays right of TEXT_X and
# between y=30 and y=160; nothing that matters sits in the bottom-left.
TEXT_X = 336
TEXT_MAX_W = 440
HEADLINE_SIZE = 34
LABEL_SIZE = 10
TRACKING = 0.16

EYEBROW = "AGENTIC-FIRST · OPEN-SOURCE FIRST · WEEKEND STUDIO"
# (text, face, colour, size multiplier, tracking)
HEADLINE = [
    ("Smartest way forward.", "sans", CREAM, 1.0, -0.022),
    ("Clarity first, built to last.", "light", PLUM_LIGHT, 1.0, -0.018),
]
SUBLINES = [
    [("FOR ", MUTED), ("MOBILE · WEB · BACKEND · AI · DESIGN · PROMOTION", CREAM)],
    [("SMALL TEAM · AGENTS IN THE LOOP · ", MUTED), ("CODE IN THE OPEN", ROSE_LIGHT)],
]

# Everything decorative lies on one isometric floor: local x runs down-right, local y down-left.
ISO = "0.866 0.5 -0.866 0.5"

# Stack tiles in interlocking rows across the top-left, above the logo: mobile, web, backend and AI.
TILE = 28
TILE_ICON = 16
TILE_STEP = 60
STACK_X, STACK_Y = 42, 11
STACK_ROWS = [
    ["flutter", "kotlin", "android", "swift"],
    ["react", "nextdotjs", "typescript"],
    ["go", "elixir", "postgresql", "claude"],
]

# The mark in its own coordinates (levidev.studio/icon.svg), drawn as solids.
MARK_SCALE = 0.85
MARK_X, MARK_Y = 806, 176  # where mark point (50, 402) lands
BARS = [(50, 162, 24, 232), (84, 180, 24, 234)]
SLAB_DEPTH = 10
# (top face, right-facing edge, left-facing edge or None, colours top/top-end/right/left)
SLABS = [
    ([(115, 352), (177, 316), (199, 327), (115, 375)], ((115, 375), (199, 327)), None,
     ("#b06f72", ROSE, "#643539", "#7a4347")),
    ([(115, 390), (212, 335), (233, 347), (136, 402)], ((136, 402), (233, 347)), ((115, 390), (136, 402)),
     ("#a2608b", PLUM, "#57304c", "#6c3a5b")),
]

# Tool cards on the floor: (name, x, y, width).
PANELS = [("mdz", 934, 6, 66), ("Levistack", 1000, 92, 98), ("ApplyDiff", 1058, 22, 98)]
PANEL_H = 34


class Typeface:
    def __init__(self, path: Path):
        self.tt = TTFont(path)
        self.tt.flavor = None
        sfnt = BytesIO()
        self.tt.save(sfnt)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.font = hb.Font(hb.Face(sfnt.getvalue()))

    def shape(self, text: str, size: float, tracking_em: float = 0.0):
        """Return [(x, svg_path_d)] in px and the total advance."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": True})
        scale = size / self.upm
        track = tracking_em * self.upm
        out, pen_x = [], 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = SVGPathPen(self.glyphs)
            self.glyphs[self.order[info.codepoint]].draw(pen)
            out.append(((pen_x + pos.x_offset) * scale, pen.getCommands()))
            pen_x += pos.x_advance + track
        return out, (pen_x - track) * scale


def text_paths(face, text, size, x, baseline, fill, tracking=0.0):
    glyphs, width = face.shape(text, size, tracking)
    scale = size / face.upm
    parts = [
        f'<path transform="translate({x + gx:.2f} {baseline:.2f}) scale({scale:.5f} {-scale:.5f})" d="{d}"/>'
        for gx, d in glyphs if d
    ]
    return f'<g fill="{fill}">{"".join(parts)}</g>', width


def load_logos(icons_dir: Path):
    logos = {}
    for slug in (slug for row in STACK_ROWS for slug in row):
        svg = (icons_dir / f"{slug}.svg").read_text()
        match = re.search(r'<path d="([^"]+)"', svg)
        if 'viewBox="0 0 24 24"' not in svg or not match:
            raise ValueError(f"{slug}.svg is not a single-path 24x24 Simple Icons file")
        logos[slug] = match.group(1)
    return logos


def stack_tiles(logos):
    sides, tops = [], []
    square = f'<rect width="{TILE}" height="{TILE}" rx="6"'
    inset = (TILE - TILE_ICON) / 2
    for row, slugs in enumerate(STACK_ROWS):
        for col, slug in enumerate(slugs):
            x = STACK_X + TILE_STEP * col + (TILE_STEP / 2) * (row % 2)
            y = STACK_Y + TILE_STEP * 0.2887 * row  # half a step along the 30-degree grid
            sides.append(f'<g transform="matrix({ISO} {x} {y + 3.5})">{square}/></g>')
            tops.append(
                f'<g transform="matrix({ISO} {x} {y})">{square} fill="{CARD}" stroke="{CREAM}" stroke-opacity="0.2"/>'
                f'<path fill="{CREAM}" fill-opacity="0.78" transform="translate({inset} {inset}) scale({TILE_ICON / 24:.4f})" d="{logos[slug]}"/></g>'
            )
    return (
        f'<g fill="{CARD_SIDE}" stroke="{CREAM}" stroke-opacity="0.1">{"".join(sides)}</g>{"".join(tops)}'
    )


def iso_lattice():
    """Dots on the isometric grid the mark is drawn on, clear of the copy in the middle."""
    dots = []
    for col, gx in enumerate(range(6, W + 19, 19)):
        fade = max((330 - gx) / 330, (gx - 700) / 300)
        if fade <= 0.05:
            continue
        for row, gy in enumerate(range(7, H, 11)):
            if (col + row) % 2 == 0:
                dots.append(f'<circle cx="{gx}" cy="{gy}" r="1" fill-opacity="{0.26 * min(1.0, fade):.3f}"/>')
    return f'<g fill="{CREAM}">{"".join(dots)}</g>'


def points(pts, dy=0.0):
    return " ".join(f"{x},{y + dy}" for x, y in pts)


def wall(edge, fill):
    (x1, y1), (x2, y2) = edge
    quad = [(x1, y1), (x2, y2), (x2, y2 + SLAB_DEPTH), (x1, y1 + SLAB_DEPTH)]
    return f'<polygon points="{points(quad)}" fill="{fill}"/>'


def mark_solids():
    place = f'translate({MARK_X} {MARK_Y}) scale({MARK_SCALE}) translate(-50 -402)'
    shadows, bars, slabs, gradients = [], [], [], []
    for x, y, w, h in BARS:
        shadows.append(f'<rect x="{x + 16}" y="{y + 10}" width="{w}" height="{h}" rx="{w / 2}"/>')
        bars.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w / 2}" fill="url(#bar)"/>'
            f'<rect x="{x + 5}" y="{y + 8}" width="3" height="{h - 16}" rx="1.5" fill="#ffffff" fill-opacity="0.22"/>'
        )
    for i, (top, right_edge, left_edge, (c0, c1, c_right, c_left)) in enumerate(SLABS):
        gradients.append(
            f'<linearGradient id="slab{i}" x1="0" y1="1" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c0}"/></linearGradient>'
        )
        shadows.append(f'<polygon points="{points([(x + 10, y) for x, y in top], SLAB_DEPTH + 12)}"/>')
        slabs.append(wall(right_edge, c_right))
        if left_edge:
            slabs.append(wall(left_edge, c_left))
        slabs.append(f'<polygon points="{points(top)}" fill="url(#slab{i})"/>')
    defs = (
        '<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#cfc7b3"/><stop offset="0.38" stop-color="#b2a994"/>'
        '<stop offset="0.74" stop-color="#8d846f"/><stop offset="1" stop-color="#655d4d"/></linearGradient>'
        + "".join(gradients)
    )
    body = (
        f'<g transform="{place}">'
        f'<g fill="#000000" fill-opacity="0.5" filter="url(#soft)">{"".join(shadows)}</g>'
        f'{"".join(bars)}{"".join(slabs)}</g>'
    )
    return defs, body


def panel(sans, name, x, y, w):
    title, _ = text_paths(sans, name, 12.5, 10, 16.5, CREAM, -0.01)
    card = f'<rect width="{w}" height="{PANEL_H}" rx="4"'
    return (
        f'<g transform="matrix({ISO} {x} {y + 16})" fill="#000000" fill-opacity="0.45" filter="url(#soft)">{card}/></g>'
        f'<g transform="matrix({ISO} {x} {y + 3.5})">{card} fill="{CARD_SIDE}" stroke="{CREAM}" stroke-opacity="0.1"/></g>'
        f'<g transform="matrix({ISO} {x} {y})">{card} fill="{CARD}" stroke="{CREAM}" stroke-opacity="0.24"/>'
        f'{title}'
        f'<rect x="10" y="22.5" width="18" height="2.4" rx="1.2" fill="{ROSE_LIGHT}"/>'
        f'<rect x="32" y="22.5" width="{w - 46}" height="2.4" rx="1.2" fill="{CREAM}" fill-opacity="0.22"/></g>'
    )


def copy_block(faces):
    mono = faces["mono"]
    widest = max(faces[face].shape(text, HEADLINE_SIZE * mul, track)[1] for text, face, _, mul, track in HEADLINE)
    size = min(HEADLINE_SIZE, HEADLINE_SIZE * TEXT_MAX_W / widest)
    cap = size * 0.72
    line_gap = size * 1.16
    label_cap = LABEL_SIZE * 0.74
    gap_above, gap_below, sub_gap = 15, 19, 16
    block_h = (label_cap + gap_above + cap + line_gap * (len(HEADLINE) - 1)
               + gap_below + label_cap + sub_gap * (len(SUBLINES) - 1))
    top = (H - block_h) / 2

    eyebrow_base = top + label_cap
    eyebrow, _ = text_paths(mono, EYEBROW, LABEL_SIZE, TEXT_X + 17, eyebrow_base, CREAM, TRACKING)
    marker = f'<rect x="{TEXT_X}" y="{eyebrow_base - label_cap / 2 - 1:.1f}" width="10" height="2" fill="{ROSE_LIGHT}"/>'

    first_base = eyebrow_base + gap_above + cap
    headline = "".join(
        text_paths(faces[face], text, size * mul, TEXT_X - size * 0.04, first_base + i * line_gap, colour, track)[0]
        for i, (text, face, colour, mul, track) in enumerate(HEADLINE)
    )
    sub_base = first_base + line_gap * (len(HEADLINE) - 1) + gap_below + label_cap
    sublines = []
    for i, segments in enumerate(SUBLINES):
        x = TEXT_X
        for text, colour in segments:
            svg, width = text_paths(mono, text, LABEL_SIZE, x, sub_base + i * sub_gap, colour, TRACKING)
            sublines.append(svg)
            x += width + TRACKING * LABEL_SIZE
    return marker + eyebrow + headline + "".join(sublines)


def build_svg(faces, logos):
    mark_defs, mark = mark_solids()
    panels = "".join(panel(faces["sans"], *spec) for spec in PANELS)
    glow_x = MARK_X + 110
    title = " ".join(text for text, *_ in HEADLINE)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Levidev Studio: {title}">
<title>Levidev Studio, LinkedIn company cover</title>
<defs>
<linearGradient id="field" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="{GROUND}"/><stop offset="0.5" stop-color="{FIELD}"/><stop offset="1" stop-color="{FIELD_WARM}"/></linearGradient>
<radialGradient id="warm" cx="{glow_x}" cy="{H * 0.62:.0f}" r="380" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ROSE}" stop-opacity="0.42"/><stop offset="0.5" stop-color="{PLUM}" stop-opacity="0.16"/><stop offset="1" stop-color="{PLUM}" stop-opacity="0"/></radialGradient>
<radialGradient id="lift" cx="150" cy="20" r="300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{CREAM}" stop-opacity="0.07"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>
{mark_defs}
</defs>
<rect width="{W}" height="{H}" fill="url(#field)"/>
<rect width="{W}" height="{H}" fill="url(#warm)"/>
<rect width="{W}" height="{H}" fill="url(#lift)"/>
{iso_lattice()}
{stack_tiles(logos)}
{panels}
{mark}
{copy_block(faces)}
</svg>
"""


def main():
    fonts, icons = Path(sys.argv[1]), Path(sys.argv[2])
    faces = {
        "sans": Typeface(fonts / "figtree-latin-500-normal.woff"),
        "light": Typeface(fonts / "figtree-latin-300-normal.woff"),
        "mono": Typeface(fonts / "geist-mono-500.woff"),
    }
    svg_path = HERE / "company-cover.svg"
    svg_path.write_text(build_svg(faces, load_logos(icons)), encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(W * PNG_SCALE), "-h", str(H * PNG_SCALE),
         str(svg_path), "-o", str(HERE / "company-cover.png")],
        check=True,
    )
    print("built company-cover.svg + company-cover.png")


if __name__ == "__main__":
    main()
