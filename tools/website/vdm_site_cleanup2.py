"""One-off (2026-11-30, the owner's choices): the home page's first screen laid out like the
product page on mikaillab.com (icon + LIVE NOW, title, summary, two pill buttons; the window in
a framed panel beside it); the download button's link is the fixed newest-installer address;
upstream's names and upstream's benchmark claims leave the pages (the benchmark, IDM-alternative,
press and contributors pages are no longer built). The licence notices stay in NOTICE.md,
ATTRIBUTION.md and LICENSE, as the GPL requires.

    python -I tools/website/vdm_site_cleanup2.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]


def edit(path, pairs=(), regexes=()):
    f = ROOT / path
    t = f.read_bytes().decode("utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected 1, found {n}: {old[:80]!r}")
        t = t.replace(old, new)
    for pat, new in regexes:
        t, n = re.subn(pat, new, t, flags=re.S)
        if n != 1:
            raise SystemExit(f"{path}: regex matched {n}: {pat[:80]!r}")
    f.write_bytes(t.encode("utf-8"))
    print("edited", path)


HERO = '''    <!-- The first screen, laid out like the product page on mikaillab.com. -->
    <section class="pdp-hero" id="top">
      <div class="wrap pdp-grid">
        <div class="pdp-copy">
          <div class="pdp-badges">
            <img src="/assets/logo-64.png" width="52" height="52" alt="">
            <span class="pdp-live">Live now</span>
          </div>
          <h1 class="pdp-title">Volt Download Manager</h1>
          <p class="pdp-sum">VDM splits every download into parts fetched at the same time, resumes after any crash or dropped connection, and catches downloads and videos straight from your browser. Torrents, magnet links, queues and a scheduler are built in, all in the classic download-manager window, in 87 languages. Free and open source.</p>
          <div class="pdp-act">
            <a class="pdp-btn pdp-btn-go" href="{{FILE_SETUP}}">Download installer <span aria-hidden="true">↓</span></a>
            <a class="pdp-btn pdp-btn-line" href="/download.html">All files &amp; extension <span aria-hidden="true">→</span></a>
            <span class="pdp-plat">Windows 10 / 11 · v{{VERSION}}</span>
          </div>
        </div>
        <div class="pdp-mock" data-tilt>
          <div class="pdp-dots" aria-hidden="true"><span></span><span></span><span></span></div>
          <figure class="pdp-shot" data-lightbox>
            <img class="for-light" src="/assets/screens/main-light.webp" width="930" height="500" fetchpriority="high" alt="Volt Download Manager's main window in day mode: web and torrent downloads in one list, with categories, sizes, progress, speeds and dates.">
            <img class="for-dark" src="/assets/screens/main-dark.webp" width="930" height="500" alt="Volt Download Manager's main window in night mode: web and torrent downloads in one list.">
          </figure>
          <div class="pdp-foot" translate="no"><span>VOLT_DOWNLOAD_MANAGER</span><span>v{{VERSION}}</span></div>
        </div>
      </div>
    </section>
'''

CSS = '''
/* ---- VDM: the first screen, laid out like the product page on mikaillab.com ---------------- */
.pdp-hero { padding: clamp(40px, 6vw, 88px) 0 clamp(36px, 5vw, 72px); color: var(--on-board); }
.pdp-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.08fr); gap: clamp(28px, 5vw, 72px); align-items: center; }
.pdp-badges { display: flex; align-items: center; gap: 16px; margin-bottom: 18px; }
.pdp-badges img { width: 52px; height: 52px; border-radius: 12px; }
.pdp-live {
  display: inline-block; padding: 5px 14px; border-radius: 999px; font-family: var(--mono); font-size: 11.5px;
  font-weight: 700; letter-spacing: 1.6px; text-transform: uppercase; color: #0b3d16; background: #c9f5cf;
}
.pdp-title { margin: 0 0 14px; font-size: clamp(34px, 4.8vw, 60px); font-weight: 850; font-stretch: 80%; line-height: 1.04; letter-spacing: -.015em; }
.pdp-sum { max-width: 48ch; margin: 0 0 26px; font-size: 16.5px; line-height: 1.8; color: var(--on-board-2, rgba(255, 255, 255, .86)); }
.pdp-act { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }
.pdp-btn {
  display: inline-flex; align-items: center; gap: 8px; padding: 14px 28px; border-radius: 999px;
  font-size: 15px; font-weight: 650; text-decoration: none; transition: background .15s, transform .15s;
}
.pdp-btn:active { transform: translateY(1px); }
.pdp-btn-go { background: var(--go); color: var(--go-ink); box-shadow: 0 12px 34px -10px rgba(0, 0, 0, .45); }
.pdp-btn-go:hover { background: var(--go-hover); }
.pdp-btn-line { color: var(--on-board); box-shadow: inset 0 0 0 1.5px color-mix(in srgb, var(--on-board) 55%, transparent); }
.pdp-btn-line:hover { background: color-mix(in srgb, var(--on-board) 12%, transparent); }
.pdp-plat { font-family: var(--mono); font-size: 12.5px; color: var(--on-board-2, rgba(255, 255, 255, .75)); }
.pdp-mock {
  padding: 16px; border-radius: 16px; background: color-mix(in srgb, var(--paper) 94%, transparent);
  border: 1px solid color-mix(in srgb, var(--on-board) 22%, transparent); box-shadow: var(--shadow-lift);
  transition: transform .25s ease;
}
.pdp-dots { display: flex; gap: 6px; margin-bottom: 12px; }
.pdp-dots span { width: 10px; height: 10px; border-radius: 50%; background: var(--line); }
.pdp-shot { margin: 0; overflow: hidden; border-radius: 12px; border: 1px solid var(--line); }
.pdp-shot img { display: block; width: 100%; height: auto; }
.pdp-foot { display: flex; justify-content: space-between; margin-top: 12px; font-family: var(--mono); font-size: 11px; color: var(--ink-3, #6b7280); }
@media (max-width: 900px) {
  .pdp-grid { grid-template-columns: minmax(0, 1fr); }
  .pdp-mock { order: 2; }
}
@media (prefers-reduced-motion: reduce) { .pdp-mock { transition: none; } }
'''

JS = '''
// VDM: the first screen's window panel tilts a little toward the pointer (as on mikaillab.com).
(function () {
  var el = document.querySelector("[data-tilt]");
  if (!el || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var max = 8;
  el.addEventListener("pointermove", function (e) {
    var r = el.getBoundingClientRect();
    var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    el.style.transform = "perspective(1000px) rotateX(" + (-y * max).toFixed(2) + "deg) rotateY(" + (x * max).toFixed(2) + "deg)";
  });
  el.addEventListener("pointerleave", function () { el.style.transform = ""; });
})();
'''

# ---- index.html --------------------------------------------------------------------------------
edit("website/index.html", pairs=[
    ('<tr><th scope="row">1 GiB over a fast link</th>', '<!--VDM-CUT1--><tr><th scope="row">1 GiB over a fast link</th>'),
    ('<tr><th scope="row">Torrents and magnet links</th>', '<!--/VDM-CUT1--><tr><th scope="row">Torrents and magnet links</th>'),
    ('<a class="text-link" href="/idm-alternative.html">VDM as an IDM alternative</a>', ''),
    ('<p class="stamp closing-stamp"><b>Delivered</b><span>1 GiB in 1.01 s</span></p>',
     '<p class="stamp closing-stamp"><b>Free</b><span>for everyone</span></p>'),
], regexes=[
    (r'    <!-- The parcel: the real window.*?</section>\n', HERO),
    (r'    <!-- Tracking: the benchmark.*?</section>\n\n?', ''),
    (r'<!--VDM-CUT1-->.*?<!--/VDM-CUT1-->', ''),
    (r'            <li id="s2">.*?</li>\n', ''),
    (r'(<p><strong>Volt Download Manager \(VDM\)</strong> is a free, open-source download manager for Windows 10 and 11)[^<]*?(?:<[^>]+>[^<]*?)*?(and also downloads torrents)',
     r'\1. It looks and works like Internet Download Manager (IDM), but it is free (GPL-3.0), \2'),
    (r"It's written in Rust \(VDM is based on Volt Download Manager\) and contains", "It's written in Rust and contains"),
])

# ---- build.py ----------------------------------------------------------------------------------
edit("tools/website/build.py", pairs=[
    ('    build_templated("benchmark.html", "/benchmark.html", "bench", "0.8")\n', ''),
    ('    build_templated("idm-alternative.html", "/idm-alternative.html", "compare", "0.9")\n', ''),
    ('    build_contributors()\n', ''),
    ('    build_press()\n', ''),
    ('    ("Benchmark", "/benchmark.html", "bench"),\n', ''),
    ('            <li><a href="/download.html#macos">macOS</a></li>\n            <li><a href="/download.html#linux">Linux</a></li>\n', ''),
    ('            <li><a href="/benchmark.html">Benchmark</a></li>\n            <li><a href="/idm-alternative.html">Free IDM alternative</a></li>\n', ''),
    ('            <li><a href="{REPO}/releases">Releases</a></li>\n', ''),
    ('            <li><a href="/contributors.html">Contributors</a></li>\n            <li><a href="/press.html">Press and mentions</a></li>\n', ''),
    ('Free, open source and written in Rust, based on Volt Download Manager.</p>', 'Free, open source and written in Rust.</p>'),
    ('        <p>© {year} Mikail Hossain Imran · based on <a href="https://github.com/mikailhossenimran/voltdownloadmanager">Volt Download Manager</a> © Ahmed Nefzaoui and contributors</p>',
     '        <p>© {year} Mikail Hossain Imran</p>'),
    ("            f'<div><dt>Delivery</dt><dd><a href=\"/benchmark.html\">1 GiB in 1.0 s</a> <small>IDM: 5.5 s</small> <small class=\"wb-note\">local test server</small></dd></div>'\n", ''),
    # The download buttons: the fixed newest-installer address.
    ('    "setup": f"{RELEASE}-setup.exe",', '    "setup": f"{DL}/VoltDownloadManager-setup.exe",'),
])

# ---- styles, script ----------------------------------------------------------------------------
for name, add, mark in (("styles.css", CSS, "pdp-hero"), ("main.js", JS, "data-tilt")):
    f = ROOT / "website" / name
    s = f.read_bytes().decode("utf-8")
    assert mark not in s
    f.write_bytes((s.rstrip("\n") + "\n" + add).encode("utf-8"))
    print("appended", name)

# The pages no longer built.
for p in ("website/benchmark.html", "website/idm-alternative.html"):
    (ROOT / p).unlink()
    print("removed", p)
