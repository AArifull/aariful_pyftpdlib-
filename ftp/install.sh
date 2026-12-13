#!/usr/bin/env bash
# EagleEye FTP — one-command revive on any fresh Linux machine.
# Usage:  git clone https://github.com/AArifull/aariful.git && bash aariful/ftp/install.sh
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
echo "==> Installing pyftpdlib"
pip3 install --break-system-packages pyftpdlib >/dev/null 2>&1 || pip3 install pyftpdlib
chmod +x "$DIR"/ftp_run.sh "$DIR"/ftp_backup.sh
echo "==> Starting FTP server + auto-restart bot + backup bot"
nohup sh "$DIR/ftp_run.sh"    >/dev/null 2>&1 &
nohup sh "$DIR/ftp_backup.sh" >/dev/null 2>&1 &
sleep 2
echo "==> EagleEye FTP is LIVE"
echo "    Host 127.0.0.1  User aariful  Pass Aariful2026  Port 21  Storage /srv/ftp"
echo "    (change the password in ftp/ftp_server.py)"
