# Blue-Team Detection Lab — ডিফেন্স শেখা

আক্রমণ ঠেকানো শেখার ল্যাব। একটা বাস্তবসম্মত SIEM পাইপলাইন চালান, নিরাপদ
সিমুলেটেড আক্রমণ তৈরি করুন, আর সেগুলো **ডিটেক্ট ও অ্যালার্ট** করতে শিখুন।

স্ট্যাক: **Promtail** (লগ সংগ্রহ) → **Loki** (সংরক্ষণ) → **Grafana** (ড্যাশবোর্ড + অ্যালার্ট)।

---

## 🚀 চালু করা

```bash
# ঐচ্ছিক: Grafana পাসওয়ার্ড সেট করুন (নইলে ডিফল্ট change-me)
export GRAFANA_PASSWORD='শক্ত-পাসওয়ার্ড'

docker compose -f lab/blue-team/docker-compose.yml up -d

# Grafana খুলুন:  http://localhost:3001   (user: admin / উপরের পাসওয়ার্ড)
```

Loki datasource স্বয়ংক্রিয়ভাবে কনফিগ হয়ে যায়।

## 🎯 আক্রমণ সিমুলেট করুন (নিরাপদ)

```bash
cd lab/blue-team
./scripts/simulate-attacks.sh          # একবার
watch -n5 ./scripts/simulate-attacks.sh # একটানা স্ট্রিম
```

এটি শুধু **নকল লগ লাইন** লেখে (SSH brute-force, SQLi, path traversal,
স্ক্যানার)। কোনো বাস্তব সিস্টেম ছোঁয় না; সব IP ডকুমেন্টেশন-রেঞ্জের (অরাউটেবল)।

## 🔍 ডিটেক্ট করুন

Grafana → **Explore** (datasource: Loki) → এই কোয়েরিগুলো চালান:
[`../../lab/blue-team/rules/detections.md`](../../lab/blue-team/rules/detections.md)

তারপর গুরুত্বপূর্ণ কোয়েরিগুলোকে **Alert rule** বানান (Alerting → Alert rules)।

## 📋 শেখার লক্ষ্য (Blue-Team skills)

1. **লগ পাইপলাইন** — কীভাবে লগ সংগ্রহ, কেন্দ্রীভূত ও সংরক্ষণ হয়।
2. **ডিটেকশন লজিক** — LogQL দিয়ে আক্রমণ-প্যাটার্ন খোঁজা।
3. **অ্যালার্টিং** — threshold, নোটিফিকেশন।
4. **Tuning** — false-positive কমানো (normal ট্রাফিক vs আক্রমণ)।
5. **Incident response** — ধরা পড়লে কী করবেন (playbook)।

## 🔗 সম্পর্কিত

- Red-Team practice lab: [`README.md`](README.md)
- এই সার্ভারের নিজস্ব মনিটর: [`../../scripts/security-monitor.sh`](../../scripts/security-monitor.sh)
- পাঠ্যক্রম (Blue Team track): [`../curriculum/README.md`](../curriculum/README.md)

> 🔒 সব সার্ভিস `127.0.0.1`-এ বাঁধা — উন্মুক্ত নয়।
