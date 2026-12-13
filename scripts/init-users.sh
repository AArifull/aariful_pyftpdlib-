#!/usr/bin/env bash
# Aariful — provision Filebrowser users with scoped, role-based access.
#
# Creates two access tiers inside the web UI:
#   - admin  : full read/write over everything           (your private area)
#   - guest  : read-only, locked to /open-access only     (open-access area)
#
# All access requires a login — there is no anonymous/public access.
#
# Usage:
#   ADMIN_PASS=... GUEST_PASS=... ./scripts/init-users.sh
# Run it once after `docker compose up -d`.
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }
DATA_DIR="${DATA_DIR:-./data}"

ADMIN_USER="${ADMIN_USER:-admin}"
ADMIN_PASS="${ADMIN_PASS:-}"
GUEST_USER="${GUEST_USER:-guest}"
GUEST_PASS="${GUEST_PASS:-}"

if [ -z "$ADMIN_PASS" ] || [ -z "$GUEST_PASS" ]; then
  echo "ERROR: set ADMIN_PASS and GUEST_PASS, e.g.:"
  echo "  ADMIN_PASS='...' GUEST_PASS='...' ./scripts/init-users.sh"
  exit 1
fi

if docker compose version >/dev/null 2>&1; then COMPOSE="docker compose"; else COMPOSE="docker-compose"; fi
FB="$COMPOSE exec -T filebrowser filebrowser -d /database/filebrowser.db"

# --- Ensure the two folders exist --------------------------------
mkdir -p "$DATA_DIR/private" "$DATA_DIR/open-access"

# --- Delete the insecure default admin/admin if present ----------
$FB users rm admin 2>/dev/null || true

# --- Admin: full access, scope = whole /srv ----------------------
echo "==> Creating admin user '$ADMIN_USER' (full access)"
$FB users add "$ADMIN_USER" "$ADMIN_PASS" --perm.admin=true --scope=/ 2>/dev/null \
  || $FB users update "$ADMIN_USER" --password "$ADMIN_PASS" --perm.admin=true --scope=/

# --- Guest: read-only, scope = /open-access only -----------------
echo "==> Creating guest user '$GUEST_USER' (read-only, open-access only)"
$FB users add "$GUEST_USER" "$GUEST_PASS" \
  --scope=/open-access \
  --perm.admin=false --perm.create=false --perm.delete=false \
  --perm.modify=false --perm.rename=false --perm.share=false \
  --perm.download=true 2>/dev/null \
  || $FB users update "$GUEST_USER" --password "$GUEST_PASS" \
       --scope=/open-access --perm.admin=false --perm.create=false \
       --perm.delete=false --perm.modify=false --perm.rename=false \
       --perm.share=false --perm.download=true

echo "==> Users ready."
echo "    admin  -> full access (your private files under /private)"
echo "    guest  -> read-only, limited to /open-access"
echo "    Public signup stays disabled (config/filebrowser.json: signup=false)."
