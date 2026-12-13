#!/usr/bin/env bash
# Aariful — send an email notification (report, backup link, alert).
# Uses msmtp if available, else `mail`. Configure via .env + config/msmtprc.
#
# Usage:
#   ./scripts/notify.sh "Subject line" [body-file]
#   echo "message" | ./scripts/notify.sh "Subject"
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }

NOTIFY_EMAIL="${NOTIFY_EMAIL:-}"
SUBJECT="${1:-Aariful notification}"
BODY_FILE="${2:-}"

if [ -z "$NOTIFY_EMAIL" ]; then
  echo "notify: NOTIFY_EMAIL not set in .env — skipping email."
  exit 0
fi

# Collect the body: from file, or from stdin.
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT
if [ -n "$BODY_FILE" ] && [ -f "$BODY_FILE" ]; then
  cat "$BODY_FILE" > "$TMP"
elif [ ! -t 0 ]; then
  cat > "$TMP"
else
  echo "(no body)" > "$TMP"
fi

send_msmtp() {
  { printf 'To: %s\nSubject: %s\nFrom: %s\n\n' \
      "$NOTIFY_EMAIL" "$SUBJECT" "${MAIL_FROM:-aariful@localhost}";
    cat "$TMP"; } \
  | msmtp --file=config/msmtprc "$NOTIFY_EMAIL"
}

if command -v msmtp >/dev/null 2>&1 && [ -f config/msmtprc ]; then
  send_msmtp && echo "notify: emailed '$SUBJECT' to $NOTIFY_EMAIL"
elif command -v mail >/dev/null 2>&1; then
  mail -s "$SUBJECT" "$NOTIFY_EMAIL" < "$TMP" \
    && echo "notify: emailed '$SUBJECT' via mail(1)"
else
  echo "notify: no msmtp/mail available — install one (see config/msmtprc.example)."
  exit 0
fi
