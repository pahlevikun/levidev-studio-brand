# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools", "uharfbuzz"]
# ///
"""Build the Levidev Studio YouTube channel banner (2048x1152) and channel icon (800x800).

Usage: uv run build.py <fonts_dir> <simple_icons_dir>
Same inputs as ../linkedin-banner/build.py: figtree-latin-500-normal.woff,
figtree-latin-300-normal.woff, geist-mono-500.woff and Simple Icons SVGs.
PNG export needs rsvg-convert.
"""

import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

W, H = 2048, 1152
HERE = Path(__file__).resolve().parent
ICON_SVG = HERE.parent / "icon-only-dark.svg"
ICON_PX = 800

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

# YouTube crops per device: phones see only the centred 1235x338, desktop the full-width
# 2048x423 band, TV the whole canvas. Copy and mark stay in SAFE; tiles and cards in DESKTOP.
SAFE = (406.5, 407, 1641.5, 745)
DESKTOP = (0, 364.5, W, 787.5)

TEXT_X = 470
TEXT_MAX_W = 740
HEADLINE_SIZE = 70
LABEL_SIZE = 18
TRACKING = 0.16

EYEBROW = "AGENTIC-FIRST · OPEN-SOURCE FIRST · WEEKEND STUDIO"
HEADLINE = [
    ("Smartest way forward.", "sans", CREAM, -0.022),
    ("Clarity first, built to last.", "light", PLUM_LIGHT, -0.018),
]
SUBLINES = [
    [("FOR ", MUTED), ("MOBILE · WEB · BACKEND · AI · DESIGN · PROMOTION", CREAM)],
    [("SMALL TEAM · AGENTS IN THE LOOP · ", MUTED), ("CODE IN THE OPEN", ROSE_LIGHT)],
]

ISO = "0.866 0.5 -0.866 0.5"

TILE = 50
TILE_ICON = 28
TILE_STEP = 104
STACK_X, STACK_Y = 84, 470
STACK_ROWS = [
    ["flutter", "kotlin", "android"],
    ["swift", "react", "nextdotjs"],
    ["typescript", "go", "elixir"],
    ["postgresql", "redis", "docker"],
    ["python", "tailwindcss", "rust"],
    ["kubernetes", "claude", "githubactions"],
]

MARK_SCALE = 1.2
MARK_X, MARK_Y = 1370, 720  # where mark point (50, 402) lands
BARS = [(50, 162, 24, 232), (84, 180, 24, 234)]
SLAB_DEPTH = 10
SLABS = [
    ([(115, 352), (177, 316), (199, 327), (115, 375)], ((115, 375), (199, 327)), None,
     ("#b06f72", ROSE, "#643539", "#7a4347")),
    ([(115, 390), (212, 335), (233, 347), (136, 402)], ((136, 402), (233, 347)), ((115, 390), (136, 402)),
     ("#a2608b", PLUM, "#57304c", "#6c3a5b")),
]

PANEL_H = 64
PANELS = [("mdz", 1730, 392, 124), ("ApplyDiff", 1800, 510, 186), ("Levistack", 1712, 628, 186)]


class Typeface:
    def __init__(self, path: Path):
        tt = TTFont(path)
        tt.flavor = None
        sfnt = BytesIO()
        tt.save(sfnt)
        self.glyphs = tt.getGlyphSet()
        self.order = tt.getGlyphOrder()
        self.upm = tt["head"].unitsPerEm
        self.font = hb.Font(hb.Face(sfnt.getvalue()))

    def shape(self, text: str, size: float, tracking_em: float = 0.0):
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
    square = f'<rect width="{TILE}" height="{TILE}" rx="10"'
    inset = (TILE - TILE_ICON) / 2
    for row, slugs in enumerate(STACK_ROWS):
        for col, slug in enumerate(slugs):
            x = STACK_X + TILE_STEP * col + (TILE_STEP / 2) * (row % 2)
            y = STACK_Y + TILE_STEP * 0.2887 * row
            sides.append(f'<g transform="matrix({ISO} {x:.1f} {y + 6:.1f})">{square}/></g>')
            tops.append(
                f'<g transform="matrix({ISO} {x:.1f} {y:.1f})">{square} fill="{CARD}" stroke="{CREAM}" stroke-opacity="0.2"/>'
                f'<path fill="{CREAM}" fill-opacity="0.78" transform="translate({inset} {inset}) scale({TILE_ICON / 24:.4f})" d="{logos[slug]}"/></g>'
            )
    return f'<g fill="{CARD_SIDE}" stroke="{CREAM}" stroke-opacity="0.1">{"".join(sides)}</g>{"".join(tops)}'


def iso_lattice():
    """Dots on the isometric grid, fading out around the copy block."""
    x0, y0, x1, y1 = TEXT_X - 40, SAFE[1] - 20, MARK_X - 40, SAFE[3] + 20
    dots = []
    for col, gx in enumerate(range(12, W, 38)):
        for row, gy in enumerate(range(12, H, 22)):
            if (col + row) % 2:
                continue
            dist = max(x0 - gx, gx - x1, y0 - gy, gy - y1, 0)
            fade = min(1.0, dist / 260)
            if fade > 0.05:
                dots.append(f'<circle cx="{gx}" cy="{gy}" r="1.6" fill-opacity="{0.24 * fade:.3f}"/>')
    return f'<g fill="{CREAM}">{"".join(dots)}</g>'


def points(pts, dy=0.0):
    return " ".join(f"{x},{y + dy}" for x, y in pts)


def wall(edge, fill):
    (x1, y1), (x2, y2) = edge
    quad = [(x1, y1), (x2, y2), (x2, y2 + SLAB_DEPTH), (x1, y1 + SLAB_DEPTH)]
    return f'<polygon points="{points(quad)}" fill="{fill}"/>'


def mark_solids():
    place = f"translate({MARK_X} {MARK_Y}) scale({MARK_SCALE}) translate(-50 -402)"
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
    title, _ = text_paths(sans, name, 23, 18, 31, CREAM, -0.01)
    card = f'<rect width="{w}" height="{PANEL_H}" rx="8"'
    return (
        f'<g transform="matrix({ISO} {x} {y + 28})" fill="#000000" fill-opacity="0.45" filter="url(#soft)">{card}/></g>'
        f'<g transform="matrix({ISO} {x} {y + 6})">{card} fill="{CARD_SIDE}" stroke="{CREAM}" stroke-opacity="0.1"/></g>'
        f'<g transform="matrix({ISO} {x} {y})">{card} fill="{CARD}" stroke="{CREAM}" stroke-opacity="0.24"/>'
        f"{title}"
        f'<rect x="18" y="42" width="34" height="4.5" rx="2.25" fill="{ROSE_LIGHT}"/>'
        f'<rect x="60" y="42" width="{w - 86}" height="4.5" rx="2.25" fill="{CREAM}" fill-opacity="0.22"/></g>'
    )


def copy_block(faces):
    mono = faces["mono"]
    widest = max(faces[face].shape(text, HEADLINE_SIZE, track)[1] for text, face, _, track in HEADLINE)
    size = min(HEADLINE_SIZE, HEADLINE_SIZE * TEXT_MAX_W / widest)
    cap = size * 0.72
    line_gap = size * 1.16
    label_cap = LABEL_SIZE * 0.74
    gap_above, gap_below, sub_gap = 30, 38, 30
    block_h = (label_cap + gap_above + cap + line_gap * (len(HEADLINE) - 1)
               + gap_below + label_cap + sub_gap * (len(SUBLINES) - 1))
    top = (SAFE[1] + SAFE[3] - block_h) / 2

    eyebrow_base = top + label_cap
    eyebrow, _ = text_paths(mono, EYEBROW, LABEL_SIZE, TEXT_X + 30, eyebrow_base, CREAM, TRACKING)
    marker = f'<rect x="{TEXT_X}" y="{eyebrow_base - label_cap / 2 - 2:.1f}" width="18" height="3.5" fill="{ROSE_LIGHT}"/>'

    first_base = eyebrow_base + gap_above + cap
    headline = "".join(
        text_paths(faces[face], text, size, TEXT_X - size * 0.04, first_base + i * line_gap, colour, track)[0]
        for i, (text, face, colour, track) in enumerate(HEADLINE)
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
    title = " ".join(text for text, *_ in HEADLINE)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Levidev Studio: {title}">
<title>Levidev Studio, YouTube channel banner</title>
<defs>
<linearGradient id="field" x1="0" y1="0" x2="1" y2="0.5"><stop offset="0" stop-color="{GROUND}"/><stop offset="0.5" stop-color="{FIELD}"/><stop offset="1" stop-color="{FIELD_WARM}"/></linearGradient>
<radialGradient id="warm" cx="{MARK_X + 200}" cy="{H / 2:.0f}" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ROSE}" stop-opacity="0.42"/><stop offset="0.5" stop-color="{PLUM}" stop-opacity="0.16"/><stop offset="1" stop-color="{PLUM}" stop-opacity="0"/></radialGradient>
<radialGradient id="lift" cx="260" cy="{H / 2:.0f}" r="560" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{CREAM}" stop-opacity="0.07"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient>
<linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GROUND}" stop-opacity="0.7"/><stop offset="0.3" stop-color="{GROUND}" stop-opacity="0"/><stop offset="0.7" stop-color="{GROUND}" stop-opacity="0"/><stop offset="1" stop-color="{GROUND}" stop-opacity="0.7"/></linearGradient>
<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
{mark_defs}
</defs>
<rect width="{W}" height="{H}" fill="url(#field)"/>
<rect width="{W}" height="{H}" fill="url(#warm)"/>
<rect width="{W}" height="{H}" fill="url(#lift)"/>
{iso_lattice()}
<rect width="{W}" height="{H}" fill="url(#vignette)"/>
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
    svg_path = HERE / "channel-banner.svg"
    svg_path.write_text(build_svg(faces, load_logos(icons)), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path),
                    "-o", str(HERE / "channel-banner.png")], check=True)
    subprocess.run(["rsvg-convert", "-w", str(ICON_PX), "-h", str(ICON_PX), str(ICON_SVG),
                    "-o", str(HERE / "channel-icon.png")], check=True)
    print("built channel-banner.svg, channel-banner.png, channel-icon.png")


if __name__ == "__main__":
    main()
