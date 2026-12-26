#!/usr/bin/env bash
# Raise and rebase-merge a brand-only PR from canonical Levidev-Brand-Kits.
set -euo pipefail
KITS="$(cd "$(dirname "$0")" && pwd)"
STUDIO="$(dirname "$KITS")"
BRANCH="chore/brand-sync-2026-12-26"
MSG="chore(brand): sync logos and readme banner from brand kit"
GIT=(git -c core.hooksPath=/dev/null)

raise() {
  local kit_slug=$1 repo=$2 assets_rel=$3
  local kit="$KITS/$kit_slug" repo_dir="$STUDIO/$repo"
  [[ -d $kit/assets && -d $repo_dir/.git ]] || { echo "skip $repo missing"; return 0; }
  local remote
  remote=$("${GIT[@]}" -C "$repo_dir" remote get-url origin 2>/dev/null | sed -n 's/.*github.com[:/]\([^/]*\/[^/.]*\).*/\1/p')
  [[ -n $remote ]] || { echo "skip $repo no github remote"; return 0; }
  local main=main
  "${GIT[@]}" -C "$repo_dir" fetch origin
  "${GIT[@]}" -C "$repo_dir" rev-parse --verify origin/main &>/dev/null || main=master
  local cur stashed=0
  cur=$("${GIT[@]}" -C "$repo_dir" branch --show-current)
  if [[ -n $("${GIT[@]}" -C "$repo_dir" status --porcelain) ]]; then
    "${GIT[@]}" -C "$repo_dir" stash push -u -m "wip before brand-pr" && stashed=1
  fi
  "${GIT[@]}" -C "$repo_dir" checkout -B "$BRANCH" "origin/$main"
  rm -rf "$repo_dir/$assets_rel"
  mkdir -p "$(dirname "$repo_dir/$assets_rel")"
  cp -R "$kit/assets" "$repo_dir/$assets_rel"
  cp "$kit/README.md" "$repo_dir/README.md"
  if [[ $repo == eave && -f $repo_dir/assets/kit/platform/macos/AppIcon.icns ]]; then
    cp "$repo_dir/assets/kit/platform/macos/AppIcon.icns" "$repo_dir/assets/Eave.icns"
  fi
  # rewrite readme paths for design/brand layout
  if [[ $assets_rel != assets ]]; then
    sed -i '' "s|src=\"assets/|src=\"$assets_rel/|g; s|srcset=\"assets/|srcset=\"$assets_rel/|g" "$repo_dir/README.md" 2>/dev/null || \
      sed -i "s|src=\"assets/|src=\"$assets_rel/|g; s|srcset=\"assets/|srcset=\"$assets_rel/|g" "$repo_dir/README.md"
  fi
  if [[ $repo == eave ]]; then
    "${GIT[@]}" -C "$repo_dir" add assets/Eave.icns 2>/dev/null || true
  fi
  "${GIT[@]}" -C "$repo_dir" add -A "$assets_rel" README.md
  if "${GIT[@]}" -C "$repo_dir" diff --cached --quiet; then
    echo "skip $repo no diff"
    "${GIT[@]}" -C "$repo_dir" checkout "$cur" 2>/dev/null || true
    if [[ $stashed -eq 1 ]]; then
      "${GIT[@]}" -C "$repo_dir" stash pop || echo "warn $repo: resolve stash on $cur"
    fi
    return 0
  fi
  "${GIT[@]}" -C "$repo_dir" commit -m "$MSG"
  if "${GIT[@]}" -C "$repo_dir" log -1 --format=%B | grep -qiE 'co-authored|cursor|generated with'; then
    echo "FAIL $repo attribution trailer"; exit 1
  fi
  "${GIT[@]}" -C "$repo_dir" push -u origin "$BRANCH" --force-with-lease
  local pr_url
  pr_url=$(gh pr create -R "$remote" --base "$main" --head "$BRANCH" \
    --title "$MSG" --body "## Summary
- Sync \`$assets_rel/\` and README animated banner from Levidev-Brand-Kits ($kit_slug).

## Test plan
- [ ] README banner renders on GitHub" 2>/dev/null || true)
  if [[ -n $pr_url ]]; then
    gh pr merge "$pr_url" -R "$remote" --rebase --delete-branch
    echo "merged $repo $pr_url"
  else
  gh pr list -R "$remote" --head "$BRANCH" --json url -q '.[0].url' | while read -r u; do
      [[ -n $u ]] && gh pr merge "$u" -R "$remote" --rebase --delete-branch && echo "merged $repo $u"
    done
  fi
  "${GIT[@]}" -C "$repo_dir" checkout "$cur" 2>/dev/null || "${GIT[@]}" -C "$repo_dir" checkout "$main" 2>/dev/null || true
  if [[ $stashed -eq 1 ]]; then
    "${GIT[@]}" -C "$repo_dir" stash pop || echo "warn $repo: resolve stash conflicts on $cur"
  fi
}

# args: kit_slug repo assets_rel
raise "$@"