# Aariful · EagleEye 👁️ — Personal Server & Open Cyber/AI Learning Hub

> **EagleEye** — একটি সত্যিকারের, জীবন্ত (LIVE) চোখ: একজন অপারগ কিন্তু যোগ্য, আগ্রহী
> শিক্ষানবিশের জন্য খোলা। এক কমান্ডে পুরো সিস্টেম বাস্তবে চালু হয় —
> `./scripts/eagleeye.sh launch` (বা `make live`), স্ট্যাটাস দেখুন `make eye`।

একটি **নিজস্ব, সেলফ-হোস্টেড ফাইল সার্ভার** এবং ব্যক্তিগত জ্ঞানভান্ডার।
সম্পূর্ণ আপনার নিয়ন্ত্রণে, আপনার নিজের মেশিনে/VPS-এ চলে — কোনো তৃতীয় পক্ষের উপর নির্ভরতা নেই।

> A fully self-hosted personal file server (SFTP + web UI) with a searchable
> knowledge base, security baseline, scheduled health reports, and automated
> backups. Everything runs on **your own** machine or VPS, under your control.

---

## 🎯 এটা কী করে (What it does)

| অংশ | বর্ণনা |
|-----|--------|
| 🗂️ **File server** | SFTP (নিরাপদ) + web file manager (Filebrowser) |
| 🔑 **Authorization** | দুই স্তর: admin (নিজস্ব) + read-only guest (open-access) |
| 🌐 **HTTPS** | Caddy reverse-proxy, নিজস্ব ডোমেইনে অটো Let's Encrypt |
| 📚 **Knowledge base** | বৈধ ওপেন-অ্যাক্সেস লাইব্রেরি ফেচার (Gutenberg, arXiv) |
| 📊 **Reports** | ঘণ্টা/দিন/সপ্তাহ/মাস/বছর ভিত্তিক সার্ভার-হেলথ রিপোর্ট |
| 💾 **Backup** | লোকাল + ক্লাউড (rclone), লিংকড ইনডেক্সসহ |
| 📧 **Email** | রিপোর্ট, ব্যাকআপ-লিংক, নিরাপত্তা অ্যালার্ট মেইলে |
| 🛡️ **Security monitor** | ব্যর্থ লগইন স্ক্যান + fail2ban |
| 🔄 **Updates** | কন্টেইনার ইমেজ auto-update স্ক্রিপ্ট |
| 📣 **Facebook automation** | Google Calendar থেকে পেজে শিডিউল পোস্ট, পোস্ট রিভিউ, কমেন্টের অটো-উত্তর — গাইড: [`facebook-automation/README.md`](facebook-automation/README.md) |

---

## ⚡ দ্রুত শুরু (Quick start)

> 📘 **সম্পূর্ণ ধাপে-ধাপে গাইড:** [`docs/RUNNING.md`](docs/RUNNING.md)
> (সার্ভারের নাম **eagleeye**; এক কমান্ডে LIVE: `make live`)
> 📊 **প্রকল্পের অবস্থা:** [`docs/STATUS.md`](docs/STATUS.md) · পরিবর্তন-ইতিহাস: [`CHANGELOG.md`](CHANGELOG.md)

প্রয়োজন: Linux মেশিন বা VPS, Docker + Docker Compose ইনস্টল করা।

```bash
# ১. কনফিগ কপি করে এডিট করুন
cp .env.example .env
nano .env                    # পাসওয়ার্ড, পোর্ট, পাথ ঠিক করুন

# ২. সেটআপ (ফোল্ডার তৈরি + host-key + নিরাপত্তা যাচাই)
make setup                   # = ./scripts/setup.sh

# ৩. সার্ভার চালু করুন
make up                      # = docker compose up -d

# ৪. ইউজার তৈরি করুন (admin + read-only guest)
ADMIN_PASS='শক্ত-পাসওয়ার্ড' GUEST_PASS='আরেকটা' make users

# ৫. অবস্থা দেখুন
make ps
make report
```

ওয়েব UI: `http://<your-server-ip>:8080`
SFTP: `sftp -P 2222 <user>@<your-server-ip>`

---

## 🧰 সব কমান্ড (All commands)

`make help` চালালেই নিচের তালিকা দেখায়:

| কমান্ড | কাজ | সমতুল্য স্ক্রিপ্ট |
|--------|-----|------------------|
| `make setup` | প্রথমবার সেটআপ + নিরাপত্তা যাচাই | `./scripts/setup.sh` |
| `make up` | সার্ভার চালু (SFTP + web UI) | `docker compose up -d` |
| `make down` | সার্ভার বন্ধ | `docker compose down` |
| `make proxy` | HTTPS reverse-proxy সহ চালু (DOMAIN লাগবে) | `docker compose --profile proxy up -d` |
| `make ddns` | নিজস্ব ডোমেইন বর্তমান IP-তে আপডেট (DDNS) | `./scripts/ddns-update.sh` |
| `make ps` | কন্টেইনার অবস্থা | `docker compose ps` |
| `make logs` | লাইভ লগ | `docker compose logs -f` |
| `make users` | admin + read-only guest তৈরি | `./scripts/init-users.sh` |
| `make report` | এখনই হেলথ রিপোর্ট | `./scripts/health-report.sh manual` |
| `make secscan` | নিরাপত্তা স্ক্যান (ব্যর্থ লগইন) | `./scripts/security-monitor.sh 24h` |
| `make backup` | ব্যাকআপ (লোকাল + ক্লাউড) | `./scripts/backup.sh` |
| `make update` | ব্যাকআপ → pull → restart | `./scripts/update.sh` |
| `make fetch-books` | পাবলিক-ডোমেইন ক্লাসিক লাইব্রেরিতে | `./scripts/fetch-openaccess.sh gutenberg-top` |

### স্ক্রিপ্টের বাড়তি ব্যবহার (Script extras)

```bash
# রিপোর্ট নির্দিষ্ট সময়কালে: hourly | daily | weekly | monthly | yearly
./scripts/health-report.sh weekly

# লাইব্রেরি — নির্দিষ্ট বই/পেপার
./scripts/fetch-openaccess.sh gutenberg 1342 84 2701     # Gutenberg ID
./scripts/fetch-openaccess.sh arxiv 2301.00001           # arXiv ID

# ইউজার (পাসওয়ার্ড শুধু রানটাইমে, রিপোতে নয়)
ADMIN_PASS='...' GUEST_PASS='...' ./scripts/init-users.sh

# নিরাপত্তা স্ক্যান নির্দিষ্ট উইন্ডোতে
./scripts/security-monitor.sh 1h

# ম্যানুয়াল মেইল
echo "message" | ./scripts/notify.sh "Subject"
```

### HTTPS / ডোমেইন সেটআপ

```bash
# .env-এ DOMAIN=your-domain বসান, DNS A-record সার্ভারে পয়েন্ট করুন
cp config/msmtprc.example config/msmtprc   # মেইল চাইলে
make proxy                                 # পোর্ট 80+443 খোলা থাকতে হবে
```

### সূচি-ভিত্তিক স্বয়ংক্রিয়করণ (Scheduling)

```bash
crontab -e      # crontab.example-এর লাইনগুলো পেস্ট করুন (AARIFUL পাথ ঠিক করে)
```

---

## 📁 কাঠামো (Structure)

```
.
├── docker-compose.yml      # SFTP + Filebrowser + (profile) Caddy HTTPS
├── Makefile                # সব কমান্ডের শর্টকাট (make help)
├── .env.example            # কনফিগ টেমপ্লেট
├── config/
│   ├── filebrowser.json    # web UI কনফিগ (signup বন্ধ)
│   ├── Caddyfile           # HTTPS reverse-proxy
│   ├── msmtprc.example     # SMTP টেমপ্লেট (মেইল)
│   └── fail2ban/jail.local # হোস্ট fail2ban নিয়ম
├── scripts/
│   ├── setup.sh            # প্রথমবার সেটআপ + host-key + যাচাই
│   ├── init-users.sh       # admin + read-only guest (scoped)
│   ├── health-report.sh    # সার্ভার স্বাস্থ্য রিপোর্ট (+মেইল)
│   ├── security-monitor.sh # ব্যর্থ লগইন স্ক্যান + অ্যালার্ট
│   ├── fetch-openaccess.sh # Gutenberg/arXiv লাইব্রেরি ফেচার
│   ├── backup.sh           # ব্যাকআপ (tar + rclone) + লিংকড ইনডেক্স
│   ├── notify.sh           # মেইল নোটিফিকেশন
│   └── update.sh           # ইমেজ আপডেট
├── knowledge-base/         # README; প্রকৃত ফাইল DATA_DIR-এ (git-ignored)
├── crontab.example         # সূচি: রিপোর্ট/ব্যাকআপ/স্ক্যান/আপডেট
└── SECURITY.md             # নিরাপত্তা নির্দেশিকা
```

---

## 🎓 শিক্ষাকেন্দ্র (Learning Hub)

এই সার্ভার একটি **মুক্ত, বৈধ সাইবার-নিরাপত্তা ও AI শিক্ষাকেন্দ্র** হিসেবেও কাজ করে —
কম-সম্পদের অঞ্চলের শিক্ষানবিশদের জন্য।

🌐 **পাবলিক সাইট (GitHub Pages):** `https://aarifull.github.io/aariful/`
(চালু করতে: Settings → Pages → Branch `master`, Folder `/docs`। বিস্তারিত ও SEO: [`docs/seo.md`](docs/seo.md))
🔗 **নিজস্ব ডোমেইন:** [`docs/custom-domain.md`](docs/custom-domain.md) — Pages custom domain, সেলফ-হোস্টেড সার্ভারে HTTPS, এবং DDNS (dynamic IP)।

| দলিল | বিষয় |
|------|------|
| [`docs/learning-hub.md`](docs/learning-hub.md) | কেন্দ্রের পরিচিতি ও মূলনীতি |
| [`docs/book/cyber-ai-handbook.md`](docs/book/cyber-ai-handbook.md) | 📖 এ টু জেড হ্যান্ডবুক (সহজ বাংলায়) |
| [`docs/curriculum/README.md`](docs/curriculum/README.md) | শূন্য থেকে শেখার ট্র্যাক |
| [`docs/lab/README.md`](docs/lab/README.md) | 🎯 Red-Team practice lab (আইনি আক্রমণ অনুশীলন) |
| [`docs/lab/blue-team.md`](docs/lab/blue-team.md) | 🛡️ Blue-Team detection lab (SIEM/ডিটেকশন) |
| [`docs/ethics-and-law.md`](docs/ethics-and-law.md) | নৈতিকতা ও আইন (পড়া বাধ্যতামূলক) |
| [`docs/ai-hub.md`](docs/ai-hub.md) | ফ্রি ও ওপেন AI রিসোর্স |
| [`GOVERNANCE.md`](GOVERNANCE.md) | পরিচালনা ও বৈধতার পথ |
| [`DONATE.md`](DONATE.md) · [`SPONSORS.md`](SPONSORS.md) | দান ও স্পন্সরশিপ |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | অবদান ও আচরণবিধি |

**ল্যাব চালু (নিজের মেশিনে, আইনি):**
```bash
# 🎯 Red-Team — দুর্বল টার্গেট (Juice Shop :3000, DVWA :8081)
docker compose -f lab/docker-compose.yml up -d

# 🛡️ Blue-Team — SIEM ডিটেকশন (Grafana :3001)
docker compose -f lab/blue-team/docker-compose.yml up -d
```

---

## ⚠️ গুরুত্বপূর্ণ সীমারেখা (Scope)

এই প্রজেক্ট **বৈধ, নৈতিক ও শিক্ষামূলক** — আপনার নিজের সার্ভার ও উন্মুক্ত শিক্ষার জন্য।
এটি **নয়**: কোনো নিরাপত্তা-নিয়ন্ত্রণ পাশ কাটানোর টুল, গণ-অটোমেশন বট, বা
অননুমোদিত আক্রমণের ব্যবস্থা। হ্যাকিং অনুশীলন **কেবল** নিজের/অনুমোদিত আইনি ল্যাবে
(দেখুন [`docs/ethics-and-law.md`](docs/ethics-and-law.md))। লাইব্রেরিতে শুধু বৈধ,
ওপেন-অ্যাক্সেস/পাবলিক-ডোমেইন উপাদান।

---

## 📜 License

- **সফটওয়্যার** (scripts, config): MIT
- **শিক্ষা-উপাদান** (docs): CC BY-SA 4.0

বিস্তারিত: [`LICENSE`](LICENSE)।
