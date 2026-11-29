"""latest_json.py DIST VERSION BASE_URL — writes DIST/latest.json, the release VDM's update check
reads (crates/app/src/help.rs LATEST), in GitHub's release shape: tag_name, name, body (the
version's CHANGELOG section, DIST/notes.md), html_url, published_at and assets[] (name, size,
browser_download_url, digest). Every file in DIST but latest.json and notes.md is an asset.
"""
import datetime
import hashlib
import json
import pathlib
import sys

dist, version, base = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3].rstrip("/")
assets = []
for f in sorted(dist.iterdir()):
    if not f.is_file() or f.name in ("latest.json", "notes.md"):
        continue
    data = f.read_bytes()
    assets.append({
        "name": f.name,
        "size": len(data),
        "browser_download_url": f"{base}/v{version}/{f.name}",
        "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
    })
notes = (dist / "notes.md").read_text(encoding="utf-8").strip() if (dist / "notes.md").exists() else ""
release = {
    "tag_name": f"v{version}",
    "name": f"Volt Download Manager {version}",
    "body": notes,
    "html_url": "https://vdm.mikaillab.com/news.html",
    "published_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "assets": assets,
}
(dist / "latest.json").write_text(json.dumps(release, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"latest.json: v{version}, {len(assets)} assets")
