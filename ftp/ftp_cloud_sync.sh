#!/bin/sh
# EagleEye cloud sync bot (template).
# 1) Install real rclone:  curl https://rclone.org/install.sh | sudo bash
# 2) Configure a remote:   rclone config   (name it e.g. "cloud" -> Google Drive/Dropbox/etc.)
# 3) Run this script; it syncs /srv/ftp to cloud:ftp-backup every 10 min.
REMOTE="cloud:ftp-backup"
while true; do
  rclone sync /srv/ftp "$REMOTE" --log-file=/root/ftp-cloud.log 2>&1
  echo "[cloud] synced $(date)" >> /root/ftp-cloud.log
  sleep 600
done
