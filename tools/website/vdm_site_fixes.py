"""One-off: takes upstream's claims that aren't VDM's out of the hand-written pages
(website/index.html, website/download.html). Each replacement must match exactly once.

    python -I tools/website/vdm_site_fixes.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]


def fix(path: str, pairs: list[tuple[str, str]], regexes: list[tuple[str, str]] = ()) -> None:
    f = ROOT / path
    t = f.read_bytes().decode("utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected 1 match, found {n}: {old[:70]!r}")
        t = t.replace(old, new)
    for pat, new in regexes:
        t, n = re.subn(pat, new, t, flags=re.S)
        if n != 1:
            raise SystemExit(f"{path}: regex matched {n}: {pat[:70]!r}")
    f.write_bytes(t.encode("utf-8"))
    print("fixed", path)


fix("website/index.html", [
    ("Free, open-source download manager for Windows and Linux, with macOS to try. The IDM layout you know, 5× faster in our local benchmark: every connection at once,",
     "Free, open-source download manager for Windows 10 and 11. The IDM layout you know: every connection at once,"),
    (',"sameAs":["https://github.com/mikailhossenimran/voltdownloadmanager","https://chromewebstore.google.com/detail/volt-download-manager/nohbbkcmjcipcgehinijiolbcpjopjnc","https://addons.mozilla.org/firefox/addon/volt-download-manager/"]}',
     ',"sameAs":["https://github.com/mikailhossenimran/voltdownloadmanager"]}'),
    ('          <p class="wb-fine">For <a href="/download.html#linux"><svg class="os-ico" aria-hidden="true"><use href="#os-linux"/></svg>Linux</a> too, and <a href="/download.html#macos"><svg class="os-ico" aria-hidden="true"><use href="#os-macos"/></svg>macOS</a> to try.</p>\n',
     '          <p class="wb-fine">For Windows 10 and 11 · based on <a href="https://github.com/anefzaoui/misterdownloadmanager">Mister Download Manager</a></p>\n'),
    ('<p class="wb-stores">Browser extension: <a class="wb-amo" href="{{AMO}}"><img src="/assets/browsers/firefox.png" width="16" height="16" alt="">Add to Firefox</a> <a class="wb-amo" href="{{CWS}}"><img src="/assets/browsers/chrome.png" width="16" height="16" alt="">Add to Chrome</a>, for Edge, Brave and Opera too.',
     '<p class="wb-stores">Browser extension: comes with the app, for'),
    ('''          <li class="service os-card" data-os="macos"''', '''          <!--VDM-CUT-START--><li class="service os-card" data-os="macos"'''),
    ('''Download the AppImage</a>
          </li>''', '''Download the AppImage</a>
          </li><!--VDM-CUT-END-->'''),
    ('The browser extension, from the browsers\' own stores: the Chrome Web Store\'s is for Edge, Brave, Opera and Vivaldi too. It also comes with the app and as <a href="{{FILE_CHROMIUM}}">its own download</a>, to add by hand. Every file is built from the public source by GitHub Actions and listed with its SHA-256 checksum.',
     'The browser extension comes with the app (Chrome, Edge, Brave, Opera, Vivaldi and Firefox) and as <a href="{{FILE_CHROMIUM}}">its own download</a>, to add by hand. Every file is built from the public source and listed with its SHA-256 checksum, signed with VDM\'s release key.'),
    ('<b>Chrome</b><small>Google · <a href="{{CWS}}">Add to Chrome</a></small>', '<b>Chrome</b><small>Google</small>'),
    ('<b>Firefox</b><small>Mozilla · <a href="{{AMO}}">Add to Firefox</a></small>', '<b>Firefox</b><small>Mozilla</small>'),
    ('<li id="s2">Our benchmark: IDM 6.42 (licensed copy) and VDM on the same PC,',
     '<li id="s2">The benchmark Mister Download Manager published, whose download engine VDM uses unchanged: IDM 6.42 (licensed copy) and that engine on the same PC,'),
    ('<td>Windows 10/11 and Linux; macOS to try</td><td>Windows<sup>', '<td>Windows 10/11</td><td>Windows<sup>'),
    ('is a free, open-source download manager for Windows 10 and 11 and Linux, with builds for macOS to try. It looks and works like Internet Download Manager (IDM), but it is free (GPL-3.0), downloaded a 1 GiB file 5.4 times faster than IDM 6.42 in our published benchmark (a loopback test, from a server on the same PC),',
     'is a free, open-source download manager for Windows 10 and 11, based on Mister Download Manager. It looks and works like Internet Download Manager (IDM), but it is free (GPL-3.0), its engine downloaded a 1 GiB file 5.4 times faster than IDM 6.42 in Mister Download Manager\'s published benchmark (a loopback test, from a server on the same PC),'),
    ('<div><dt>Systems</dt><dd>Windows 10/11 and Linux; macOS to try</dd></div>', '<div><dt>Systems</dt><dd>Windows 10/11</dd></div>'),
    ('<span><b>Built by GitHub Actions</b><small>never on someone\'s laptop</small></span>',
     '<span><b>Signed releases</b><small>checked against VDM\'s release key</small></span>'),
    ('<a href="{{REPO}}/actions">', '<a href="{{REPO}}/releases">'),
    ('It\'s written from scratch in Rust and contains none of IDM\'s code or artwork.',
     'It\'s written in Rust (VDM is based on Mister Download Manager) and contains none of IDM\'s code or artwork.'),
    ('through the extension, from <a href="{{AMO}}">Firefox\'s add-ons store</a> and <a href="{{CWS}}">the Chrome Web Store</a>.',
     'through the extension that comes with the app.'),
    ('<details><summary>Mac or Linux?</summary><p>Yes: every release has an AppImage, .deb, .rpm and .tar.gz for Linux and a .dmg for Apple Silicon and Intel Macs. Linux is supported, checked on four desktops (GNOME, KDE Plasma, Xfce and Cinnamon); macOS is still experimental. <a href="/faq/systems.html">More</a></p></details>',
     '<details><summary>Mac or Linux?</summary><p>Not yet: VDM is released for Windows 10 and 11 only for now.</p></details>'),
], [
    # The film (upstream's YouTube ad) and the Sponsors band go.
    (r'\n    <!-- The film:.*?</section>\n', '\n'),
    (r'\n    <!-- Support: the creator\'s GitHub Sponsors page.*?</section>\n', '\n'),
    (r'<!--VDM-CUT-START-->.*?<!--VDM-CUT-END-->\n?', ''),
])
