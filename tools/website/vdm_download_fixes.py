"""One-off: website/download.html without upstream's Linux/macOS builds, store listings, WinGet,
SourceForge mirror and release key. Each replacement must match exactly once.

    python -I tools/website/vdm_download_fixes.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
f = ROOT / "website" / "download.html"
t = f.read_bytes().decode("utf-8")

PAIRS = [
    ("— free for Windows, macOS and Linux</title>", "— free for Windows</title>"),
    ("Windows installer and portable zip, macOS .dmg and Linux AppImage, .deb and .rpm, plus the browser extension.",
     "Windows installer and portable zip, plus the browser extension."),
    ('content="Free for Windows and Linux, with macOS to try. Installer, portable zip and the browser extension.">',
     'content="Free for Windows 10 and 11. Installer, portable zip and the browser extension.">'),
    ("<small>cargo build, on Windows, macOS or Linux</small>", "<small>cargo build, on Windows</small>"),
    # The extension: comes with the app until it is in the stores.
    ("""      <p><b>Firefox</b> (and Zen, LibreWolf): one click from its add-ons store, and Firefox keeps it up to date.</p>
      <div class="store-act"><!--@amo--></div>
      <p><b>Chrome, Edge, Brave, Opera and Vivaldi</b>: one click from the Chrome Web Store, and the browser keeps it up to date. Edge first asks to allow extensions from other stores.</p>
      <div class="store-act"><!--@cws--></div>
      <!--@stores-asof-->
      <p>Can't use a store? It comes with the app,""",
     """      <p>It isn't in the browsers' stores yet. It comes with the app,"""),
    ("<li>Pick your language and keep <b>Set up browser integration</b> ticked.</li>",
     "<li>Keep <b>Browser integration</b> ticked (untick <b>Open .torrent files and magnet links</b> if another program should keep them).</li>"),
    ("""<li><b>macOS 11</b> or later on Apple Silicon or Intel (experimental).</li>
        <li><b>Linux</b> on {{LINUX_CPUS}} with a desktop session, X11 or Wayland.</li>
""", ""),
    ("""        <div><dt><a href="{{CWS}}">Chrome Web Store</a></dt><dd>The browser extension, for Chrome, Edge, Brave, Opera and Vivaldi</dd></div>
        <div><dt><a href="{{AMO}}">Firefox Add-ons</a></dt><dd>The browser extension for Firefox</dd></div>
        <div><dt><a href="#winget">WinGet</a></dt><dd>Installs the setup from GitHub Releases</dd></div>
        <div><dt><a href="{{SOURCEFORGE}}">SourceForge mirror</a></dt><dd>An automatic, exact copy of the GitHub releases (with SourceForge's ads around it)</dd></div>
""", ""),
    ("<p>Community packages, such as the AUR and Nix ones, are made by volunteers, not by us: <a href=\"/press.html#available-on\">see which ones</a>. Copies on other download sites,",
     "<p>Copies on other download sites,"),
    ("on macOS and Linux with <code>shasum -a 256 file</code>. It must match", "It must match"),
    ("<code>5826 D399 249D E856 EA08 7D80 2E29 3C28 E8A6 9D74</code>", "<code>9BCF 0851 9A96 6D0A 2463 CA44 B955 B5CB 8D34 6786</code>"),
    ('<p>Every file is built from the public source by GitHub Actions; the build logs are on <a href="{{REPO}}/actions">GitHub</a>.</p>',
     '<p>Every file is built from the public source, tagged on <a href="{{REPO}}">GitHub</a> for each release.</p>'),
]
for old, new in PAIRS:
    n = t.count(old)
    if n != 1:
        raise SystemExit(f"download.html: expected 1, found {n}: {old[:80]!r}")
    t = t.replace(old, new)

REGEXES = [
    (r'          <li class="service os-card" id="macos".*?</li>\n          <li class="service os-card" id="linux".*?</li>\n', ""),
    (r'      <p id="winget">.*?</code></pre>\n', ""),
    (r'      <h2 id="linux-mac">On Linux or a Mac</h2>.*?</p>\n(?=\n      <h2>What you need</h2>)', ""),
]
for pat, new in REGEXES:
    t, n = re.subn(pat, new, t, flags=re.S)
    if n != 1:
        raise SystemExit(f"download.html: regex matched {n}: {pat[:70]!r}")
f.write_bytes(t.encode("utf-8"))
print("fixed website/download.html")
