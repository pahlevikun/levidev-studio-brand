#!/usr/bin/env python3
"""Copy canonical Levidev-Brand-Kits assets into each product repository."""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

KITS = Path(__file__).resolve().parent
STUDIO = KITS.parent

# catalog id -> (kit folder under KITS, git repo folder, assets path inside repo)
TARGETS: list[tuple[str, str, str, str]] = [
    ("levistack", "levistack", "levistack", "assets"),
    ("applydiff", "applydiff", "applydiff", "assets"),
    ("mdz", "mdz", "mdz", "assets"),
    ("sorot", "sorot", "sorot", "assets"),
    ("logo-kit-svg", "logo-kit-svg", "logo-kit-svg", "assets"),
    ("polyglot-copywriter", "polyglot-copywriter", "polyglot-copywriter", "assets"),
    ("seatpack", "seatpack", "seatpack-chrome-backup", "assets"),
    ("seatsweep", "seatsweep", "seatsweep-macos-cleanup", "assets"),
    ("evidence-first-app-builder", "evidence-first-app-builder", "evidence-first-app-builder", "assets"),
    ("tabshelf", "stowly", "tabshelf", "assets"),
    ("proofmint", "proofmint", "proofmint", "assets"),
    ("kliping", "kliping", "bookmark", "design/brand/assets"),
    ("eave", "eave", "eave", "assets"),
    ("feel-close", "feel-close", "feel-close", "design/brand/assets"),
    ("gym-super", "gym-super", "gym-super", "design/brand/assets"),
    ("kertascan", "kertascan", "camscanner", "design/brand/assets"),
    ("nemurin", "nemurin", "nemuri", "assets"),
    ("ramu", "ramu", "ramu", "design/brand/assets"),
    ("rona", "rona", "rona", "design/brand/assets"),
    ("shotframe", "shotframe", "shotframe", "design/brand/assets"),
    ("tidepost", "tidepost", "tidepost", "assets"),
    ("wellness-log", "wellness-log", "wellness-log", "design/brand/assets"),
    ("lekuk", "lekuk", "lekuk", "assets"),
    ("tumbuh", "tumbuh", "tumbuh", "assets"),
    ("asuh", "asuh", "asuh", "assets"),
]

MAC_ICNS = {
    "eave": "assets/Eave.icns",
    "seatsweep-macos-cleanup": "assets/SeatSweep.icns",
    "macos-account-cleanup": "assets/MacCleanup.icns",
}

CHROME_ICON_DIRS = {
    "tabshelf": "assets",
    "seatpack-chrome-backup": "assets",
    "chrome-plugin-backup": "assets",
    "sorot": "assets",
}


def rewrite_paths(text: str, assets_prefix: str) -> str:
    if assets_prefix == "assets":
        return text
    return text.replace('src="assets/', f'src="{assets_prefix}/').replace(
        "srcset=\"assets/", f"srcset=\"{assets_prefix}/"
    )


def extract_readme_header(readme: str) -> str:
    lines = readme.splitlines()
    end = 0
    for i, line in enumerate(lines):
        if line.startswith("# ") and i > 0:
            end = i + 1
            if i + 1 < len(lines) and lines[i + 1].strip() == "":
                end = i + 2
            break
    if end == 0:
        return ""
    return "\n".join(lines[:end]).rstrip() + "\n"


def merge_readme(repo_readme: Path, kit_readme: Path, assets_prefix: str) -> bool:
    if not kit_readme.is_file():
        return False
    header = rewrite_paths(extract_readme_header(kit_readme.read_text(encoding="utf-8")), assets_prefix)
    if not header.strip():
        return False
    body = repo_readme.read_text(encoding="utf-8") if repo_readme.is_file() else ""
    rest = body
    old_header = extract_readme_header(body) if body else ""
    if old_header:
        rest = body[len(old_header) :].lstrip("\n")
    merged = header + ("\n" if rest else "") + rest
    if merged == body:
        return False
    repo_readme.write_text(merged, encoding="utf-8")
    return True


def copy_tree(src: Path, dst: Path) -> None:
    if not src.is_dir():
        return
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)


def sync_platform(repo: Path, kit_assets: Path, repo_name: str, kit_source_assets: Path) -> list[str]:
    actions: list[str] = []
    platform = kit_source_assets / "kit/platform"
    if not platform.is_dir():
        return actions

    icns_rel = MAC_ICNS.get(repo_name)
    if icns_rel:
        src = platform / "macos/AppIcon.icns"
        dst = repo / icns_rel
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            actions.append(f"macos:{icns_rel}")

    chrome_dir = CHROME_ICON_DIRS.get(repo_name)
    if chrome_dir:
        for size in (16, 32, 48, 128):
            src = platform / "chrome-web-store/icons" / f"icon-{size}.png"
            for name in (f"icon-{size}.png", f"icon.png" if size == 128 else None):
                if name and src.is_file():
                    dst = repo / chrome_dir / name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    actions.append(f"chrome:{chrome_dir}/{name}")
        for name, src in (
            ("icon.png", kit_source_assets / "icon.png"),
            ("icon-128.png", kit_source_assets / "icon-128.png"),
            ("icon-512.png", kit_source_assets / "icon-512.png"),
        ):
            if not src.is_file():
                continue
            dst = repo / chrome_dir / name
            if src.resolve() == dst.resolve():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            actions.append(f"chrome:{chrome_dir}/{name}")

    web = platform / "web"
    public = repo / "public"
    if web.is_dir() and public.is_dir():
        for name in (
            "favicon.ico",
            "favicon.svg",
            "favicon-16x16.png",
            "favicon-32x32.png",
            "icon-192.png",
            "icon-512.png",
            "site.webmanifest",
        ):
            src = web / name
            if src.is_file():
                shutil.copy2(src, public / name)
                actions.append(f"web:public/{name}")

    skip_parts = ("/node_modules/", "/.build/", "/build/", "/SourcePackages/", "/vendor/", "/.git/")
    for appicon in sorted(repo.glob("**/AppIcon.appiconset")):
        path = str(appicon)
        if any(part in path for part in skip_parts):
            continue
        if "apps/ios/" not in path and "apps/android/" not in path and "Sorot/" not in path and "design/" not in path:
            continue
        src_set = platform / "ios/AppIcon.appiconset"
        if not src_set.is_dir():
            break
        for f in src_set.iterdir():
            if not f.is_file():
                continue
            dst_file = appicon / f.name
            if f.resolve() == dst_file.resolve():
                continue
            shutil.copy2(f, dst_file)
        actions.append(f"ios:{appicon.relative_to(repo)}")
        break

    res = repo / "apps/android/app/src/main/res"
    if res.is_dir():
        for folder in (platform / "android").glob("mipmap-*"):
            if folder.is_dir():
                dest = res / folder.name
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(folder, dest)
                actions.append(f"android:{folder.name}")
        for xml_name in ("adaptive-icon.xml",):
            src = platform / "android" / xml_name
            if src.is_file():
                dest = res / "mipmap-anydpi-v26/ic_launcher.xml"
                if dest.parent.is_dir():
                    shutil.copy2(src, dest)
                    actions.append("android:ic_launcher.xml")

    return actions


def sync_one(cat_id: str, kit_slug: str, repo_slug: str, assets_rel: str, dry_run: bool) -> dict:
    kit_root = KITS / kit_slug
    repo = STUDIO / repo_slug
    result = {"id": cat_id, "repo": repo_slug, "status": "skip", "notes": []}
    if not kit_root.is_dir():
        result["notes"].append("missing kit")
        return result
    if not (repo / ".git").is_dir():
        result["notes"].append("not a git repo")
        return result
    kit_assets = kit_root / "assets"
    dest_assets = repo / assets_rel
    if dry_run:
        result["status"] = "dry"
        result["notes"].append(f"would copy -> {dest_assets}")
        return result

    copy_tree(kit_assets, dest_assets)
    readme_changed = merge_readme(repo / "README.md", kit_root / "README.md", assets_rel)
    platform = sync_platform(repo, dest_assets, repo_slug, kit_assets)
    result["status"] = "ok"
    if readme_changed:
        result["notes"].append("readme")
    result["notes"].extend(platform)
    return result


def sync_levidev_studio(dry_run: bool) -> list[str]:
    kit = KITS / "levidev" / "assets"
    site = STUDIO / "levidevstudio"
    notes: list[str] = []
    if not site.is_dir():
        return ["levidevstudio missing"]
    mapping = {
        "icon-only-light.svg": kit / "themes/light/icon.svg",
        "icon-only-dark.svg": kit / "themes/dark/icon.svg",
        "full-icon-light.svg": kit / "themes/light/logo.svg",
        "full-icon-dark.svg": kit / "themes/dark/logo.svg",
        "wordmark-light.svg": kit / "kit/wordmark.svg",
        "wordmark-dark.svg": kit / "kit/wordmark.svg",
    }
    brand = site / "public/brand"
    if dry_run:
        return [f"would update {brand}"]
    brand.mkdir(parents=True, exist_ok=True)
    for name, src in mapping.items():
        if src.is_file():
            shutil.copy2(src, brand / name)
            notes.append(f"brand:{name}")
    web = kit / "kit/platform/web"
    public = site / "public"
    if web.is_dir():
        for name in (
            "favicon.ico",
            "favicon.svg",
            "favicon-16x16.png",
            "favicon-32x32.png",
            "apple-touch-icon.png",
        ):
            src = web / name if (web / name).is_file() else kit / "kit/platform/ios/apple-touch-icon.png"
            if name == "apple-touch-icon.png":
                src = kit / "kit/platform/ios/apple-touch-icon.png"
            if src.is_file():
                shutil.copy2(src, public / name.replace("apple-touch-icon", "apple-touch-icon"))
                notes.append(f"public:{name}")
    appicon = public / "apple-touch-icon.png"
    touch = kit / "kit/platform/ios/apple-touch-icon.png"
    if touch.is_file():
        shutil.copy2(touch, appicon)
    return notes


def sync_levidev_gbp(dry_run: bool) -> list[str]:
    gbp = STUDIO / "levidev-gbp"
    kit = KITS / "levidev"
    if not gbp.is_dir() or not (gbp / ".git").is_dir():
        return ["levidev-gbp skip"]
    if dry_run:
        return ["would sync levidev-gbp/assets from levidev kit"]
    copy_tree(kit / "assets", gbp / "assets")
    merge_readme(gbp / "README.md", kit / "README.md", "assets")
    return ["levidev-gbp assets"]


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    results = [sync_one(*row, dry_run) for row in TARGETS]
    extra = sync_levidev_studio(dry_run)
    extra += sync_levidev_gbp(dry_run)
    for row in results:
        print(json.dumps(row, ensure_ascii=False))
    for note in extra:
        print(json.dumps({"id": "levidevstudio", "status": "ok", "notes": [note]}, ensure_ascii=False))
    failed = [r for r in results if r["notes"] and r["status"] == "skip"]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())