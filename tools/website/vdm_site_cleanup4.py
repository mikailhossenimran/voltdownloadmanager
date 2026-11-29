"""One-off (2026-11-30, the owner's choices): no GitHub button in the site's header; the browser
extension's download as a real button, at a fixed address (the newest, like the installer's).

    python -I tools/website/vdm_site_cleanup4.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

EXT_BTN = ('<a class="btn btn-go ext-dl" href="{{FILE_CHROMIUM}}" download>'
           '<svg class="os-ico" aria-hidden="true"><use href="#i-code"/></svg> Download the browser extension</a>')


def edit(path, pairs):
    f = ROOT / path
    t = f.read_bytes().decode("utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected 1, found {n}: {old[:80]!r}")
        t = t.replace(old, new)
    f.write_bytes(t.encode("utf-8"))
    print("edited", path)


edit("tools/website/build.py", [
    ('        <a class="icon-btn top-gh" href="{REPO}" aria-label="Volt Download Manager on GitHub" title="GitHub"><svg aria-hidden="true"><use href="#i-github"/></svg></a>\n', ''),
    ('            <a href="{REPO}">GitHub</a>\n', ''),
    ('    "chromium": f"{RELEASE}-extension-chromium.zip",', '    "chromium": f"{DL}/VoltDownloadManager-extension-chromium.zip",'),
])
edit("website/download.html", [
    ("      <p>It isn't in the browsers' stores yet. It comes with the app, in its <code>extension</code> folder, and <a href=\"{{FILE_CHROMIUM}}\">as its own download</a> for Chromium browsers (<code>.zip</code>: unzip, then <b>Load unpacked</b> on the browser's extensions page with Developer mode on).",
     f"      <p class=\"ext-act\">{EXT_BTN}<small>For Chrome, Edge, Brave, Opera and Vivaldi · .zip</small></p>\n"
     "      <p>Unzip it, open your browser's extensions page (<code>chrome://extensions</code>), turn on <b>Developer mode</b> and choose <b>Load unpacked</b>, then pick the unzipped folder. The extension also comes with the app, in its <code>extension</code> folder. It will be in the Chrome Web Store soon."),
])
edit("website/index.html", [
    ('<p class="services-note">The browser extension comes with the app (Chrome, Edge, Brave, Opera, Vivaldi and Firefox) and as <a href="{{FILE_CHROMIUM}}">its own download</a>, to add by hand.',
     f'<p class="ext-act">{EXT_BTN}</p>\n          <p class="services-note">The browser extension for Chrome, Edge, Brave, Opera and Vivaldi (it also comes with the app): unzip it and add it with <b>Load unpacked</b>.'),
])
css = ROOT / "website" / "styles.css"
s = css.read_bytes().decode("utf-8")
assert ".ext-act" not in s
css.write_bytes((s.rstrip("\n") + """

/* VDM: the browser extension's own download, as a button. */
.ext-act { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin: 14px 0; }
.ext-act small { font-size: 13px; opacity: .8; }
.ext-dl { gap: 8px; }
""").encode("utf-8"))
print("appended styles.css")
