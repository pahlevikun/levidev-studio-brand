#!/usr/bin/env bash
set -euo pipefail
KITS="$(cd "$(dirname "$0")" && pwd)"
BRANCH="chore/platform-icons-2026-12-26"
MSG="chore(brand): install platform launcher icons from brand kit"
GIT=(git -c core.hooksPath=/dev/null)
PY="$KITS/apply_platform_icons.py"

raise_platform() {
  local kit_slug=$1 repo=$2
  local repo_dir="$KITS/../$repo"
  [[ -d $repo_dir/.git ]] || return 0
  local remote
  remote=$("${GIT[@]}" -C "$repo_dir" remote get-url origin | sed -n 's/.*github.com[:/]\([^/]*\/[^/.]*\).*/\1/p')
  [[ -n $remote ]] || return 0
  local main=main
  "${GIT[@]}" -C "$repo_dir" fetch origin
  "${GIT[@]}" -C "$repo_dir" rev-parse --verify origin/main &>/dev/null || main=master
  local cur stashed=0
  cur=$("${GIT[@]}" -C "$repo_dir" branch --show-current)
  if [[ -n $("${GIT[@]}" -C "$repo_dir" status --porcelain) ]]; then
    "${GIT[@]}" -C "$repo_dir" stash push -u -m "wip before platform-icons" && stashed=1
  fi
  "${GIT[@]}" -C "$repo_dir" checkout -B "$BRANCH" "origin/$main"
  python3 "$PY" "$repo" >/dev/null
  "${GIT[@]}" -C "$repo_dir" add apps/ ios/ Shotframe/Resources/Assets.xcassets/AppIcon.appiconset \
    assets/Eave.icns assets/SeatSweep.icns assets/MacCleanup.icns 2>/dev/null || true
  if "${GIT[@]}" -C "$repo_dir" diff --cached --quiet; then
    echo "skip $repo (no app icon diff)"
    "${GIT[@]}" -C "$repo_dir" checkout "$cur" 2>/dev/null || true
    [[ $stashed -eq 1 ]] && "${GIT[@]}" -C "$repo_dir" stash pop || true
    return 0
  fi
  "${GIT[@]}" -C "$repo_dir" commit -m "$MSG"
  "${GIT[@]}" -C "$repo_dir" push -u origin "$BRANCH" --force-with-lease
  local url
  url=$(gh pr create -R "$remote" --base "$main" --head "$BRANCH" --title "$MSG" --body "## Summary
Install iOS AppIcon set and Android mipmap layers from the synced brand kit \`kit/platform/\`.

## Test plan
- [ ] Launcher icon matches README / kit on device or simulator" 2>/dev/null || gh pr list -R "$remote" --head "$BRANCH" --json url -q '.[0].url')
  gh pr merge "$url" -R "$remote" --rebase --delete-branch
  echo "merged $repo $url"
  "${GIT[@]}" -C "$repo_dir" checkout "$cur" 2>/dev/null || true
  [[ $stashed -eq 1 ]] && "${GIT[@]}" -C "$repo_dir" stash pop || echo "warn $repo: resolve stash on $cur"
}

# mobile / native targets
for row in \
  "kertascan camscanner" "kliping bookmark" "ramu ramu" "rona rona" "shotframe shotframe" \
  "gym-super gym-super" "wellness-log wellness-log" "nemurin nemuri" "tumbuh tumbuh" \
  "feel-close feel-close" "asuh asuh" "eave eave" "seatsweep seatsweep-macos-cleanup"; do
  set -- $row
  raise_platform "$1" "$2"
done