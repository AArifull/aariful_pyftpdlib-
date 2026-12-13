# Discoverability & SEO — কীভাবে সার্চে খুঁজে পাওয়া যাবে

**সৎ কথা প্রথমে:** কোনো টুল বা ব্যক্তি সার্চ ইঞ্জিনে "প্রথম স্থান" গ্যারান্টি দিতে
পারে না। র‍্যাঙ্কিং নির্ভর করে — আসল কনটেন্ট, অন্য সাইটের লিঙ্ক (backlink),
ব্যবহারকারীর আস্থা ও সময়ের উপর। আমরা যা করতে পারি: **প্রযুক্তিগত ভিত্তি** ঠিক করা,
যাতে সাইটটি ইনডেক্স হয় এবং যোগ্য প্রার্থী হয়। এটাই উপরে ওঠার পূর্বশর্ত।

## ✅ ইতিমধ্যে যা করা হয়েছে (Technical foundation)

- **সেমান্টিক, দ্রুত ল্যান্ডিং পেজ** (`index.html`) — মোবাইল-ফ্রেন্ডলি, light/dark
- **Meta** — title, description, keywords, canonical, Open Graph, Twitter card
- **Structured data** — schema.org `EducationalOrganization` + `WebSite` (JSON-LD)
- **`robots.txt`** — ক্রলার (AI সহ) স্বাগত, sitemap রেফারেন্স
- **`sitemap.xml`** — সার্চ ইঞ্জিনের জন্য
- **`llms.txt`** — AI অ্যাসিস্ট্যান্টদের জন্য সারাংশ ও লিঙ্ক

## 🚀 সাইট লাইভ করতে (Enable GitHub Pages)

1. GitHub রিপো → **Settings → Pages**
2. **Source:** Deploy from a branch
3. **Branch:** `master` (বা আপনার ডিফল্ট), **Folder:** `/docs`
4. Save → কয়েক মিনিটে সাইট: `https://aarifull.github.io/aariful/`

## 📈 যা আপনাকে করতে হবে (ongoing — এগুলোই আসল র‍্যাঙ্কিং আনে)

1. **সার্চ কনসোলে যুক্ত করুন**
   - [Google Search Console](https://search.google.com/search-console) → sitemap জমা দিন
   - [Bing Webmaster Tools](https://www.bing.com/webmasters) → একই
2. **আসল, উপযোগী কনটেন্ট** — নিয়মিত নতুন টিউটোরিয়াল/গাইড। কনটেন্টই রাজা।
3. **Backlink** — সম্পর্কিত কমিউনিটি, ব্লগ, ফোরামে বৈধভাবে শেয়ার (স্প্যাম নয়)।
4. **নিজস্ব ডোমেইন (ঐচ্ছিক)** — `yourname.org` বিশ্বাসযোগ্যতা বাড়ায়; Pages-এ
   custom domain যোগ করা যায় (`docs/CNAME` ফাইল + DNS)।
5. **ধৈর্য** — নতুন সাইট ইনডেক্স ও র‍্যাঙ্ক হতে সপ্তাহ-মাস লাগে।

## ⚠️ যা করবেন না (নিষিদ্ধ / ক্ষতিকর)

- কেনা backlink, লিঙ্ক-ফার্ম, কিওয়ার্ড-স্টাফিং, cloaking — Google পেনাল্টি দেয়।
- ভুয়া রিভিউ/ট্রাফিক। এগুলো দীর্ঘমেয়াদে সাইট ধ্বংস করে।

> সংক্ষেপে: ভিত্তি তৈরি — ✅ সম্পন্ন। র‍্যাঙ্কিং — আসল কনটেন্ট + সময় + স্বচ্ছ প্রচার।
