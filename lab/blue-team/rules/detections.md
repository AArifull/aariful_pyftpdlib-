# Detection rules — LogQL (Grafana → Explore / Alerts)

এই কোয়েরিগুলো Grafana-এর **Explore** প্যানেলে (datasource: Loki) চালান। যেগুলো
দরকারি, সেগুলোকে **Alert rule** বানিয়ে নিন (Alerting → Alert rules → New)।
প্রতিটি রুলের সাথে আছে: কী ধরা পড়ে, এবং কেন।

---

## 1. SSH brute force (একই IP থেকে বহু ব্যর্থ লগইন)
```logql
sum by (source) (
  count_over_time({job="lab", source="auth"} |~ "Failed password" [5m])
) > 5
```
**ধরে:** ৫ মিনিটে ৫+ ব্যর্থ লগইন = brute-force চেষ্টা।
**রেসপন্স:** IP ব্লক (fail2ban), অ্যাকাউন্ট লক, key-auth বাধ্যতামূলক।

## 2. ব্যর্থতার পর সফল লগইন (সম্ভাব্য ক্র্যাক)
```logql
{job="lab", source="auth"} |~ "Accepted password"
```
ব্রুট-ফোর্সের IP-র সাথে মিলিয়ে দেখুন — একই উৎস থেকে Failed → Accepted হলে বিপদ।

## 3. SQL injection চেষ্টা
```logql
{job="lab", source="web"} |~ `(?i)(union\s+select|'\s*or\s*'1'='1|or\s+1=1|sleep\()`
```
**ধরে:** URL-এ ক্লাসিক SQLi প্যাটার্ন।

## 4. Path traversal / LFI
```logql
{job="lab", source="web"} |~ `(\.\./|/etc/passwd|\.\.%2f)`
```

## 5. স্ক্যানার / অটোমেটেড টুল (user-agent)
```logql
{job="lab", source="web"} |~ `(?i)(nmap|nikto|sqlmap|masscan|dirbuster|gobuster)`
```

## 6. সার্ভার এরর বৃদ্ধি (5xx — সম্ভাব্য আক্রমণ/ভাঙন)
```logql
sum(count_over_time({job="lab", source="web"} |~ ` 5\d\d ` [5m]))
```

---

## 🧪 কীভাবে অনুশীলন করবেন
1. `./scripts/simulate-attacks.sh` চালান (কয়েকবার, বা `watch -n5`-এ)।
2. Grafana → Explore-এ উপরের কোয়েরি চালিয়ে ইভেন্ট দেখুন।
3. একটা কোয়েরিকে Alert বানান, threshold দিন, নোটিফিকেশন কনফিগ করুন।
4. **Tune:** normal ট্রাফিকেও যেন false-positive না হয় — threshold ঠিক করুন।
5. লিখুন: কী ধরা পড়ল, কীভাবে রেসপন্স করবেন (incident playbook)।

> এটাই আসল Blue-Team কাজ: লগ → ডিটেকশন → অ্যালার্ট → রেসপন্স → টিউনিং।
