#!/usr/bin/env python3
"""Copy assets/kit/platform (or design/brand/.../platform) into native app icon paths."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

KITS = Path(__file__).resolve().parent
STUDIO = KITS.parent

text = (KITS / "sync_to_repos.py").read_text()
TARGETS = re.findall(r'\(\"([^\"]+)\", \"([^\"]+)\", \"([^\"]+)\", \"([^\"]+)\"\)', text)

SKIP_PARTS = ("/node_modules/", "/.build/", "/build/", "/SourcePackages/", "/vendor/", "/.git/")


def platform_dir(repo: Path, assets_rel: str) -> Path | None:
    base = repo / assets_rel / "kit/platform"
    return base if base.is_dir() else None


def copy_ios(repo: Path, platform: Path) -> list[str]:
    actions: list[str] = []
    src_set = platform / "ios/AppIcon.appiconset"
    if not src_set.is_dir():
        return actions
    candidates = []
    for appicon in repo.glob("**/AppIcon.appiconset"):
        p = str(appicon)
        if any(s in p for s in SKIP_PARTS):
            continue
        if (
            "kit/platform" in p
            or "/options/" in p
            or "/themes/" in p
            or "/design/brand/assets/kit/" in p
        ):
            continue
        if "/apps/ios/" in p or "/apps/watch" in p:
            candidates.append(appicon)
        if (
            "/Resources/Assets.xcassets/AppIcon.appiconset" in p
            and "/ios/" in p
            and repo.name != "shotframe"
        ):
            candidates.append(appicon)
    for appicon in sorted(candidates):
        if "kit/platform" in str(appicon):
            continue
        for f in src_set.iterdir():
            if f.is_file():
                shutil.copy2(f, appicon / f.name)
        actions.append(str(appicon.relative_to(repo)))
    return actions


def copy_android(repo: Path, platform: Path) -> list[str]:
    actions: list[str] = []
    android = platform / "android"
    if not android.is_dir():
        return actions
    for res in repo.glob("apps/android/**/src/main/res"):
        if any(s in str(res) for s in SKIP_PARTS):
            continue
        for folder in android.glob("mipmap-*"):
            if not folder.is_dir():
                continue
            dest = res / folder.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(folder, dest)
            actions.append(str(dest.relative_to(repo)))
        src_xml = android / "adaptive-icon.xml"
        anydpi = res / "mipmap-anydpi-v26"
        if src_xml.is_file() and anydpi.is_dir():
            shutil.copy2(src_xml, anydpi / "ic_launcher.xml")
            actions.append(str((anydpi / "ic_launcher.xml").relative_to(repo)))
    return actions


def copy_macos_icns(repo: Path, platform: Path, mapping: dict[str, str]) -> list[str]:
    actions: list[str] = []
    name = repo.name
    rel = mapping.get(name)
    src = platform / "macos/AppIcon.icns"
    if rel and src.is_file():
        dest = repo / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        actions.append(rel)
    return actions


MAC_ICNS = {
    "eave": "assets/Eave.icns",
    "seatsweep-macos-cleanup": "assets/SeatSweep.icns",
    "macos-account-cleanup": "assets/MacCleanup.icns",
}

SHOTFRAME_ICON_MAP = {
    "icon-1024.png": "ios-1024.png",
    "icon-16@1x.png": "mac-16@1x.png",
    "icon-16@2x.png": "mac-16@2x.png",
    "icon-32@1x.png": "mac-32@1x.png",
    "icon-32@2x.png": "mac-32@2x.png",
    "icon-128@1x.png": "mac-128@1x.png",
    "icon-128@2x.png": "mac-128@2x.png",
    "icon-256@1x.png": "mac-256@1x.png",
    "icon-256@2x.png": "mac-256@2x.png",
    "icon-512@1x.png": "mac-512@1x.png",
    "icon-512@2x.png": "mac-512@2x.png",
}


def copy_shotframe_universal(repo: Path, platform: Path) -> list[str]:
    actions: list[str] = []
    dest = repo / "Shotframe/Resources/Assets.xcassets/AppIcon.appiconset"
    if not dest.is_dir():
        return actions
    ios_set = platform / "ios/AppIcon.appiconset"
    mac_set = platform / "macos/AppIcon.appiconset"
    for src_name, dest_name in SHOTFRAME_ICON_MAP.items():
        src = ios_set / src_name if src_name == "icon-1024.png" else mac_set / src_name
        if not src.is_file():
            continue
        shutil.copy2(src, dest / dest_name)
        actions.append(str((dest / dest_name).relative_to(repo)))
    return actions


def copy_feel_close_ios(repo: Path, platform: Path) -> list[str]:
    actions: list[str] = []
    dest = repo / "ios/FeelClose/Resources/Assets.xcassets/AppIcon.appiconset"
    src_icon = platform / "ios/AppIcon.appiconset/icon-1024.png"
    if not dest.is_dir() or not src_icon.is_file():
        return actions
    for name in ("icon-1024.png", "icon-1024-dark.png", "icon-1024-tinted.png"):
        shutil.copy2(src_icon, dest / name)
        actions.append(str((dest / name).relative_to(repo)))
    return actions


def apply_repo(cat: str, kit_slug: str, repo_slug: str, assets_rel: str) -> dict:
    repo = STUDIO / repo_slug
    out = {"repo": repo_slug, "ios": [], "android": [], "macos": []}
    platform = platform_dir(repo, assets_rel)
    if not platform:
        out["error"] = "no platform kit"
        return out
    if repo_slug == "shotframe":
        out["ios"] = copy_shotframe_universal(repo, platform)
    elif repo_slug == "feel-close":
        out["ios"] = copy_feel_close_ios(repo, platform)
    else:
        out["ios"] = copy_ios(repo, platform)
    out["android"] = copy_android(repo, platform)
    out["macos"] = copy_macos_icns(repo, platform, MAC_ICNS)
    return out


def main() -> int:
    only = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
    results = []
    for row in TARGETS:
        if only and row[2] != only and row[0] != only:
            continue
        results.append(apply_repo(*row))
    for r in results:
        if any(r.get(k) for k in ("ios", "android", "macos")):
            print(json.dumps(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())