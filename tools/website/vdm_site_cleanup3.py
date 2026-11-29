"""One-off (2026-11-30): the content pages without upstream's names and benchmark claims; the
home page without its "Signed for" (store figures and quotes) section; upstream's changelog out of
docs/ (the help pages) into the repository root. Licence notices stay in NOTICE.md, ATTRIBUTION.md
and LICENSE.

    python -I tools/website/vdm_site_cleanup3.py
"""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
ME = '<a href="https://github.com/mikailhossenimran" translate="no">Mikail Hossain Imran</a> (<span translate="no">@mikailhossenimran</span>)'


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


edit("website/index.html", regexes=[
    (r'    <!-- Signed for: what the stores count.*?</section>\n\n?', ''),
])
edit("website/content/code-signing-policy.md", regexes=[
    (r'(\*\*Committers and reviewers:\*\* )<a href="https://github.com/anefzaoui" translate="no">Ahmed Nefzaoui</a> \(<span translate="no">@anefzaoui</span>\)', r'\1' + ME),
    (r'(\*\*Approvers:\*\* )<a href="https://github.com/anefzaoui" translate="no">Ahmed Nefzaoui</a> \(<span translate="no">@anefzaoui</span>\)', r'\1' + ME),
])
edit("website/content/faq.md", pairs=[
    ("VDM is made by Ahmed Nefzaoui, an independent developer,", "VDM is made by Mikail Hossain Imran, an independent developer,"),
    (", finished faster in [our benchmark](/benchmark.html), speaks 87 languages and has builds for Linux and macOS. IDM is the more mature product, refined over many years. See the full [comparison](/idm-alternative.html).",
     " and speaks 87 languages. IDM is the more mature product, refined over many years."),
])
edit("website/content/features/acceleration.md", regexes=[
    (r"## Measured, not claimed\n\n.*?raw data\.\n\n", ""),
])
edit("website/content/features/import-idm.md", pairs=[
    ("IDM is the more mature product, refined over many years. VDM finished faster in [our\nbenchmark](/benchmark.html): a 1 GiB file in 1.0 s against IDM 6.42's 5.5 s, both on one PC,\ndownloading from a test server on that PC (a loopback test). The [FAQ]",
     "IDM is the more mature product, refined over many years. The [FAQ]"),
])
edit("website/content/license.md", pairs=[
    ("Copyright © 2026 Ahmed Nefzaoui and contributors.",
     "Copyright © 2026 Mikail Hossain Imran. The notices of the code VDM builds on are in [NOTICE.md]({{REPO}}/blob/main/NOTICE.md)."),
    ("| The VDM logo and app icon | Ahmed Nefzaoui, made with ChatGPT image generation | Part of VDM |",
     "| The VDM logo and app icon | Mikail Hossain Imran | Part of VDM |"),
])
edit("website/content/privacy.md", pairs=[
    ("free, open-source software made by Ahmed Nefzaoui and contributors.", "free, open-source software made by Mikail Hossain Imran."),
])
edit("website/content/terms.md", pairs=[
    ("are made by Ahmed Nefzaoui and contributors (\"we\").", "are made by Mikail Hossain Imran (\"we\")."),
    ("including the comparisons and benchmark figures, which are documented with their methods and raw data, but",
     "including the comparisons, but"),
])

# Upstream's changelog: kept in the repository (credit), not published as a help page.
subprocess.run(["git", "mv", "docs/upstream-changelog.md", "UPSTREAM-CHANGELOG.md"], cwd=ROOT, check=True)
edit("CHANGELOG.md", pairs=[("[docs/upstream-changelog.md](docs/upstream-changelog.md)", "[UPSTREAM-CHANGELOG.md](UPSTREAM-CHANGELOG.md)")])
print("moved docs/upstream-changelog.md -> UPSTREAM-CHANGELOG.md")
