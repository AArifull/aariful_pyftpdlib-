#!/bin/sh
# EagleEye local backup bot: mirror /srv/ftp -> /root/ftp-backup every 5 min.
mkdir -p /root/ftp-backup
while true; do
  cp -a /srv/ftp/. /root/ftp-backup/ 2>/dev/null
  echo "[backup] synced $(date)" >> /root/ftp-backup.log
  sleep 300
done
