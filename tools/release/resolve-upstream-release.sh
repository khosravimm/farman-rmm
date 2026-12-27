#!/usr/bin/env bash
# Resolve the official stable release, never the upstream development tip.
set -euo pipefail
repo=Max-Zit/rmmzit
url=https://github.com/Max-Zit/rmmzit.git
tag=$(gh api "repos/$repo/releases/latest" --jq 'select(.draft == false and .prerelease == false) | .tag_name')
[[ "$tag" =~ ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] || { echo "Invalid stable upstream tag: $tag" >&2; exit 1; }
git fetch --no-tags "$url" "refs/tags/$tag" >&2
release=$(git rev-parse 'FETCH_HEAD^{commit}')
git fetch --no-tags "$url" +refs/heads/main:refs/remotes/farman-upstream/main >&2
git merge-base --is-ancestor "$release" refs/remotes/farman-upstream/main || { echo "Stable release is not an ancestor of upstream main" >&2; exit 1; }
printf '%s %s\n' "$tag" "$release"
