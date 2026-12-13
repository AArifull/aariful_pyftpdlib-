#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
অডিও + ভিজুয়াল টেক্সট গাইড বানায়।

আউটপুট (--out ডিরেক্টরিতে):
  guide.mp4            ভিডিও (স্লাইড + বাংলা ভয়েস), ভেতরে চ্যাপ্টার মার্কার
  guide-audio.m4a      অডিওবুক (চ্যাপ্টারসহ) — স্ক্রিন বন্ধ রেখে শোনার জন্য
  guide-audio.mp3      একই অডিও, যেকোনো প্লেয়ারে চলে
  chapters/NN-*.mp3    অধ্যায় ভিত্তিক আলাদা অডিও
  script.md            পুরো লিখিত স্ক্রিপ্ট (টাইমস্ট্যাম্পসহ)

দরকার: ffmpeg, gTTS (pip install gtts), playwright + chromium, Noto Sans Bengali ফন্ট।
"""
import argparse, hashlib, html, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import content as C  # noqa: E402

BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
W, H = 1280, 720
PAD = 0.8  # প্রতিটি স্লাইডের শেষে নীরবতা (সেকেন্ড)


def bn(n):
    return str(n).translate(BN)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=nw=1:nk=1", str(path)])
    return float(out)


def tts(text, cache: Path):
    """gTTS দিয়ে বাংলা ভয়েস; ক্যাশ করা থাকে যাতে বারবার নেটওয়ার্ক কল না লাগে।"""
    from gtts import gTTS
    h = hashlib.sha1(text.encode()).hexdigest()[:16]
    mp3 = cache / f"{h}.mp3"
    if not mp3.exists() or mp3.stat().st_size == 0:
        gTTS(text=text, lang="bn").save(str(mp3))
    wav = cache / f"{h}.wav"
    if not wav.exists():
        run(["ffmpeg", "-y", "-i", str(mp3), "-af", f"apad=pad_dur={PAD}",
             "-ar", "44100", "-ac", "1", str(wav)])
    return wav


CSS = """
:root{--bg1:#0b1220;--bg2:#13233f;--fg:#e8eef7;--muted:#9fb0c8;--acc:#36d399;--acc2:#60a5fa;}
*{box-sizing:border-box;margin:0;padding:0}
body{width:%dpx;height:%dpx;overflow:hidden;font-family:'Noto Sans Bengali','Noto Sans',sans-serif;
 color:var(--fg);background:radial-gradient(1200px 700px at 85%% -10%%,#1d3b6b 0%%,transparent 60%%),
 linear-gradient(160deg,var(--bg1),var(--bg2));position:relative}
.top{position:absolute;top:36px;left:64px;right:64px;display:flex;justify-content:space-between;align-items:center}
.chip{background:rgba(54,211,153,.14);color:var(--acc);border:1px solid rgba(54,211,153,.4);
 padding:8px 18px;border-radius:999px;font-size:22px;font-weight:600}
.brand{color:var(--muted);font-size:20px}
.main{position:absolute;top:120px;left:64px;right:64px;bottom:96px;display:flex;flex-direction:column;justify-content:center;gap:26px}
h1{font-size:54px;line-height:1.25;font-weight:700}
h1.cover{font-size:64px}
.sub{font-size:26px;color:var(--muted)}
ul{list-style:none;display:flex;flex-direction:column;gap:14px}
li{font-size:30px;line-height:1.45;padding-left:38px;position:relative}
li:before{content:'';position:absolute;left:4px;top:.62em;width:14px;height:14px;border-radius:4px;background:var(--acc2)}
ol{display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;list-style:none}
ol li{font-size:26px;padding-left:0}
ol li:before{display:none}
ol b{color:var(--acc);margin-right:10px}
pre{background:#060b14;border:1px solid #233350;border-radius:14px;padding:22px 26px;
 font-family:'JetBrains Mono','DejaVu Sans Mono','Noto Sans Bengali',monospace;font-size:24px;line-height:1.6;color:#d6f5e6;white-space:pre-wrap}
pre .c{color:#7d8ba3}
.bottom{position:absolute;left:64px;right:64px;bottom:36px;display:flex;align-items:center;gap:20px;color:var(--muted);font-size:19px}
.bar{flex:1;height:8px;background:#22324f;border-radius:99px;overflow:hidden}
.bar i{display:block;height:100%%;background:linear-gradient(90deg,var(--acc),var(--acc2))}
""" % (W, H)


def code_html(code):
    out = []
    for line in code.split("\n"):
        if "#" in line:
            a, b = line.split("#", 1)
            out.append(html.escape(a) + '<span class="c">#' + html.escape(b) + "</span>")
        else:
            out.append(html.escape(line))
    return "\n".join(out)


def slide_html(s, label, progress):
    parts = []
    if s.get("cover"):
        parts.append(f'<h1 class="cover">{html.escape(s["title"])}</h1>')
        parts.append(f'<div class="sub">{html.escape(C.SUBTITLE)}</div>')
        items = "".join(f"<li><b>{bn(i)}</b>{html.escape(n)}</li>" for i, n in enumerate(s["toc"]))
        parts.append(f"<ol>{items}</ol>")
    else:
        parts.append(f'<h1>{html.escape(s["title"])}</h1>')
        if s.get("code"):
            parts.append(f'<pre>{code_html(s["code"])}</pre>')
        if s.get("bullets"):
            parts.append("<ul>" + "".join(f"<li>{html.escape(b)}</li>" for b in s["bullets"]) + "</ul>")
    return f"""<!doctype html><html lang="bn"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="top"><span class="chip">{html.escape(label)}</span><span class="brand">EagleEye · এথিক্যাল হ্যাকিং</span></div>
<div class="main">{''.join(parts)}</div>
<div class="bottom"><span>🎧 স্ক্রিন বন্ধ রেখেও শুনুন</span><div class="bar"><i style="width:{progress:.1f}%"></i></div></div>
</body></html>"""


def chapter_label(i, n, name):
    if i == 0:
        return "ভূমিকা"
    if i == n - 1:
        return "সারসংক্ষেপ"
    return f"অধ্যায় {bn(i)} / {bn(n - 2)} · {name}"


def fmt(t):
    t = int(round(t))
    return f"{t // 60:02d}:{t % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/media/ethical-hacking-audio-guide")
    ap.add_argument("--work", default=None, help="অস্থায়ী ফাইলের ডিরেক্টরি")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    work = Path(a.work or out / ".work"); work.mkdir(parents=True, exist_ok=True)
    cache = work / "tts"; cache.mkdir(exist_ok=True)
    (out / "chapters").mkdir(exist_ok=True)

    chapters = [dict(ch) for ch in C.CHAPTERS]
    toc = [ch["name"] for ch in chapters]
    cover = {"cover": True, "title": C.TITLE, "toc": toc,
             "say": f"{C.TITLE}। এই গাইডে যা থাকছে: " +
                    "। ".join(f"{'ভূমিকা' if i == 0 else 'অধ্যায় ' + bn(i) if i < len(toc) - 1 else 'শেষে'}, {re.sub(r'[A-Za-z/—:]+', '', n).strip(' ,')}"
                              for i, n in enumerate(toc)) + "।"}
    chapters[0] = {**chapters[0], "slides": [cover] + chapters[0]["slides"]}

    total_slides = sum(len(ch["slides"]) for ch in chapters)
    segs, chap_marks, t, k = [], [], 0.0, 0
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH") or next((c for c in ["/opt/pw-browsers/chromium"] if os.path.exists(c)), None)
        try:
            browser = p.chromium.launch()
        except Exception:
            browser = p.chromium.launch(executable_path=exe, args=["--headless", "--no-sandbox"])
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1.5)
        for ci, ch in enumerate(chapters):
            label = chapter_label(ci, len(chapters), ch["name"])
            cstart = t
            ch_wavs = []
            for s in ch["slides"]:
                k += 1
                print(f"[{k}/{total_slides}] {label} — {s['title']}", flush=True)
                wav = tts(s["say"], cache)
                d = duration(wav)
                png = work / f"s{k:02d}.png"
                page.set_content(slide_html(s, label, 100 * k / total_slides))
                page.evaluate("document.fonts.ready")
                page.screenshot(path=str(png))
                seg = work / f"s{k:02d}.mp4"
                run(["ffmpeg", "-y", "-loop", "1", "-framerate", "5", "-i", str(png), "-i", str(wav),
                     "-vf", f"scale={W*3//2}:{H*3//2},format=yuv420p", "-c:v", "libx264", "-tune", "stillimage",
                     "-preset", "medium", "-crf", "22", "-r", "5", "-c:a", "aac", "-b:a", "96k", "-ar", "44100",
                     "-t", f"{d:.3f}", "-shortest", str(seg)])
                segs.append(seg); ch_wavs.append(wav)
                s["_t"] = t
                t += duration(seg)
            chap_marks.append((cstart, t, ch["name"]))
            # অধ্যায় ভিত্তিক MP3
            lst = work / f"c{ci}.txt"
            lst.write_text("".join(f"file '{w.resolve()}'\n" for w in ch_wavs))
            slug = f"{ci:02d}"
            run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-b:a", "96k",
                 "-metadata", f"title={bn(ci)}. {ch['name']}", "-metadata", f"album={C.TITLE}",
                 "-metadata", f"track={ci + 1}", str(out / "chapters" / f"{slug}.mp3")])
        browser.close()

    # চ্যাপ্টার মেটাডেটা
    meta = work / "chapters.ffmeta"
    lines = [";FFMETADATA1", f"title={C.TITLE}", "artist=EagleEye Learning Hub", f"album={C.TITLE}"]
    for st, en, name in chap_marks:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(st * 1000)}", f"END={int(en * 1000)}", f"title={name}"]
    meta.write_text("\n".join(lines) + "\n")

    seglist = work / "segs.txt"
    seglist.write_text("".join(f"file '{s.resolve()}'\n" for s in segs))
    tmp = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(seglist), "-c", "copy", str(tmp)])
    run(["ffmpeg", "-y", "-i", str(tmp), "-i", str(meta), "-map", "0", "-map_metadata", "1", "-map_chapters", "1",
         "-c", "copy", "-movflags", "+faststart", str(out / "guide.mp4")])
    run(["ffmpeg", "-y", "-i", str(tmp), "-i", str(meta), "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
         "-c", "copy", "-movflags", "+faststart", str(out / "guide-audio.m4a")])
    run(["ffmpeg", "-y", "-i", str(tmp), "-i", str(meta), "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
         "-c:a", "libmp3lame", "-b:a", "96k", "-id3v2_version", "3", str(out / "guide-audio.mp3")])

    # লিখিত স্ক্রিপ্ট
    md = [f"# {C.TITLE}", "", f"_{C.SUBTITLE}_", "", f"মোট দৈর্ঘ্য: **{fmt(t)}**", "",
          "| ফাইল | কী জন্য |", "|---|---|",
          "| `guide.mp4` | ভিডিও: স্লাইড + বাংলা ভয়েস, চ্যাপ্টার মার্কারসহ |",
          "| `guide-audio.m4a` | স্ক্রিন বন্ধ রেখে শোনার অডিওবুক (চ্যাপ্টারসহ) |",
          "| `guide-audio.mp3` | একই অডিও, যেকোনো প্লেয়ারে |",
          "| `chapters/*.mp3` | প্রতিটি অধ্যায় আলাদা |", "", "## অধ্যায় সূচি", ""]
    for i, (st, en, name) in enumerate(chap_marks):
        md.append(f"- `{fmt(st)}` — {name} (`chapters/{i:02d}.mp3`)")
    md.append("")
    for ci, ch in enumerate(chapters):
        md += [f"## {bn(ci)}. {ch['name']}", ""]
        for s in ch["slides"]:
            md += [f"### `{fmt(s['_t'])}` {s['title']}", ""]
            if s.get("code"):
                md += ["```bash", s["code"], "```", ""]
            for b in s.get("bullets", []):
                md.append(f"- {b}")
            md += ["", f"> 🎧 {s['say']}", ""]
    (out / "script.md").write_text("\n".join(md))
    print(f"\nমোট দৈর্ঘ্য {fmt(t)} — আউটপুট: {out}")


if __name__ == "__main__":
    main()
