# Changelog

Each release's notes on GitHub come from its section here (`## [X.Y.Z] - YYYY-MM-DD`).
VDM shows the newest section in **Help → Check for updates**.

## [Unreleased]

## [1.0.0] - 2026-11-29

The first release of Volt Download Manager.

### Added

- Everything Volt Download Manager 0.5.2 does (upstream commit `cc3238d`, 2026-11-28),
  under VDM's own name, icon and identifiers: multi-part downloads, browser extension,
  video, gallery and torrent downloads, queues and scheduler, 87 languages.
  Upstream's own history is in [docs/upstream-changelog.md](docs/upstream-changelog.md).

### Changed

- New name, short name (VDM), app icon and artwork.
- Its own data folder (`%APPDATA%\voltdownloadmanager`), browser helper, extension ids and
  Windows registrations, so it installs beside Volt Download Manager without touching it.
- The installer is built with NSIS and installs for your Windows account only.
- Updates come from this repository's releases, signed with VDM's own release key.
