#!/usr/bin/env bash
# Builds and publishes a VDM release from this Windows machine (Git Bash).
#
#   tools/release/release-vdm.sh            # build + package + sign, then ask before publishing
#   tools/release/release-vdm.sh --no-build # reuse target/release/*.exe
#
# Publishes to Cloudflare R2 (dl.mikaillab.com/vdm), not GitHub Releases.
# Version: [workspace.package] version in Cargo.toml; notes: its "## [X.Y.Z]" section of
# CHANGELOG.md. Signs SHA256SUMS.txt and ffmpeg-builds.txt with VDM's release key, kept
# OUTSIDE the repository (GNUPGHOME, default ../_vdm-secrets/gnupg beside the repository).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
FPR="9BCF08519A966D0A2463CA44B955B5CB8D346786"
# The secrets folder sits beside this repository (moves with it).
export GNUPGHOME="${GNUPGHOME:-$(cd "$ROOT/.." && pwd)/_vdm-secrets/gnupg}"
export PATH="$HOME/.cargo/bin:/c/Program Files/CMake/bin:$LOCALAPPDATA/bin/NASM:/c/Program Files/LLVM/bin:$PATH"
export LIBCLANG_PATH="C:/Program Files/LLVM/bin" CMAKE_GENERATOR="Visual Studio 17 2022"
MAKENSIS="/c/Program Files (x86)/NSIS/makensis.exe"

VERSION="$(sed -n '/^\[workspace.package\]/,/^\[/{s/^version = "\(.*\)"/\1/p}' Cargo.toml)"
TAG="v$VERSION"
DIST="$ROOT/target/dist"
NAME="VoltDownloadManager-$VERSION"
echo "== VDM $VERSION"

gpg --list-secret-keys "$FPR" >/dev/null || { echo "release key $FPR not found in $GNUPGHOME"; exit 1; }
grep -q "^## \[$VERSION\]" CHANGELOG.md || { echo "CHANGELOG.md has no ## [$VERSION] section"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "commit your changes first"; exit 1; }

if [ "${1:-}" != "--no-build" ]; then
  cargo build --release -p vdm-app -p vdm-nmhost -p vdm-cli -p vdm-mcp
fi
powershell -NoProfile -ExecutionPolicy Bypass -File tools/extension/pack.ps1 >/dev/null

rm -rf "$DIST" && mkdir -p "$DIST"
(cd tools/installer && "$MAKENSIS" -V2 "-DAPP_VERSION=$VERSION" installer.nsi)

# The zips: portable (a data folder next to the exe) and plain (data in %APPDATA%).
make_zip() { # name portable(0/1)
  local stage="$DIST/stage/$1"
  mkdir -p "$stage/extension"
  cp target/release/voltdownloadmanager{,-nmhost,-cli,-mcp}.exe "$stage/"
  cp -r target/extension/chromium "$stage/extension/chromium"
  cp target/extension/vdm-firefox.xpi "$stage/extension/"
  cp LICENSE "$stage/LICENSE.txt"; cp NOTICE.md "$stage/NOTICE.txt"; cp ATTRIBUTION.md "$stage/ATTRIBUTION.txt"
  if [ "$2" = 1 ]; then
    mkdir -p "$stage/data"
    printf '%s\r\n' "This folder makes Volt Download Manager portable: the download list and settings are kept" \
      "here instead of in your profile, and nothing is written to the registry. Delete the folder to" \
      "use the profile instead. Browser integration needs the installer." > "$stage/data/README.txt"
  fi
  # Entries under the folder's name with "/" (Windows PowerShell's Compress-Archive writes "\").
  python -I tools/release/zipdir.py "$DIST/stage" "$1" "$DIST/$1.zip"
}
make_zip "$NAME-portable" 1
make_zip "$NAME-x64" 0
rm -rf "$DIST/stage"
# The extension for Chromium browsers on its own ("Load unpacked"; the site links it).
cp target/extension/vdm-chromium.zip "$DIST/$NAME-extension-chromium.zip"

(cd "$DIST" && sha256sum "$NAME"-* | sed 's/ \*/  /' > SHA256SUMS.txt)
gpg --batch --yes --detach-sign --local-user "$FPR" --output "$DIST/SHA256SUMS.txt.sig" "$DIST/SHA256SUMS.txt"
cp tools/release/ffmpeg-builds.txt "$DIST/"
gpg --batch --yes --detach-sign --local-user "$FPR" --output "$DIST/ffmpeg-builds.txt.sig" "$DIST/ffmpeg-builds.txt"
gpg --verify "$DIST/SHA256SUMS.txt.sig" "$DIST/SHA256SUMS.txt"
gpg --verify "$DIST/ffmpeg-builds.txt.sig" "$DIST/ffmpeg-builds.txt"

# Notes: the version's CHANGELOG section.
awk -v v="## [$VERSION]" 'index($0,v)==1{on=1;next} on&&/^## \[/{exit} on' CHANGELOG.md > "$DIST/notes.md"
ls -la "$DIST"

# Published to Cloudflare R2 (bucket vdp-releases, served at https://dl.mikaillab.com), not to
# GitHub Releases. GitHub keeps the source: the release's tag is pushed there (GPL).
BUCKET="vdp-releases"
BASE="https://dl.mikaillab.com/vdm"
python -I tools/release/latest_json.py "$DIST" "$VERSION" "$BASE"
ls -la "$DIST"

read -r -p "Publish $TAG to dl.mikaillab.com now? [y/N] " ok
[ "$ok" = "y" ] || { echo "not published; files are in $DIST"; exit 0; }

# wrangler 4 via npx, logged in on this PC (`npx wrangler@4 login` once).
put() { # local-file r2-key content-type cache-control
  npx --yes wrangler@4 r2 object put "$BUCKET/$2" --remote --file "$1" \
    --content-type "$3" --cache-control "$4" >/dev/null
  echo "  uploaded $2"
}
type_of() {
  case "$1" in
    *.exe) echo "application/vnd.microsoft.portable-executable" ;;
    *.zip) echo "application/zip" ;;
    *.json) echo "application/json" ;;
    *.sig) echo "application/pgp-signature" ;;
    *) echo "text/plain; charset=utf-8" ;;
  esac
}
# 1. This version's files (never change once published).
for f in "$DIST"/*; do
  n="$(basename "$f")"
  case "$n" in latest.json|notes.md) continue ;; esac
  put "$f" "vdm/$TAG/$n" "$(type_of "$n")" "public, max-age=31536000, immutable"
done
# 2. The signed ffmpeg list VDM reads (crates/tools/src/ffmpeg.rs LIST) and the newest setup
#    under a fixed name, for the website and the portfolio's download buttons.
put "$DIST/ffmpeg-builds.txt" "vdm/ffmpeg-builds.txt" "text/plain; charset=utf-8" "no-cache, max-age=0"
put "$DIST/ffmpeg-builds.txt.sig" "vdm/ffmpeg-builds.txt.sig" "application/pgp-signature" "no-cache, max-age=0"
put "$DIST/$NAME-setup.exe" "vdm/VoltDownloadManager-setup.exe" "application/vnd.microsoft.portable-executable" "public, max-age=300"
put "$DIST/$NAME-extension-chromium.zip" "vdm/VoltDownloadManager-extension-chromium.zip" "application/zip" "public, max-age=300"
# 3. Last: latest.json, which switches every copy's "Update now" to this version.
put "$DIST/latest.json" "vdm/latest.json" "application/json" "no-cache, max-age=0"

# The release's tag on this commit. A tag of that name on another commit stops here, unless
# MOVE_TAG=1 (only before anyone else has the version: it rewrites a published tag).
if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
  if [ "$(git rev-list -n1 "$TAG")" != "$(git rev-parse HEAD)" ]; then
    [ "${MOVE_TAG:-0}" = 1 ] || { echo "tag $TAG is on another commit; set MOVE_TAG=1 to move it"; exit 1; }
    git tag -d "$TAG" >/dev/null
    git push origin ":refs/tags/$TAG"
  fi
fi
git rev-parse -q --verify "refs/tags/$TAG" >/dev/null || git tag -a "$TAG" -m "Volt Download Manager $VERSION"
git push origin "$TAG"
echo "published $TAG: $BASE/latest.json"
