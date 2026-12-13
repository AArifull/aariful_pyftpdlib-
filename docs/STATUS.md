# EagleEye — প্রকল্পের অবস্থা (Status / Final Report)

**সংস্করণ:** v1.0.0 · **তারিখ:** 2026-11-01 · **অবস্থা:** ✅ সম্পূর্ণ ও স্থিতিশীল

---

## ✅ সম্পন্ন মডিউল (Completed)

| # | মডিউল | অবস্থা |
|---|-------|--------|
| 1 | ফাইল সার্ভার (SFTP + web UI) | ✅ |
| 2 | দুই-স্তর অথরাইজেশন | ✅ |
| 3 | HTTPS reverse-proxy (Caddy) | ✅ |
| 4 | নিজস্ব ডোমেইন + DDNS | ✅ |
| 5 | ব্যাকআপ (লোকাল + ক্লাউড) | ✅ |
| 6 | মেইল নোটিফিকেশন | ✅ |
| 7 | নিরাপত্তা মনিটর + fail2ban | ✅ |
| 8 | সূচি-রিপোর্ট (cron) | ✅ |
| 9 | EagleEye LIVE CLI | ✅ |
| 10 | শিক্ষাকেন্দ্র + এ টু জেড বই | ✅ |
| 11 | পাবলিক সাইট + SEO | ✅ |
| 12 | Red-Team ল্যাব | ✅ |
| 13 | Blue-Team SIEM ল্যাব | ✅ |
| 14 | APT emulation গাইড | ✅ |
| 15 | আক্রমণকারী-শনাক্তকরণ গাইড | ✅ |
| 16 | CI (স্ক্রিপ্ট/compose/yaml যাচাই) | ✅ |
| 17 | গভর্ন্যান্স/দান কাঠামো | ✅ |
| 18 | সম্পূর্ণ চালানোর গাইড | ✅ |

## 🔍 মান যাচাই (Quality gates)
- ১১টি শেল স্ক্রিপ্ট — `bash -n` + ShellCheck পাস
- ৩টি compose স্ট্যাক — `docker compose config` পাস
- YAML/JSON-LD/sitemap — valid
- ভাঙা ডকুমেন্ট-লিংক — নেই (০)
- CI — সব push/PR-এ স্বয়ংক্রিয়

## 📦 ব্যবহৃত ইমেজ সংস্করণ (পিন করা)
| সার্ভিস | ইমেজ |
|---------|------|
| SFTP | atmoz/sftp:alpine |
| Web UI | filebrowser/filebrowser:v2 |
| HTTPS | caddy:2-alpine |
| SIEM | grafana/loki:3.1.1, promtail:3.1.1, grafana:11.2.0 |
| ল্যাব টার্গেট | bkimminich/juice-shop:v17.1.1, vulnerables/web-dvwa |

> 🔄 আপডেট রাখতে: `make update` (ব্যাকআপ → pull → restart) নিয়মিত চালান;
> ইমেজ ট্যাগ হালনাগাদ করে PR দিন।

## 🚀 শুরু করতে
```bash
git clone https://github.com/AArifull/aariful.git && cd aariful
cp .env.example .env && nano .env
make live     # eagleeye LIVE
```
সম্পূর্ণ গাইড: [`RUNNING.md`](RUNNING.md)

## 🧭 ভবিষ্যৎ (ঐচ্ছিক, next)
- নিজস্ব ডোমেইন কিনে Pages + সার্ভারে custom domain
- Search Console-এ sitemap জমা (SEO)
- আরও অনুবাদ/অধ্যায় (community)
- Dependabot/renovate দিয়ে ইমেজ auto-update

---
> সব কিছু বৈধ, নৈতিক, নিজের-নিয়ন্ত্রণে। পূর্ণ ইতিহাস: [`../CHANGELOG.md`](../CHANGELOG.md)
