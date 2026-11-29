"""One-off: the website's download links and version come from VDM's releases on Cloudflare R2
(https://dl.mikaillab.com/vdm/latest.json, GitHub's release shape) instead of GitHub Releases,
and the split button's menu lists only what VDM ships (Windows).

    python -I tools/website/vdm_r2_links.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
f = ROOT / "tools" / "website" / "build.py"
t = f.read_bytes().decode("utf-8")

PAIRS = [
    ('LATEST = github(f"repos/{REPO.split(\'github.com/\')[1]}/releases/latest") or {}',
     '''# VDM: releases live on Cloudflare R2, not GitHub Releases (tools/release/release-vdm.sh writes
# latest.json in GitHub's release shape: tag_name, assets[].name/size/browser_download_url).
DL = "https://dl.mikaillab.com/vdm"


def r2_latest() -> dict:
    try:
        req = urllib.request.Request(f"{DL}/latest.json", headers={"User-Agent": "vdm-site-build"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except Exception as e:  # noqa: BLE001 — the site builds without it, as offline
        print(f"{DL}/latest.json: {e}", file=sys.stderr)
        return {}


LATEST = r2_latest()'''),
    ('            "error: the latest release couldn\'t be read from GitHub (see above), so the site "',
     '            "error: the latest release couldn\'t be read from dl.mikaillab.com (see above), so the site "'),
    ('RELEASE = f"{REPO}/releases/download/v{VERSION}/VoltDownloadManager-{VERSION}"',
     'RELEASE = f"{DL}/v{VERSION}/VoltDownloadManager-{VERSION}"'),
    ('    "sums": f"{REPO}/releases/download/v{VERSION}/SHA256SUMS.txt",\n    "sums_sig": f"{REPO}/releases/download/v{VERSION}/SHA256SUMS.txt.sig",',
     '    "sums": f"{DL}/v{VERSION}/SHA256SUMS.txt",\n    "sums_sig": f"{DL}/v{VERSION}/SHA256SUMS.txt.sig",'),
    ('''        ("macos", "macOS Apple Silicon", ".dmg · M1 and later · experimental", FILES["dmg_arm64"]),
        ("macos", "macOS Intel", ".dmg · Macs with an Intel processor · experimental", FILES["dmg_intel"]),
        ("linux", "Linux AppImage", "any distribution", FILES["appimage"]),
        ("linux", "Linux .deb / .rpm", "Debian, Ubuntu · Fedora, openSUSE", "/download.html#linux"),
''', ''),
]
for old, new in PAIRS:
    n = t.count(old)
    if n != 1:
        raise SystemExit(f"build.py: expected 1, found {n}: {old[:80]!r}")
    t = t.replace(old, new)
f.write_bytes(t.encode("utf-8"))
print("build.py: links from dl.mikaillab.com/vdm")
