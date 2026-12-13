# EagleEye চালানোর সম্পূর্ণ গাইড (Total Guideline)

> সার্ভারের নাম: **eagleeye**। সব কন্টেইনার `eagleeye-*` নামে চলে
> (`eagleeye-sftp`, `eagleeye-filebrowser`, `eagleeye-caddy`)।

শূন্য থেকে চালু পর্যন্ত — ধাপে ধাপে।

---

## ধাপ ০ — প্রস্তুতি (যা লাগবে)

- একটা **Linux মেশিন বা VPS** (Ubuntu/Debian সহজ)। Oracle/Google ফ্রি টিয়ার চলবে।
- **Docker + Docker Compose:**
  ```bash
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker $USER      # লগআউট-লগইন একবার
  docker compose version             # যাচাই
  ```
- **Git:** `sudo apt install -y git`

## ধাপ ১ — কোড নামান

```bash
git clone https://github.com/AArifull/aariful.git
cd aariful
```

## ধাপ ২ — কনফিগ

```bash
cp .env.example .env
nano .env
```
অন্তত বদলান:
- `SFTP_PASSWORD` → লম্বা, র‍্যান্ডম
- (ঐচ্ছিক) `NOTIFY_EMAIL`, `DOMAIN`, DDNS, rclone

## ধাপ ৩ — LIVE করুন (এক কমান্ড)

```bash
make live          # setup + eagleeye সার্ভার চালু
make eye           # আসল স্ট্যাটাস (EAGLEEYE_LIVE=true?)
make ps            # eagleeye-* কন্টেইনার দেখুন
```
- ওয়েব UI: `http://<server-ip>:8080`
- SFTP: `sftp -P 2222 <user>@<server-ip>`

## ধাপ ৪ — ইউজার তৈরি (অথরাইজেশন)

```bash
ADMIN_PASS='শক্ত-পাস' GUEST_PASS='আরেকটা' make users
```
- **admin** → সম্পূর্ণ অ্যাক্সেস (`private/`)
- **guest** → শুধু পড়া (`open-access/`)

## ধাপ ৫ — ডোমেইন + HTTPS (ঐচ্ছিক)

`.env`-এ `DOMAIN=your-domain`, DNS A-রেকর্ড সার্ভারে পয়েন্ট, পোর্ট 80+443 খুলুন:
```bash
make proxy         # eagleeye-caddy + অটো Let's Encrypt HTTPS
make ddns          # বাসার dynamic IP হলে
```
বিস্তারিত: [`custom-domain.md`](custom-domain.md)

## ধাপ ৬ — ল্যাব চালান (শেখার জন্য)

```bash
docker compose -f lab/docker-compose.yml up -d            # Red-Team (:3000, :8081)
docker compose -f lab/blue-team/docker-compose.yml up -d  # Blue-Team SIEM (:3001)
```
গাইড: [`lab/README.md`](lab/README.md) · [`lab/blue-team.md`](lab/blue-team.md) ·
[`lab/apt-emulation.md`](lab/apt-emulation.md) · [`lab/catch-the-attacker.md`](lab/catch-the-attacker.md)

## ধাপ ৭ — রিপোর্ট, ব্যাকআপ, নিরাপত্তা

```bash
make report        # হেলথ রিপোর্ট
make backup        # ব্যাকআপ (লোকাল + ক্লাউড)
make secscan       # নিরাপত্তা স্ক্যান
```

## ধাপ ৮ — স্বয়ংক্রিয়করণ (সূচি)

```bash
crontab -e         # crontab.example-এর লাইন পেস্ট করুন (AARIFUL পাথ ঠিক করে)
```
→ রিপোর্ট/ব্যাকআপ/স্ক্যান/DDNS স্বয়ংক্রিয় চলবে।

## বন্ধ / অবস্থা

```bash
make ps            # কী চলছে (eagleeye-*)
make eye           # LIVE স্ট্যাটাস
make down          # সার্ভার বন্ধ
make help          # সব কমান্ড
```

---

## 🔧 সমস্যা হলে (Troubleshooting)

| সমস্যা | সমাধান |
|--------|--------|
| পোর্ট দখল | `.env`-এ `WEB_PORT`/`SFTP_PORT` বদলান |
| `permission denied` (docker) | `sudo usermod -aG docker $USER` → রিলগইন |
| HTTPS হয় না | DNS ঠিক? পোর্ট 80/443 খোলা? `docker compose logs eagleeye-caddy` |
| কন্টেইনার দেখি না | `docker ps -a | grep eagleeye` |
| সব কমান্ড | `make help` |

---

> পুরো সিস্টেম এক জায়গায়: **eagleeye** = ফাইল সার্ভার + অথরাইজেশন + HTTPS +
> ল্যাব + রিপোর্ট + ব্যাকআপ + নিরাপত্তা। এক কমান্ডে LIVE: `make live`।
