#!/bin/sh
# EagleEye FTP supervisor bot: keeps the server running, restarts if it dies.
while true; do
  python3 "$(dirname "$0")/ftp_server.py" >> /root/ftp.log 2>&1
  echo "[supervisor] exited $(date), restarting in 3s" >> /root/ftp.log
  sleep 3
done
