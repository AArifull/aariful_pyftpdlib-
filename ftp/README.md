# EagleEye FTP — সবসময় জীবন্ত রাখুন (GitHub-backed revive)

মেশিন প্রতিদিন নতুন করলেও বা SSD ছোট হলেও সমস্যা নেই — স্ক্রিপ্টগুলো এই রিপোতে
আছে, তাই **এক কমান্ডে** FTP সার্ভার ফিরিয়ে আনা যায়। SSD-তে কিছু জমে থাকে না।

## 🔁 নতুন মেশিনে সার্ভার ফিরিয়ে আনুন (এক কমান্ড)
```bash
git clone https://github.com/AArifull/aariful.git && bash aariful/ftp/install.sh
```
→ pyftpdlib ইনস্টল হবে, সার্ভার + অটো-রিস্টার্ট বট + ব্যাকআপ বট চালু হবে।

## 🔑 অ্যাক্সেস
```
Host: 127.0.0.1  (একই মেশিন) / মেশিনের IP (একই নেটওয়ার্ক)
User: aariful    Pass: Aariful2026   Port: 21   Storage: /srv/ftp
```
> ⚠️ `ftp_server.py`-তে পাসওয়ার্ড বদলে নিন।

## 📂 ফাইলগুলো
| ফাইল | কাজ |
|------|-----|
| `install.sh` | এক-কমান্ড রিভাইভ (ইনস্টল + চালু) |
| `ftp_server.py` | FTP সার্ভার (pyftpdlib) |
| `ftp_run.sh` | অটো-রিস্টার্ট বট (মরলে আবার চালু) |
| `ftp_backup.sh` | লোকাল ব্যাকআপ বট (`/srv/ftp → /root/ftp-backup`) |
| `ftp_cloud_sync.sh` | ক্লাউড-সিঙ্ক টেমপ্লেট (rclone) |

## ☁️ ডেটাও ক্লাউডে রাখতে (SSD বাঁচাতে)
`ftp_cloud_sync.sh` খুলুন → real rclone ইনস্টল → `rclone config` দিয়ে আপনার
Google Drive/Dropbox যোগ করুন → স্ক্রিপ্ট চালান। তখন `/srv/ftp` স্বয়ংক্রিয়ভাবে
ক্লাউডে যাবে, SSD-তে বড় ফাইল জমবে না।

## ♻️ রিবুটেও চালু রাখতে
```bash
(crontab -l 2>/dev/null; echo "@reboot bash /path/to/aariful/ftp/install.sh") | crontab -
```

---
> স্ক্রিপ্ট GitHub-এ = চিরস্থায়ী ব্যাকআপ। মেশিন মুছে গেলেও `git clone` করলেই
> সার্ভার ফিরে আসে। ইন্টারনেট থেকে ঢুকতে: পোর্ট 21 + 60000-60049 ফরওয়ার্ড, বা Tailscale।
