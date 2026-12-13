#!/usr/bin/env bash
# Aariful — fetch books/papers from LEGAL open-access sources into the
# knowledge base. Public-domain and open-access only.
#
# Usage:
#   ./scripts/fetch-openaccess.sh gutenberg <book_id> [book_id ...]
#   ./scripts/fetch-openaccess.sh arxiv <arxiv_id> [arxiv_id ...]
#   ./scripts/fetch-openaccess.sh gutenberg-top   # a few classic public-domain IDs
#
# Rate-limited and polite. Respects each source's terms of use.
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }
DATA_DIR="${DATA_DIR:-./data}"

KB="$DATA_DIR/knowledge-base"
GUT_DIR="$KB/gutenberg"
ARX_DIR="$KB/arxiv"
SLEEP=2   # seconds between requests — be polite

usage() { sed -n '2,12p' "$0"; exit 1; }

dl() { # url  outfile
  local url="$1" out="$2"
  if [ -f "$out" ]; then echo "    skip (exists): $out"; return; fi
  echo "    GET $url"
  curl -fsSL --retry 3 -A "aariful-personal-kb/1.0" "$url" -o "$out" \
    && echo "    saved: $out ($(du -h "$out" | cut -f1))" \
    || { echo "    FAILED: $url"; rm -f "$out"; }
  sleep "$SLEEP"
}

cmd="${1:-}"; shift || true

case "$cmd" in
  gutenberg)
    mkdir -p "$GUT_DIR"
    [ "$#" -gt 0 ] || usage
    for id in "$@"; do
      # Project Gutenberg: public domain. Prefer EPUB, fall back to text.
      dl "https://www.gutenberg.org/ebooks/${id}.epub.noimages" "$GUT_DIR/pg${id}.epub"
      [ -f "$GUT_DIR/pg${id}.epub" ] || dl "https://www.gutenberg.org/files/${id}/${id}-0.txt" "$GUT_DIR/pg${id}.txt"
    done
    ;;
  gutenberg-top)
    # A handful of classic public-domain titles to seed the library.
    set -- 1342 84 2701 1661 98 74 11 1952 345 2542
    mkdir -p "$GUT_DIR"
    for id in "$@"; do
      dl "https://www.gutenberg.org/ebooks/${id}.epub.noimages" "$GUT_DIR/pg${id}.epub"
    done
    ;;
  arxiv)
    mkdir -p "$ARX_DIR"
    [ "$#" -gt 0 ] || usage
    for id in "$@"; do
      # arXiv papers are open-access. id form: 2301.00001
      safe="${id//\//_}"
      dl "https://arxiv.org/pdf/${id}.pdf" "$ARX_DIR/${safe}.pdf"
    done
    ;;
  *)
    usage
    ;;
esac

echo "==> Done. Library now holds $(find "$KB" -type f 2>/dev/null | wc -l) files."
