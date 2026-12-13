#!/usr/bin/env bash
# Aariful Blue-Team lab — generate SAFE, simulated attack logs.
#
# Writes realistic-looking (but fake) suspicious log lines into
# lab/blue-team/logs/{auth.log,web.log}. Promtail ships them to Loki, and
# you practise DETECTING them in Grafana. No real systems are touched.
#
# All source IPs use RFC 5737 documentation ranges (203.0.113.0/24,
# 192.0.2.0/24) — reserved for examples, never routed on the internet.
set -euo pipefail

cd "$(dirname "$0")/.."
LOGDIR="./logs"
mkdir -p "$LOGDIR"
AUTH="$LOGDIR/auth.log"
WEB="$LOGDIR/web.log"

ts() { date '+%b %d %H:%M:%S'; }
tsweb() { date '+%d/%b/%Y:%H:%M:%S %z'; }
host="labhost"

echo "==> Writing simulated events to $LOGDIR/ (Ctrl-C to stop)"

# 1) SSH brute force from one IP (should trigger a 'many failures' rule)
brute_ip="203.0.113.10"
for u in root admin test oracle postgres backup; do
  echo "$(ts) $host sshd[$RANDOM]: Failed password for invalid user $u from $brute_ip port $((20000+RANDOM%40000)) ssh2" >> "$AUTH"
done
echo "$(ts) $host sshd[$RANDOM]: Accepted password for deploy from 192.0.2.50 port 51022 ssh2" >> "$AUTH"

# 2) Web attacks (SQLi, path traversal, scanner user-agents)
echo "192.0.2.5 - - [$(tsweb)] \"GET /product?id=1'+OR+'1'='1 HTTP/1.1\" 200 1324 \"-\" \"Mozilla/5.0\"" >> "$WEB"
echo "192.0.2.5 - - [$(tsweb)] \"GET /search?q=1+UNION+SELECT+username,password+FROM+users HTTP/1.1\" 500 88 \"-\" \"Mozilla/5.0\"" >> "$WEB"
echo "203.0.113.22 - - [$(tsweb)] \"GET /../../../../etc/passwd HTTP/1.1\" 404 0 \"-\" \"curl/8.0\"" >> "$WEB"
echo "203.0.113.99 - - [$(tsweb)] \"GET / HTTP/1.1\" 200 512 \"-\" \"Nikto/2.5\"" >> "$WEB"
echo "203.0.113.99 - - [$(tsweb)] \"GET /admin HTTP/1.1\" 403 0 \"-\" \"sqlmap/1.8\"" >> "$WEB"

# 3) Normal background traffic (so detections must separate signal from noise)
echo "198.51.100.7 - - [$(tsweb)] \"GET /index.html HTTP/1.1\" 200 2048 \"-\" \"Mozilla/5.0\"" >> "$WEB"
echo "$(ts) $host sshd[$RANDOM]: Accepted publickey for deploy from 198.51.100.7 port 50111 ssh2" >> "$AUTH"

echo "==> Done. View/alert in Grafana (http://localhost:3001). Re-run to add more."
echo "    Tip: watch -n5 ./scripts/simulate-attacks.sh   # steady stream"
