#!/usr/bin/env bash
# Builds and publishes a VDM release from this Windows machine (Git Bash).
#
#   tools/release/release-vdm.sh            # build + package + sign, then ask before publishing
#   tools/release/release-vdm.sh --no-build # reuse target/release/*.exe
#
# Version: [workspace.package] version in Cargo.toml; notes: its "## [X.Y.Z]" section of
# CHANGELOG.md. Signs SHA256SUMS.txt and ffmpeg-builds.txt with VDM's release key, kept
# OUTSIDE the repository (GNUPGHOME, default D:/My Projects/_vdm-secrets/gnupg).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
FPR="9BCF08519A966D0A2463CA44B955B5CB8D346786"
export GNUPGHOME="${GNUPGHOME:-/d/My Projects/_vdm-secrets/gnupg}"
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

(cd "$DIST" && sha256sum "$NAME"-* | sed 's/ \*/  /' > SHA256SUMS.txt)
gpg --batch --yes --detach-sign --local-user "$FPR" --output "$DIST/SHA256SUMS.txt.sig" "$DIST/SHA256SUMS.txt"
cp tools/release/ffmpeg-builds.txt "$DIST/"
gpg --batch --yes --detach-sign --local-user "$FPR" --output "$DIST/ffmpeg-builds.txt.sig" "$DIST/ffmpeg-builds.txt"
gpg --verify "$DIST/SHA256SUMS.txt.sig" "$DIST/SHA256SUMS.txt"
gpg --verify "$DIST/ffmpeg-builds.txt.sig" "$DIST/ffmpeg-builds.txt"

# Notes: the version's CHANGELOG section.
awk -v v="## [$VERSION]" 'index($0,v)==1{on=1;next} on&&/^## \[/{exit} on' CHANGELOG.md > "$DIST/notes.md"
ls -la "$DIST"

read -r -p "Publish $TAG to GitHub now? [y/N] " ok
[ "$ok" = "y" ] || { echo "not published; files are in $DIST"; exit 0; }
git tag -a "$TAG" -m "Volt Download Manager $VERSION" 2>/dev/null || true
git push origin "$TAG"
gh release create "$TAG" -R mikailhossenimran/voltdownloadmanager --title "Volt Download Manager $VERSION" --notes-file "$DIST/notes.md" \
  "$DIST/$NAME-setup.exe" "$DIST/$NAME-portable.zip" "$DIST/$NAME-x64.zip" \
  "$DIST/SHA256SUMS.txt" "$DIST/SHA256SUMS.txt.sig" "$DIST/ffmpeg-builds.txt" "$DIST/ffmpeg-builds.txt.sig"
