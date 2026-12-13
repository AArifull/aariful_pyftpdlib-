# Custom Domain — নিজস্ব ডোমেইন সেটআপ

দুই জায়গায় ডোমেইন লাগতে পারে:
**(ক)** পাবলিক সাইট (GitHub Pages) আর **(খ)** আপনার সেলফ-হোস্টেড সার্ভার (file/web UI)।
দুটোই এখানে কভার করা আছে।

---

## 🌐 ডোমেইন পাওয়া (Get a domain)

- **পেইড (সুপারিশ)** — `.com/.org/.net` বছরে ~৳১,০০০–১,৫০০ (Namecheap, Cloudflare, Porkbun)।
  বিশ্বাসযোগ্যতা ও SEO-তে ভালো।
- **ফ্রি সাবডোমেইন** — পরীক্ষা/শুরুর জন্য:
  - **DuckDNS** — `yourname.duckdns.org` (dynamic IP-তেও কাজ করে, নিচে দেখুন)
  - **is-a.dev / js.org** — ডেভেলপার সাবডোমেইন (শর্তসাপেক্ষে)

> 💡 একটা অলাভজনক শিক্ষাকেন্দ্রের জন্য `.org` সবচেয়ে মানানসই।

---

## (ক) পাবলিক সাইট — GitHub Pages custom domain

1. DNS-এ রেকর্ড যোগ করুন (আপনার registrar-এ):
   - **apex ডোমেইন** (`example.org`) → চারটি A রেকর্ড GitHub Pages IP-তে:
     ```
     185.199.108.153
     185.199.109.153
     185.199.110.153
     185.199.111.153
     ```
     (এবং চারটি AAAA রেকর্ড চাইলে — GitHub ডকে সর্বশেষ IP দেখে নিন)
   - **www সাবডোমেইন** → `CNAME` → `aarifull.github.io`
2. রিপোতে `docs/CNAME` ফাইল বানান, ভেতরে শুধু আপনার ডোমেইন:
   ```bash
   echo "example.org" > docs/CNAME      # বা: cp docs/CNAME.example docs/CNAME
   git add docs/CNAME && git commit -m "Set Pages custom domain" && git push
   ```
3. GitHub → Settings → Pages → Custom domain-এ ডোমেইন দিন, **Enforce HTTPS** টিক দিন।
4. DNS প্রোপাগেট হতে কিছুক্ষণ (মিনিট–ঘণ্টা)।

> ⚠️ ভুল ডোমেইনসহ `docs/CNAME` থাকলে Pages ভাঙতে পারে — তাই আসল ডোমেইন ঠিক হলে
> তবেই ফাইলটি বানান। টেমপ্লেট: [`CNAME.example`](CNAME.example)।

---

## (খ) সেলফ-হোস্টেড সার্ভার — ডোমেইন + HTTPS

আপনার file server/web UI-কে নিজস্ব ডোমেইনে আনতে:

1. **DNS A রেকর্ড** — `files.example.org` → আপনার সার্ভারের পাবলিক IP।
2. `.env`-এ ডোমেইন দিন:
   ```
   DOMAIN=files.example.org
   ```
3. Caddy reverse-proxy চালু করুন (অটো Let's Encrypt HTTPS):
   ```bash
   make proxy       # = docker compose --profile proxy up -d
   ```
4. পোর্ট **80 ও 443** খোলা থাকতে হবে (ফায়ারওয়াল/রাউটার port-forward)।

Caddyfile ইতিমধ্যে `{$DOMAIN}` ব্যবহার করে — আলাদা কনফিগ লাগে না।

---

## 🔄 Dynamic IP? → DDNS (হোম সার্ভারের জন্য)

বাসার ইন্টারনেটে IP বদলায়। DDNS আপনার ডোমেইনকে সবসময় বর্তমান IP-তে রাখে।

```bash
# .env-এ:
DDNS_PROVIDER=duckdns
DUCKDNS_DOMAINS=yourname          # yourname.duckdns.org হলে শুধু "yourname"
DUCKDNS_TOKEN=your-duckdns-token

# ম্যানুয়াল আপডেট:
make ddns        # = ./scripts/ddns-update.sh

# স্বয়ংক্রিয় (প্রতি ৫ মিনিটে) — crontab.example দেখুন
```

তারপর `DOMAIN=yourname.duckdns.org` দিয়ে `make proxy` চালালেই HTTPS সহ লাইভ।

---

## ✅ যাচাই (Verify)

```bash
dig +short files.example.org      # সঠিক IP দেখাচ্ছে?
curl -I https://files.example.org # HTTPS 200/301?
```

বিস্তারিত SEO/discoverability: [`seo.md`](seo.md)।
