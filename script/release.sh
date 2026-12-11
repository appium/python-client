#!/usr/bin/env bash
# Release the module distributions, one after the other (they share uv.lock, so never in parallel).
# The core is released by its own workflow step first.
#
#   script/release.sh version [--noop]   bump, tag and build every module that has releasable commits
#   script/release.sh publish            create the GitHub release of every module released by `version`
#
# Built distributions are copied to $RELEASE_DIST and the released module directories listed in $RELEASE_UNITS.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
dist=${RELEASE_DIST:-$root/release-dist}
units_file=${RELEASE_UNITS:-$root/release-units.txt}
semantic_release() { uv run --no-sync --project "$root" semantic-release "$@"; }

case "${1:-}" in
  version)
    shift
    mkdir -p "$dist"
    : > "$units_file"
    for unit in $(python3 "$root/script/check_modules.py" --list | python3 -c 'import json, sys; print(*json.load(sys.stdin))'); do
      echo "::group::$unit"
      # semantic-release resolves path_filters against the working directory
      (cd "$root/$unit" && semantic_release "$@" version)
      if [ -d "$root/$unit/dist" ]; then
        cp "$root/$unit"/dist/* "$dist"/
        echo "$unit" >> "$units_file"
      fi
      echo "::endgroup::"
    done
    ;;
  publish)
    while read -r unit; do
      (cd "$root/$unit" && semantic_release publish)
    done < "$units_file"
    ;;
  *)
    echo "usage: $0 version [--noop] | publish" >&2
    exit 2
    ;;
esac
