# APT Emulation in Your Own Lab — নিজের ল্যাবে, বৈধভাবে

পেশাদার threat-hunter ও red-team-রা যেভাবে শেখে: আক্রমণকারীর কৌশল **নিজের
নিয়ন্ত্রিত ল্যাবে** নকল (emulate) করে, প্রতিটা ধাপের পাশে তার **detection**
দাঁড় করায়। লক্ষ্য আক্রমণ নয় — **বোঝা ও ঠেকানো**।

> ⚠️ শুধু আপনার নিজের ল্যাবে (`lab/` ও `lab/blue-team/`)। কোনো বাস্তব বা অন্যের
> সিস্টেমে নয়। দেখুন [`../ethics-and-law.md`](../ethics-and-law.md)।

ভিত্তি: **MITRE ATT&CK** — আক্রমণকারীর কৌশলের পাবলিক, স্ট্যান্ডার্ড ম্যাপ।

---

## 🧰 প্রস্তুতি

```bash
# ১. টার্গেট ল্যাব (আপনার নিজের দুর্বল অ্যাপ)
docker compose -f lab/docker-compose.yml up -d        # Juice Shop :3000, DVWA :8081

# ২. ডিটেকশন ল্যাব (আপনার SIEM)
docker compose -f lab/blue-team/docker-compose.yml up -d   # Grafana :3001
```

বৈধ adversary-emulation ফ্রেমওয়ার্ক (অপশনাল, ওপেন সোর্স):
- **MITRE Caldera** — স্বয়ংক্রিয় emulation
- **Atomic Red Team** — ছোট ছোট পরীক্ষাযোগ্য টেস্ট (প্রতিটা ATT&CK টেকনিকের)

---

## 🔁 ATT&CK ধাপ ধরে: Emulate → Detect

প্রতিটা ধাপে: **(ক)** কৌশল কী, **(খ)** ল্যাবে নিরাপদে কীভাবে দেখবেন,
**(গ)** কীভাবে ধরবেন (detection)।

### 1. Reconnaissance (TA0043)
- **কৌশল:** পাবলিক তথ্য/পোর্ট স্ক্যান করে টার্গেট ম্যাপ করা।
- **ল্যাবে:** `nmap -sV -p 3000,8081 localhost` — নিজের ল্যাব স্ক্যান।
- **Detect:** একই উৎস থেকে বহু পোর্টে দ্রুত সংযোগ = স্ক্যান।
  LogQL (Blue-Team ল্যাব):
  ```logql
  {job="lab", source="web"} |~ `(?i)(nmap|masscan|nikto)`
  ```

### 2. Initial Access (TA0001) — e.g. phishing / exploit public app
- **কৌশল:** ফিশিং বা দুর্বল ওয়েব-অ্যাপ দিয়ে ঢোকা।
- **ল্যাবে:** Juice Shop-এ OWASP Top 10 অনুশীলন (SQLi/XSS) — নিজের টার্গেটে।
- **Detect:** আক্রমণ-প্যাটার্ন:
  ```logql
  {job="lab", source="web"} |~ `(?i)(union\s+select|'\s*or\s*'1'='1|<script>)`
  ```

### 3. Execution / Persistence (TA0002 / TA0003)
- **কৌশল:** কমান্ড চালানো, টিকে থাকার ব্যবস্থা (cron, service)।
- **ল্যাবে:** একটা পরীক্ষামূলক VM-এ নিরীহ "beacon" স্ক্রিপ্ট চালিয়ে দেখুন কী লগ হয়।
- **Detect:** অস্বাভাবিক নতুন cron/service, অপ্রত্যাশিত প্রসেস — host logging + alert।

### 4. Command & Control (TA0011)
- **কৌশল:** আক্রান্ত মেশিন বাইরের C2 সার্ভারের সাথে কথা বলে, প্রায়ই DNS/TLS-এ
  লুকিয়ে (domain fronting, beaconing)।
- **ল্যাবে:** নিয়মিত ব্যবধানে একই হোস্টে আউটবাউন্ড কল সিমুলেট করুন (নিজের ল্যাবে)।
- **Detect:** **beaconing** = ঠিক সমান ব্যবধানে বারবার কল; DNS-এ অস্বাভাবিক লম্বা/
  এনকোডেড সাবডোমেইন। নেটওয়ার্ক-লগে periodicity খুঁজুন।

### 5. Exfiltration / Impact (TA0010 / TA0040)
- **কৌশল:** ডেটা সরানো, লগ মোছা (anti-forensics)।
- **ল্যাবে:** বড় আউটবাউন্ড ট্রান্সফার সিমুলেট; লগ-ফাইল হঠাৎ ছোট হয়ে যাওয়া লক্ষ্য করুন।
- **Detect:**
  - হঠাৎ বড় আপলোড/অস্বাভাবিক গন্তব্য
  - **লগ মোছা** = সবচেয়ে বড় সংকেত → তাই লগ **append-only** ও কেন্দ্রীভূত রাখুন
    (Loki-তে পাঠানো লগ মুছলেও কেন্দ্রে থেকে যায় — এটাই বাংলাদেশ ব্যাংক হাইস্টের শিক্ষা)।

---

## 🎯 একটা পূর্ণ অনুশীলন (end-to-end, lab only)

1. **Emulate:** Juice Shop-এ SQLi দিয়ে "ঢুকুন" → একটা সিমুলেটেড beacon চালান →
   বড় ফাইল "exfil" করুন → একটা লগ-লাইন মুছুন।
2. **Detect:** Blue-Team ল্যাবে প্রতিটা ধাপের জন্য অ্যালার্ট রুল বানান
   ([`../../lab/blue-team/rules/detections.md`](../../lab/blue-team/rules/detections.md))।
3. **Respond:** একটা incident playbook লিখুন — detect → contain → recover।
4. **Report:** কী ধরা পড়ল, কী মিস হলো, detection কীভাবে উন্নত করবেন।

> এটাই "purple teaming" — আক্রমণ ও প্রতিরক্ষা একসাথে শিখে detection শক্ত করা।

---

## 📚 বৈধ, গভীর উৎস

- **MITRE ATT&CK** (attack.mitre.org) — Lazarus সহ গোষ্ঠীর TTP ম্যাপ (G0032)
- **MITRE Caldera**, **Atomic Red Team** — ওপেন-সোর্স emulation (নিজের ল্যাবে)
- **Sigma rules** — শেয়ারযোগ্য detection রুল
- CISA/US-CERT APT advisories — পাবলিক রিপোর্ট

সবকিছুর নিয়ম একটাই: **নিজের ল্যাব বা লিখিত অনুমতি।** এই সীমার ভেতরে আপনি
সত্যিকারের বিশেষজ্ঞ হতে পারবেন — যারা আক্রমণ বোঝে বলেই সবচেয়ে ভালো রক্ষা করে।
