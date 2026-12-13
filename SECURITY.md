# Security Guide — Aariful

এই সার্ভার ইন্টারনেটে খোলার আগে এই নির্দেশিকা মেনে চলুন।

## 1. পরিচয় যাচাই (Authentication)
- `.env`-এ শক্ত, দীর্ঘ, র‍্যান্ডম পাসওয়ার্ড দিন। ডিফল্ট রাখবেন না।
- **সবচেয়ে ভালো:** SFTP-তে পাসওয়ার্ডের বদলে SSH-key auth ব্যবহার করুন।
  ```bash
  # আপনার public key যোগ করুন
  mkdir -p data/.ssh && cat ~/.ssh/id_ed25519.pub >> data/.ssh/authorized_keys
  ```
  তারপর docker-compose-এর command থেকে password অংশ বাদ দিন।
- Filebrowser প্রথম লগইনে ডিফল্ট `admin/admin` পাল্টে দিন সঙ্গে সঙ্গে।

## 1b. স্তর-ভিত্তিক অ্যাক্সেস (Authorization tiers)
`./scripts/init-users.sh` দিয়ে দুই স্তর তৈরি করুন — কোনো অ্যানোনিমাস অ্যাক্সেস নেই:
```bash
ADMIN_PASS='long-random' GUEST_PASS='another-random' ./scripts/init-users.sh
```
- **admin** → সম্পূর্ণ অ্যাক্সেস, আপনার `private/` ফাইল পড়া+লেখা
- **guest** → শুধু পড়া, `open-access/` ফোল্ডারে সীমাবদ্ধ
- পাবলিক signup বন্ধ (`config/filebrowser.json`: `signup: false`)

## 2. নেটওয়ার্ক (Firewall)
শুধু প্রয়োজনীয় পোর্ট খুলুন:
```bash
sudo ufw allow 2222/tcp   # SFTP
sudo ufw allow 8080/tcp   # Web UI (বা শুধু reverse proxy-এর পেছনে রাখুন)
sudo ufw enable
```

## 3. TLS / HTTPS
ওয়েব UI সরাসরি ইন্টারনেটে না খুলে একটি reverse proxy (Caddy / Nginx /
Traefik) + Let's Encrypt দিয়ে HTTPS চালু করুন। Caddy উদাহরণ:
```
files.example.com {
    reverse_proxy localhost:8080
}
```

## 4. নজরদারি (Monitoring)
- `./scripts/health-report.sh` cron-এ রাখুন (দেখুন `crontab.example`)।
- ব্যর্থ লগইন নজরে রাখতে **fail2ban** ব্যবহার করুন।
- `docker compose logs -f` দিয়ে লাইভ লগ দেখুন।

## 5. আপডেট (Updates)
- `./scripts/update.sh` সাপ্তাহিক চালান (ব্যাকআপসহ)।
- হোস্ট OS নিয়মিত `apt upgrade` করুন।

## 6. ব্যাকআপ (Backups)
- `./scripts/backup.sh` প্রতিদিন চালান।
- ক্লাউডে পাঠাতে `rclone config` দিয়ে remote সেট করে `.env`-এ `RCLONE_REMOTE` দিন।
- অন্তত একটি কপি অফ-সাইট রাখুন (3-2-1 নিয়ম)।

## 7. পরিসর (Scope reminder)
এই সেটআপ **আপনার নিজের** ডেটা হোস্ট করার জন্য। এটি দিয়ে অন্য সিস্টেমে অনুপ্রবেশ,
নিয়ন্ত্রণ পাশ কাটানো, বা অননুমোদিত ডেটা সংগ্রহ করবেন না।
