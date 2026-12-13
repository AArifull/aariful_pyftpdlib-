# Curriculum — শূন্য থেকে সাইবার-নিরাপত্তা

প্রতিটি ট্র্যাক বিনামূল্যে, আইনি ও ওপেন-অ্যাক্সেস উৎসের উপর ভিত্তি করে।
নিজের গতিতে এগোন; প্রতিটি ধাপে আইনি ল্যাবে হাতে-কলমে অনুশীলন করুন।

---

## 🧱 Track 1 — Foundations (৪–৬ সপ্তাহ)

- **Linux basics** — টার্মিনাল, ফাইল সিস্টেম, পারমিশন, bash
  - *Free:* The Linux Command Line (W. Shotts, পাবলিক ডাউনলোড), OverTheWire **Bandit**
- **Networking** — TCP/IP, DNS, HTTP, ports, subnetting
  - *Free:* Computer Networking (Kurose, ওপেন স্লাইড), Cisco Networking Basics (free)
- **Programming** — Python বেসিক, স্ক্রিপ্টিং
  - *Free:* Automate the Boring Stuff (অনলাইনে ফ্রি), Python docs

## 🌐 Track 2 — Web Security (৪–৬ সপ্তাহ)

- **OWASP Top 10** — ইনজেকশন, XSS, auth, access control
  - *Legal labs:* PortSwigger Web Security Academy (ফ্রি), OWASP Juice Shop (নিজের মেশিনে)
  - *হাতে-কলমে ল্যাব (এই রিপোতে):* [`../lab/README.md`](../lab/README.md) — এক কমান্ডে দুর্বল টার্গেট + Nmap/Burp/ZAP টুলবক্স
- **দায়িত্বশীল ডিসক্লোজার** — bug bounty নীতি, scope, রিপোর্ট লেখা
  - দেখুন: [`../ethics-and-law.md`](../ethics-and-law.md)

## 🛡️ Track 3 — Blue Team / Defense (চলমান)

- **Monitoring & logging** — SIEM ধারণা, log analysis
  - *Hands-on lab (এই রিপোতে):* [`../lab/blue-team.md`](../lab/blue-team.md) — Loki+Grafana SIEM, আক্রমণ-সিমুলেটর ও ডিটেকশন রুল
  - *Hands-on:* এই সার্ভারের `scripts/security-monitor.sh` পড়ুন ও বাড়ান
- **Incident response** — detect → contain → recover
  - *Free:* NIST SP 800-61 (পাবলিক ডোমেইন)
- **আক্রমণকারীকে ধরা** — honeypot, canary token, forensics, রিপোর্ট
  - *গাইড (এই রিপোতে):* [`../lab/catch-the-attacker.md`](../lab/catch-the-attacker.md)
- **Hardening** — দেখুন: [`../../SECURITY.md`](../../SECURITY.md)

## 🔍 Track 4 — Cyber Analysis (উন্নত)

- **Threat intelligence** — MITRE ATT&CK ফ্রেমওয়ার্ক (ফ্রি)
  - *হাতে-কলমে (এই রিপোতে):* [`../lab/apt-emulation.md`](../lab/apt-emulation.md) — নিজের ল্যাবে ATT&CK ধাপ emulate করে detection শেখা (purple team)
- **Malware analysis** — শুধু আইসোলেটেড ল্যাব VM-এ, নেটওয়ার্ক বিচ্ছিন্ন
  - *Free:* Practical Malware Analysis (ল্যাব), REMnux/FLARE-VM (ফ্রি টুলসেট)
- **Digital forensics** — Autopsy, Volatility (ওপেন সোর্স)

## 🤖 Track 5 — AI for Security (চলমান)

সম্পূর্ণ: [`../ai-hub.md`](../ai-hub.md) — ওপেন মডেল, নিরাপত্তায় AI-এর বৈধ প্রয়োগ।

---

## 🏁 সার্টিফিকেশন-মুখী (ঐচ্ছিক, বিনামূল্যে/সস্তা)

- **TryHackMe** learning paths, **PicoCTF**, **Google Cybersecurity Certificate** (financial aid)
- এগুলো বাধ্যতামূলক নয় — দক্ষতা ও পোর্টফোলিওই আসল।

> প্রতিটি লিঙ্ক আইনি, পাবলিক ও (বেশিরভাগ) বিনামূল্যে। নতুন উৎস যোগ করতে
> [`../../CONTRIBUTING.md`](../../CONTRIBUTING.md) দেখুন।
