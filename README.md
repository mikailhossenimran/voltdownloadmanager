# Volt Download Manager (VDM)

<p align="center">
  <img src="docs/images/logo.png" alt="Volt Download Manager's logo" width="140">
</p>

<h3 align="center">A fast, free download manager for Windows.</h3>

<p align="center">
  <a href="https://github.com/mikailhossenimran/voltdownloadmanager/releases/latest"><b>⬇ Download for Windows</b></a>
  · Windows 10 and 11 (x64) · 87 languages
</p>

VDM splits each download into parts fetched at the same time, resumes after any interruption,
catches downloads and videos from your browser, and handles torrents, queues and schedules,
in the window layout download-manager users already know.

> **VDM is a fork of [Volt Download Manager](https://github.com/mikailhossenimran/voltdownloadmanager)**
> by Ahmed Nefzaoui and contributors, renamed and maintained by Mikail Hossain Imran (MikaiL) under the same
> GPL-3.0 licence. See [NOTICE.md](NOTICE.md) for what changed.

## What it does

- **Speeds up every download** by fetching parts of the file at the same time, and keeps
  re-balancing until the last byte.
- **Resumes** after a crash, a restart or a dropped connection, without starting over.
- **Site rules**: a User-Agent, extra request headers, a number of connections, "connect the
  way a browser does" and a proxy (none, or one of its own) for every download from a site
  (`*.example.com`): only the sites that need a proxy go through one. A stopped download's
  Properties change its own headers, proxy and connections, and VDM checks it is still the same
  file before it goes on ([how](docs/connections-and-speed.md#site-rules)).
- **Catches downloads from Firefox, Chrome, Edge, Brave, Opera, Vivaldi and Helium** (with
  VDM's browser extension, installed with the app), and gives them back to the browser
  when VDM isn't running. Its toolbar button finds **all the images on a page**, at the largest
  size the page lists, filtered by size and type, and sends them to the Link grabber; the
  right-click menu's **Download all links** brings the page's pictures too, hidden until you ask.
- **Downloads videos** from web pages (a button appears over the video, on many pages before it plays; playlists,
  subtitles, the sound alone), **image galleries** with gallery-dl, and **torrents and magnet links**
  (sequential order, RSS feeds, sharing limits, an optional public tracker list for more peers).
- **Many links at once**: the Link grabber sorts them into packages and extracts the archives
  (zip, 7z, rar) when they're in. Give it an **FTP folder or a web server's "Index of" page** and it
  lists every file in it and its subfolders, keeping the folder tree when they download; paste a
  **Hugging Face model or dataset** or a **GitHub release** and it lists their files, each checked
  against the digest the site publishes. For a big
  `.zip` on a server, **Preview** lists the files inside and downloads only the ones you tick. It takes
  Click'n'Load from link sites, asking once per site, and
  unwraps `thunder://`, `flashget://` and `qqdl://` links to the address inside them. Debrid accounts (Real-Debrid, AllDebrid, Premiumize, TorBox, Mega-Debrid; experimental) download
  file-host links through your own account.
- **Sorts downloads into categories** by file type, each with a folder of its own, or **every
  download in one folder** if you prefer, the categories still sorting the list
  ([how](docs/options.md#save-to)).
- **A list laid out your way**: show, move, resize and sort its columns, **Save To** (the folder
  each download is in) among them, choose them and their order in the **Columns** window (from
  the keyboard too), and filter any column ([how](docs/download-list.md)).
- **Downloads overnight** with queues and a scheduler that can wake the computer, then shuts it
  down if you like.
- **Through your VPN only**, if you want: hold every download to one network adapter, with a kill
  switch, and choose an encrypted DNS. Each download shows its server's country.
- **From your phone, or on a server**: control VDM from a phone on your home network, or run it
  without a window on a NAS (Docker, Unraid) ([how](docs/server.md)). On a Windows Server or a
  virtual machine with no graphics card, it offers a lighter software renderer (Mesa's llvmpipe),
  downloaded only if you say yes ([how](docs/troubleshooting.md#the-window-freezes-or-draws-wrongly)).
- **Works from scripts too**: IDM's command-line switches, a command-line tool, and a local API for other programs ([how](docs/command-line.md)).
- **Works with your AI assistant**: an MCP server lets Claude, Cursor or VS Code list, add, pause and remove your downloads ([set it up](docs/ai-assistants.md)).
- **Leaves you some speed**: limit one download or all of them, only while you're at the computer.
- **Stays out of your game**: while a full-screen game, video or presentation is on, or the screen
  is locked, **Download complete** and VDM's other pop-ups wait, and show when you're back
  ([how](docs/options.md#downloads)).
- **Day and dark mode, and themes**: Classic, Native, High contrast, Metro, Adwaita, Breeze,
  Luna, Aero and Aqua, or your own in a text file ([how](docs/themes.md)). Everything larger, up
  to 200 %, with **View → Interface size**. 87 languages, and a portable version for USB sticks.
- **Works from the keyboard and with screen readers** (Narrator, NVDA): every window, dialog and
  menu ([the keys](docs/keyboard-shortcuts.md)).
- **No ads, no account**. A free version, and [Premium](https://vdm.mikaillab.com/#pricing) for HD video,
  torrents, playlists and more (৳49 a week, ৳99 a month, ৳699 a year for 2 PCs, ৳1499 lifetime for 2 PCs; $2 / $6 / $10 / $20; 3-day trial).

Step by step: [your first download](docs/guide-first-download.md) ·
[catch every browser download](docs/guide-catch-browser-downloads.md) ·
[download overnight](docs/guide-download-overnight.md) ·
[download a video](docs/guide-video-from-page.md) · [all help pages](docs/README.md)


## Install

Download `VoltDownloadManager-<version>-setup.exe` from the
[latest release](https://github.com/mikailhossenimran/voltdownloadmanager/releases/latest) and
run it. It installs for your Windows account only (no administrator rights) and updates itself
from this repository's releases, checking each update against VDM's release signing key
(fingerprint `9BCF 0851 9A96 6D0A 2463  CA44 B955 B5CB 8D34 6786`).

VDM and Volt Download Manager can be installed side by side: they keep separate settings,
download lists and browser connections.

## Build from source

Requires Rust stable 1.98 or later with the MSVC toolchain, and for the engine's browser-like
connection (BoringSSL, built from source): CMake, LLVM (libclang) and NASM
(`winget install Rustlang.Rustup Kitware.CMake LLVM.LLVM NASM.NASM`). With CMake 4 and
Visual Studio 2022 set `CMAKE_GENERATOR=Visual Studio 17 2022`.

```
cargo build --release
cargo test
```

This makes `voltdownloadmanager.exe` (the app), `voltdownloadmanager-cli.exe`,
`voltdownloadmanager-mcp.exe` and `voltdownloadmanager-nmhost.exe` (the browser host) in
`target\release\`.

The installer is built with [NSIS](https://nsis.sourceforge.io) 3:

```
powershell -File tools\extension\pack.ps1
cd tools\installer
makensis -DAPP_VERSION=1.0.0 installer.nsi
```

More: [architecture](docs/ARCHITECTURE.md) · [all help pages](docs/README.md) ·
[contributing](CONTRIBUTING.md).

## Licence and credits

Copyright (C) 2026 Ahmed Nefzaoui and contributors (Volt Download Manager);
modifications copyright (C) 2026 Mikail Hossain Imran.

Volt Download Manager is free software under the
[GNU General Public License v3.0 or later](LICENSE). It comes with ABSOLUTELY NO WARRANTY.
Third-party components and their licences: [ATTRIBUTION.md](ATTRIBUTION.md).

VDM is not affiliated with Tonec Inc. "Internet Download Manager" and "IDM" are trademarks of
their owner. VDM is not affiliated with or endorsed by Volt Download Manager or its author.
