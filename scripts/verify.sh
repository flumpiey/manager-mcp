#!/usr/bin/env bash
# scripts/verify.sh: the one check list for hooks and CI.
set -euo pipefail
cd "$(dirname "$0")/.."
run() { uv run --extra dev "$@"; }
case "${1:-}" in
  # Format is staged-only: older files are not yet ruff-formatted.
  fast) shift; : "${1:?fast needs file paths}"; run ruff format "$@"; run ruff check "$@" ;;
  test) run pytest ;;
  push | ci) run ruff check src tests; run pytest ;;
  *) echo "usage: $0 fast <files...> | test | push | ci" >&2; exit 2 ;;
esac
