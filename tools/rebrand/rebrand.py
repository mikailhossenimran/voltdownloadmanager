#!/usr/bin/env python3
"""Rebrand an upstream Mister Download Manager tree into Volt Download Manager (VDM).

VDM is a GPL-3.0 fork of Mister Download Manager by Ahmed Nefzaoui
(https://github.com/anefzaoui/misterdownloadmanager). This script is re-runnable: after
merging new upstream commits, run it again from the repository root:

    python tools/rebrand/rebrand.py            # rewrite files + rename paths
    python tools/rebrand/rebrand.py --dry-run  # only count what would change

It replaces names and identifiers only. Upstream copyright lines are kept (GPL requires it);
VDM's own notice is added next to them by hand-edited files (NOTICE.md, build.rs, the .iss).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

NEW_REPO = "mikailhossenimran/voltdownloadmanager"
NEW_SITE = "vdm.mikaillab.com"

# Ordered: longest / most specific first. (pattern, replacement, is_regex)
RULES: list[tuple[str, str, bool]] = [
    # Chrome extension: VDM's own key (private half outside the repo) and the id it gives
    ("MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA7cH/G9UJ3dVEuG290lFBuVoSaGysWGwchytUKOb3EQAgRyV8AOF7HkzfHZnEtppceD+7E8DrEhn8n5SsC5oEOzSJEo3fd3bL8NtKOaJhso5FfIA4jsp5xBQl1mghJQqQcZuJe5H2atrf64dIJHN1FUEFXrY/vOmOdG7AYntdUmOd6eUJwA+jCvPdQCwOd3IeJ0gJl6exg2xAZeCgB/Ps0mqrApspnuLwpEllaiApMbQOrYh3SeYpI2cfJnHaYWYrSNl7i8Wu8mtNA1nKyKnQxZlOktU4mDtvtSRWdfSCm7rApzKByGbBLqbX+DB3dqxaWFnSb43Aa+hscVvlRhSuLwIDAQAB",
     "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA5nXelHq8S+zh9zfJj6xfMsQyrMrBXaC9AQ/JmqdVx8SLpg4wkleOVg05W1C/h+S0qDWGWv88n+u06/MrxwcUh5Ng22BtX7sfUOeHU2oC/7rg63Q57pblEjxWWDZpdZn6546P/0b2nZqh78F+PSLohukYmboHNiyBhUPDWKNMXtnX7lwIUaTFog8cV6o+f0MJihEtwwdcpVlNbG3Lq5Ljrk2o5JyoGDqpi9/lPwV9gsrkQux2gJNjfOMYPIT4OZ0oQpvY4U6yykEvRxvC8ukU0cTj7pO++WrGo0k1w2ggqLeaREU7qiHLZ3wNzfcsis+aGhyTsuICEFVnVb9x5FfMdwIDAQAB", False),
    ("ejoleppdfgjdndddcjoehopknmlglojp", "nohbbkcmjcipcgehinijiolbcpjopjnc", False),
    # Release signing key fingerprint (the key itself: crates/tools/keys/vdm-release.asc)
    ("5826D399249DE856EA087D802E293C28E8A69D74", "9BCF08519A966D0A2463CA44B955B5CB8D346786", False),
    ("5826 D399 249D E856 EA08 7D80 2E29 3C28 E8A6 9D74", "9BCF 0851 9A96 6D0A 2463 CA44 B955 B5CB 8D34 6786", False),
    ("MDM_RELEASE_KEY", "VDM_RELEASE_KEY", False),
    # Repository, bundle and reverse-DNS ids
    ("io.github.anefzaoui.misterdownloadmanager", "io.github.mikailhossenimran.voltdownloadmanager", False),
    ("anefzaoui/misterdownloadmanager", NEW_REPO, False),
    ("raw.githubusercontent.com/anefzaoui/", "raw.githubusercontent.com/mikailhossenimran/", False),
    ("AhmedNefzaoui.MisterDownloadManager", "MikaiL.VoltDownloadManager", False),
    # Website and service hosts
    ("ratings.misterdownloadmanager.com", f"ratings.{NEW_SITE}", False),
    # The site's host written as a regex (dots escaped), in JS and Rust patterns
    (r"misterdownloadmanager\.com", r"vdm\.mikaillab\.com", False),
    ("www.misterdownloadmanager.com", NEW_SITE, False),
    ("@misterdownloadmanager.com", "@voltdownloadmanager.mikaillab.com", False),
    ("misterdownloadmanager.com", NEW_SITE, False),
    ("com.misterdownloadmanager", "com.voltdownloadmanager", False),
    # Product name, every spelling
    ("Mister Download Manager", "Volt Download Manager", False),
    ("Mister download manager", "Volt download manager", False),
    ("mister download manager", "volt download manager", False),
    ("MISTER DOWNLOAD MANAGER", "VOLT DOWNLOAD MANAGER", False),
    ("MisterDownloadManager", "VoltDownloadManager", False),
    ("misterdownloadmanager", "voltdownloadmanager", False),
    ("MISTERDOWNLOADMANAGER", "VOLTDOWNLOADMANAGER", False),
    ("mister-download-manager", "volt-download-manager", False),
    ("mister_download_manager", "volt_download_manager", False),
    ("Mister-Download-Manager", "Volt-Download-Manager", False),
    ("Mister DM", "Volt DM", False),
    # The name broken over two lines (Markdown, comments)
    (r"Mister(\s+)Download(\s+)Manager", r"Volt\1Download\2Manager", True),
    ("Mister%20Download%20Manager", "Volt%20Download%20Manager", False),
    ("Mister+Download+Manager", "Volt+Download+Manager", False),
    # Short name and identifiers: MDM / mdm / Mdm as a token. A token may be followed by
    # _ - . digits or an s/'s, never by other letters (so "MDMX" or "mdma" stay). It may also
    # follow an escape inside a string literal (\n, \t, \r, \0).
    (r"(?:(?<![A-Za-z0-9])|(?<=\\[ntr0]))MDM(?=s\b|[^A-Za-z]|$)", "VDM", True),
    (r"(?:(?<![A-Za-z0-9])|(?<=\\[ntr0]))Mdm(?=[^a-z]|$)", "Vdm", True),
    (r"(?:(?<![A-Za-z0-9])|(?<=\\[ntr0]))mdm(?=s\b|[^a-z]|$)", "vdm", True),
    # Menu access keys: upstream's "&MDM" / "&Mister" used M; keep M so no menu gets two
    # items on one key (app.rs access_key_tests).
    (r"(?<=[\s\"'])&VDM(?![\w.(])", "VD&M", True),
    ("&Volt Download Manager", "Volt Download &Manager", False),
    # The installer's and the website's word for the owner, where it names the product's maker
    ("AppPublisher=Ahmed Nefzaoui", "AppPublisher=MikaiL", False),
    ("VersionInfoCompany=Ahmed Nefzaoui", "VersionInfoCompany=MikaiL", False),
]

COMPILED = [(re.compile(p) if rx else None, p, r) for p, r, rx in RULES]

# Never rewritten: the licence, third-party notices, lock/binary data, VCS internals,
# and this script.
SKIP_DIRS = {".git", "target", "node_modules", "rebrand", "__pycache__"}
SKIP_FILES = {"LICENSE", "NOTICE.md", "Cargo.lock", "UPSTREAM-CHANGELOG.md"}
TEXT_EXT = {
    ".rs", ".toml", ".md", ".txt", ".json", ".js", ".mjs", ".cjs", ".ts", ".html", ".htm",
    ".css", ".py", ".ps1", ".psm1", ".sh", ".bash", ".bat", ".cmd", ".iss", ".tsv", ".csv",
    ".yml", ".yaml", ".xml", ".plist", ".svg", ".desktop", ".in", ".nsi", ".rc", ".manifest",
    ".swift", ".m", ".h", ".c", ".cmake", ".cfg", ".ini", ".spec", ".service", ".po", ".pot",
    ".ftl", ".properties", ".webmanifest", ".xsd", ".conf", ".gitignore", ".gitattributes",
    ".lock", ".env", ".1", ".appdata", ".metainfo", ".entitlements", ".storyboard", ".strings",
    ".pbxproj", ".xcconfig", ".sql", ".kt", ".gradle", ".pro", ".dockerfile", "",
}
NAMED = {"Dockerfile", "Makefile", "CMakeLists.txt", "PKGBUILD", ".editorconfig"}


def rewrite(text: str) -> tuple[str, int]:
    n = 0
    for rx, pat, rep in COMPILED:
        if rx is None:
            c = text.count(pat)
            if c:
                text = text.replace(pat, rep)
                n += c
        else:
            text, c = rx.subn(rep, text)
            n += c
    return text, n


def tracked_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
    files = [ROOT / p for p in out.stdout.decode("utf-8").split("\0") if p]
    # Also untracked, not ignored files (new ones made since the last commit)
    out = subprocess.run(["git", "ls-files", "-z", "--others", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, check=True)
    files += [ROOT / p for p in out.stdout.decode("utf-8").split("\0") if p]
    return files


def is_text(path: Path) -> bool:
    if path.name in SKIP_FILES:
        return False
    if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
        return False
    return path.suffix.lower() in TEXT_EXT or path.name in NAMED


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    total = changed = 0
    for f in tracked_files():
        if not f.is_file() or not is_text(f):
            continue
        try:
            raw = f.read_bytes()
            text = raw.decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        new, n = rewrite(text)
        if n:
            total += n
            changed += 1
            if not args.dry_run:
                # keep the file's own newlines: we decoded without translation
                f.write_bytes(new.encode("utf-8"))
    print(f"contents: {total} replacements in {changed} files")

    # Rename paths (deepest first so parents move last)
    renames = 0
    paths = sorted({p for f in tracked_files() for p in [f, *f.parents] if ROOT in p.parents},
                   key=lambda p: len(p.parts), reverse=True)
    for p in paths:
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        new_name, n = rewrite(p.name)
        if n and new_name != p.name and p.exists():
            renames += 1
            if not args.dry_run:
                target = p.with_name(new_name)
                r = subprocess.run(["git", "mv", "-k", str(p), str(target)], cwd=ROOT)
                if not target.exists():
                    os.replace(p, target)
    print(f"paths: {renames} renamed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
