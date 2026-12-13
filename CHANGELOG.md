# Changelog

এই প্রজেক্টের উল্লেখযোগ্য পরিবর্তনসমূহ। সর্বশেষ উপরে।

## v1.0.0 — 2026-11-01

প্রথম সম্পূর্ণ সংস্করণ। সার্ভারের নাম **eagleeye**।

### যোগ হয়েছে (Added)
- **ফাইল সার্ভার** — নিরাপদ SFTP + Filebrowser web UI (`docker-compose.yml`)
- **অথরাইজেশন** — admin + read-only guest, scoped (`scripts/init-users.sh`)
- **HTTPS** — Caddy reverse-proxy, অটো Let's Encrypt (`--profile proxy`)
- **নিজস্ব ডোমেইন + DDNS** — `docs/custom-domain.md`, `scripts/ddns-update.sh`
- **ব্যাকআপ** — লোকাল tar + rclone ক্লাউড, লিংকড ইনডেক্স (`scripts/backup.sh`)
- **মেইল নোটিফিকেশন** — রিপোর্ট/ব্যাকআপ/অ্যালার্ট (`scripts/notify.sh`)
- **নিরাপত্তা মনিটর** — ব্যর্থ লগইন স্ক্যান + fail2ban (`scripts/security-monitor.sh`)
- **সূচি-রিপোর্ট** — ঘণ্টা/দিন/সপ্তাহ/মাস/বছর (`scripts/health-report.sh`, cron)
- **EagleEye CLI** — এক কমান্ডে LIVE (`scripts/eagleeye.sh`, `make live`/`make eye`)
- **শিক্ষাকেন্দ্র** — curriculum, ethics, AI hub, এ টু জেড হ্যান্ডবুক (`docs/book/`)
- **পাবলিক সাইট + SEO** — landing page, robots.txt, sitemap, llms.txt (`docs/`)
- **Red-Team ল্যাব** — Juice Shop + DVWA (`lab/`)
- **Blue-Team ল্যাব** — Loki+Promtail+Grafana SIEM + ডিটেকশন (`lab/blue-team/`)
- **APT emulation গাইড** — ATT&CK ধাপ + detection (`docs/lab/apt-emulation.md`)
- **আক্রমণকারীকে ধরা** — honeypot/forensics/report (`docs/lab/catch-the-attacker.md`)
- **CI** — bash -n + ShellCheck + compose + yamllint (`.github/workflows/ci.yml`)
- **গভর্ন্যান্স/দান** — GOVERNANCE, DONATE, SPONSORS, CONTRIBUTING, CODE_OF_CONDUCT
- **সম্পূর্ণ গাইড** — `docs/RUNNING.md`

### নিরাপত্তা নীতি (Security by default)
- সব সিক্রেট git-ignored (`.env`, host keys, SMTP, tokens)
- সব ল্যাব `127.0.0.1`-এ বাঁধা (উন্মুক্ত নয়)
- শুধু বৈধ/নিজের-ল্যাব-কেন্দ্রিক; কোনো আক্রমণ-টুল নয়

### পরিসর (Scope)
বৈধ, নৈতিক, শিক্ষামূলক। নিরাপত্তা-নিয়ন্ত্রণ পাশ কাটানোর টুল নয়।
