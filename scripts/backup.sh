#!/usr/bin/env bash
# Aariful — backup data to a local archive and (optionally) a cloud remote.
# Uses rclone if RCLONE_REMOTE is set; otherwise keeps local tar.gz archives.
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }

DATA_DIR="${DATA_DIR:-./data}"
BACKUP_KEEP_DAYS="${BACKUP_KEEP_DAYS:-30}"
RCLONE_REMOTE="${RCLONE_REMOTE:-}"
LOCAL_BK="./backups"
TS="$(date '+%Y-%m-%d_%H-%M-%S')"
ARCHIVE="$LOCAL_BK/aariful_${TS}.tar.gz"

mkdir -p "$LOCAL_BK"

echo "==> Creating archive: $ARCHIVE"
tar -czf "$ARCHIVE" -C "$(dirname "$DATA_DIR")" "$(basename "$DATA_DIR")"
echo "    size: $(du -sh "$ARCHIVE" | cut -f1)"

# --- Optional: push to cloud via rclone --------------------------
if [ -n "$RCLONE_REMOTE" ]; then
  if command -v rclone >/dev/null 2>&1; then
    echo "==> Uploading to $RCLONE_REMOTE"
    rclone copy "$ARCHIVE" "$RCLONE_REMOTE" --progress
    echo "    uploaded."
  else
    echo "    !! rclone not installed; skipping cloud upload. See SECURITY.md."
  fi
fi

# --- Retention: delete local archives older than KEEP_DAYS -------
echo "==> Pruning local archives older than ${BACKUP_KEEP_DAYS} days"
find "$LOCAL_BK" -name 'aariful_*.tar.gz' -type f -mtime +"$BACKUP_KEEP_DAYS" -print -delete || true

# Write a backup index entry (what was backed up, where, size) and link it.
INDEX="${DATA_DIR}/backups-index/index.log"
mkdir -p "$(dirname "$INDEX")"
ENTRY="$(date '+%Y-%m-%d %H:%M:%S') | $ARCHIVE | $(du -h "$ARCHIVE" | cut -f1) | remote=${RCLONE_REMOTE:-none}"
echo "$ENTRY" >> "$INDEX"

# Optionally email a backup confirmation with the index (no-op if unset).
if [ -x ./scripts/notify.sh ] && [ -n "${NOTIFY_EMAIL:-}" ]; then
  printf 'Backup complete.\n\n%s\n\nRecent backups:\n%s\n' \
    "$ENTRY" "$(tail -n 10 "$INDEX")" \
    | ./scripts/notify.sh "Aariful backup — $(date '+%Y-%m-%d')" || true
fi

echo "==> Backup complete."
