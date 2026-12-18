#!/usr/bin/env bash
# Release the module distributions, one after the other (they share uv.lock, so never in parallel).
# The core is released by its own workflow step first.
#
#   .github/scripts/release.sh version [--noop] [--units a,b]
#                                        bump, tag and build every module that has releasable commits; --units limits it to
#                                        the named modules (e.g. mac2-driver,storage-plugin)
#   .github/scripts/release.sh publish            create the GitHub release of every module released by `version`
#
# Built distributions are copied to $RELEASE_DIST and the released module directories listed in $RELEASE_UNITS.
set -euo pipefail

root=$(cd "$(dirname "$0")/../.." && pwd)
dist=${RELEASE_DIST:-$root/release-dist}
units_file=${RELEASE_UNITS:-$root/release-units.txt}
semantic_release() { uv run --no-sync --project "$root" semantic-release "$@"; }

case "${1:-}" in
  version)
    shift
    noop=()
    only=""
    while [ $# -gt 0 ]; do
      case "$1" in
        --noop) noop=(--noop) ;;
        --units) only=",${2//[[:space:]]/},"; shift ;;
        *) echo "unknown option $1" >&2; exit 2 ;;
      esac
      shift
    done
    mkdir -p "$dist"
    : > "$units_file"
    for unit in $(python3 "$root/script/check_modules.py" --list | python3 -c 'import json, sys; print(*json.load(sys.stdin))'); do
      # drivers/mac2 -> mac2-driver, plugins/flutter_integration -> flutter-integration-plugin
      name=$(basename "$unit"); name="${name//_/-}-$(dirname "$unit" | sed 's/s$//')"
      if [ -n "$only" ] && [[ "$only" != *",$name,"* ]]; then continue; fi
      echo "::group::$name"
      # semantic-release resolves path_filters against the working directory
      (cd "$root/$unit" && semantic_release ${noop[@]+"${noop[@]}"} version)
      if [ -d "$root/$unit/dist" ]; then
        cp "$root/$unit"/dist/* "$dist"/
        echo "$unit" >> "$units_file"
      fi
      echo "::endgroup::"
    done
    ;;
  publish)
    shopt -s nullglob
    while read -r unit; do
      # the files of the module (wheel and sdist) are the assets of its GitHub release
      name=$(basename "$unit"); prefix="appium_python_client_${name}_$(dirname "$unit" | sed 's/s$//')"
      mkdir -p "$root/$unit/dist"
      cp "$dist"/"$prefix"-* "$dist"/"${prefix//_/-}"-* "$root/$unit/dist/" 2>/dev/null || true
      (cd "$root/$unit" && semantic_release publish)
    done < "$units_file"
    ;;
  *)
    echo "usage: $0 version [--noop] [--units a,b] | publish" >&2
    exit 2
    ;;
esac
