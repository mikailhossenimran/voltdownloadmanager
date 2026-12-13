---
title: Privacy policy
description: What Volt Download Manager, its browser extension and this website do with your data: the extension collects nothing; the app checks its licence with our server (a hashed PC id, the PC's name, the version, a key you enter) and nothing else; the website counts visits with Statcounter and keeps star ratings without your IP address.
lede: Short version: the browser extension collects nothing. The Volt Download Manager app collects nothing about what you download; to check its licence (free, trial or Premium) it sends our licence server a hashed id of your PC, the PC's name, the app's version and a key if you enter one. No accounts, no analytics, no telemetry, no ads. This website counts its visits with Statcounter, and if you rate VDM there, it keeps your stars with a code made from your IP address, never the address itself.
fine: Last updated {{TODAY}} · applies to the app, the browser extension and vdm.mikaillab.com
priority: 0.4
---

<div class="summary-box" markdown="1">

## In short

- The **extension sends nothing about you** to us; only if you open its nine-dot menu does it load the list of our other products from our site. The **app** sends our **licence server** only what it needs to check your licence: a hashed id of your PC, the PC's name, the app's version, and the key if you enter one ([details](#the-licence-check)). Never your downloads, files or browsing.
- If you **buy Premium**, we keep the name, phone number, email and payment reference you give us, to send and support your key.
- This **website** counts visits with **Statcounter**, which sets a cookie and sees your IP address; it runs only on the website, never in the app.
- If you **rate VDM on the website**, we keep your stars and a salted hash of your IP address (never the address itself), so that you can change your rating instead of adding another; **Cloudflare Turnstile** checks that a person is rating.
- The app talks to **the servers you download from**, to **GitHub** to check for updates when it starts (you can turn that off), and to GitHub again for **yt-dlp and ffmpeg** if you download videos.
- **Torrents** are peer to peer: other people in a torrent's swarm see your IP address, as with every torrent client.
- The **browser extension** hands downloads only to Volt Download Manager on your own computer. Opening its **nine-dot menu** loads a public list of our products from `apps.mikaillab.com`.
- Your download list and settings stay **on your computer**.

</div>

Volt Download Manager ("VDM") is open-source software with a free version and a paid Premium, made by Mikail Hossain Imran. Because its whole source code is public at [github.com/mikailhossenimran/voltdownloadmanager]({{REPO}}), you don't have to take this page's word for it: every network connection described here can be checked in the code.

## The app

### What stays on your computer

Your download list, settings, logins you save in **Sites Logins**, the history of each download and the files you download are stored only on your computer: in `%APPDATA%\voltdownloadmanager` on Windows (or the `data` folder of the portable copy), and in the usual application-data folder on macOS and Linux. Nothing is uploaded anywhere. Uninstalling offers to delete them. From version 0.5.0, the passwords of Sites Logins, the proxy and debrid accounts go into the system's keychain instead (Windows Credential Manager, the keyring on Linux, the macOS keychain), still on your computer, when one is there and unlocked.

### Who the app talks to, and why

- **The servers you download from.** To download a file, VDM connects to the server that holds it and sends what any browser would: the request, and the cookies, referrer and browser identification the extension passed along, so downloads that need you to be signed in keep working. Those servers see your IP address, as they would if your browser downloaded the file.
- **Your proxy**, if you set one in **Options → Proxy / Socks**, and your network's proxy auto-config script, if you point VDM at one.
- **Our download server, to check for updates.** Each time it starts, and once a day while it stays open, VDM reads the latest release's details from `dl.mikaillab.com/vdm/latest.json` (stored on Cloudflare R2). The request carries VDM's version in its User-Agent and nothing else. Turn the check off in **Help → Check for updates** (**Check for updates at every start**). If you choose **Update now**, VDM downloads the new version's file and its signed checksum list from the same place. Cloudflare's privacy policy applies to these requests.
- **Our licence server**, to know whether this copy is free, in its trial or Premium: see [The licence check](#the-licence-check).
- **GitHub, for video helpers.** If you use **Download video from a page**, VDM downloads yt-dlp (and ffmpeg, if you want merged qualities) from their official GitHub releases, checks them, and once per session asks GitHub whether yt-dlp has a newer release. yt-dlp then talks to the video site you asked for, as your browser would.
- **GitHub, after a crash.** When VDM crashes or freezes, the report window may download that version's debugging symbols from VDM's GitHub release, so the report can say where in VDM's code it happened, and asks GitHub's search whether the same problem was reported already. The search carries only the report's signature, the kind of problem and the name of the function in VDM's code (such as `freeze in voltdownloadmanager::winui::combo_edit`). The report itself goes nowhere unless you send it.
- **Torrent peers and trackers.** When you download a torrent, VDM connects to the trackers listed in the torrent, to the BitTorrent DHT network and to other peers, who see your IP address and which pieces you have. To accept connections it may ask your router to open a port (UPnP). This is how BitTorrent works; it ends when the torrent stops.
- **Your AI assistant, only if you connect one.** VDM's MCP server (`voltdownloadmanager-mcp`) talks only to the VDM on your computer. But if you add it to an AI assistant (Claude, Cursor, VS Code…) and turn on the automation API, the assistant can read your download list, and what it reads (file names, addresses, folders) goes to that assistant's AI service, under its privacy terms. Nothing of this happens unless you set it up; see [AI assistants](/help/ai-assistants.html).

From version 0.5.0, only if you choose them:

- **The DNS you choose.** With a DNS other than the system's in **Options → Connection → DNS** (Cloudflare, Google, Quad9, AdGuard, NextDNS or your own), VDM asks it, over HTTPS, TLS or TCP, for the addresses of the servers it downloads from. That service sees those names and your IP address, under its own privacy terms.
- **Your debrid accounts.** A link or torrent you send through a Real-Debrid, AllDebrid, Premiumize or Mega-Debrid account in **Options → Accounts** goes to that service, which then serves the file. Its sign-in stays on your computer, with the passwords above.
- **Codeberg, for gallery-dl.** If you download an image gallery, VDM installs gallery-dl from its official releases on Codeberg and checks its author's signature; gallery-dl then talks to the site you asked for.
- **Link sites, for Click'n'Load.** Off until you turn it on in **Options → Archives and Link grabber**: then VDM listens on port 9666 of this computer only. The first time a site sends links VDM asks whether to allow it; what an allowed site sends opens in Link grabber, where nothing is looked up or downloaded until you add it. Links to this computer or your own network are left out.
- **A torrent IP blocklist**, if you give one: VDM fetches it from the address you entered, again every 7 days.
- **A public tracker list for torrents**, if you turn it on in **Tasks → Torrent settings**: VDM fetches it from GitHub (ngosang/trackerslist), or the address you entered, once a day (an hour later when a fetch failed). Its trackers then see which public torrents you have, as a torrent's own trackers do.
- **Your own devices, for the remote control.** Off until you turn it on in **Options → Remote**: then VDM answers, over HTTPS on your local network, only the phones and computers you paired with its code.

The server's country that **Download File Info** and the progress window show comes from a table inside VDM: no address is sent anywhere to look it up.

VDM has **no analytics, no automatic crash reporting, no telemetry and no advertising** (a crash report goes only where you send it yourself). Apart from the licence check below, it never sends us anything: not your download list, the addresses you download, your files or your browsing.

### The licence check

VDM has a free version and a paid Premium (with a 3-day trial on each new PC). To know which one this copy is, the app asks our licence server, `vdm-license.mikaillab.com` (a Cloudflare Worker with a Cloudflare D1 database), when it starts and every six hours while it runs, and when you enter a key. Each check sends:

- **A PC id**: a SHA-256 hash of your motherboard's identifiers (its SMBIOS UUID and serial number), or of Windows' machine id where those are missing. The identifiers themselves never leave your PC; the hash lets one key work on the PCs it's for, and gives each PC one trial, even after Windows is reinstalled.
- **The PC's name** (as set in Windows, for example `DESKTOP-ABC123`), so that a buyer moving to a new PC can tell us which one to free.
- **VDM's version.**
- **The licence key**, only if you enter one.

The server answers with a signed licence (free, trial or Premium and until when), which VDM keeps in its data folder so it keeps working offline for a few days. The server keeps, per PC: the hashed id, the name, when its trial started and ended, when it last checked and its version; per key: the PCs it's on (hashed id and name), and the PCs removed from it with their dates. Trial records are kept so a PC gets its trial once; key records as long as the key exists. Cloudflare, which runs the server, sees your IP address with each check, under its own privacy policy; we don't store it.

**If you buy Premium**, you give us (on WhatsApp, by phone or by email) your name, phone number, email address and payment reference. We keep them with your key to send it, to move it to a new PC and to answer you. Your key is sent by email through **Brevo**, our email provider. We never sell or share this information.

To have your records deleted, write to [contact@mikaillab.com](mailto:contact@mikaillab.com) from the email or phone number you bought with. Deleting a key's records ends its Premium.

### Reporting a problem

**Help → Report a problem** opens GitHub's bug report form in your browser with VDM's version, your system and its version, how VDM was installed and your language filled in. Nothing is sent until you choose to submit it on GitHub, where it becomes public; read it before you post.

### The automation API

The automation API is off by default. When you turn it on, it listens only on `127.0.0.1` (your own computer) and answers only programs that present the secret token from VDM's data folder.

## The browser extension

The **Volt Download Manager** extension for Chrome, Edge, Brave, Opera, Vivaldi and Firefox:

- When you start a download that VDM should take, it passes **the download's address (and where its redirects led), the page it came from, the site's cookies for that address, your browser's User-Agent, and the file's name, size and type** to VDM on your computer, through the browser's native-messaging channel. Nothing goes over the internet.
- Once you switch on **Send downloads through this browser's proxy or VPN extension** in its popup (Firefox asks you first), when the browser uses a proxy for a download (set by a VPN or proxy extension, or in its settings), the extension passes **the proxy's address**, or its **proxy auto-config script**, so VDM downloads through the same proxy. It never reads or passes the proxy's login. It notes only that a proxy asked for one, so VDM can tell you it can't use that proxy. Switched off (as installed), it reads nothing of the browser's proxy.
- When a download comes from a form you submitted, it passes **the form's data** too, so VDM can submit it again. It notes the data of forms you submit (in memory, used for two minutes at most, never stored) only for that.
- It notes the addresses of video streams (HLS and DASH playlists) a page's player loads, in memory for that tab, so the **Download video** button can pass the stream on. Its button reads the page only to find video and sound players and place itself. Clicking it passes the page's address, the video's address, the page's title, the site's cookies, the page that embeds the player and your browser's User-Agent to VDM.
- **Download selected links** and **Download all links** read the links of the page (or of your selection) when you choose them, and pass them to VDM with the page's address and its site's cookies.
- It notes where page loads' redirects started and ended (in memory, for two minutes), so VDM gets the address you clicked, not only where it led.
- A small script in every page notes only the links you click while holding **Alt**, so those downloads stay with the browser; the addresses are kept in memory for a few seconds.
- Every message to VDM also says which browser it comes from (its name, as the browser tells it) and the extension's version.
- It stores its own settings (paused or not, VDM's file types and excluded sites, its connection status, where you dragged the video button on each of the last 200 sites; nothing from private windows) in the browser's extension storage, on your computer.
- When you open the **nine-dot menu** in its popup (links to our other products), it loads that list (names, links and colours, no code) and the icons from `apps.mikaillab.com`, our address on Cloudflare. The request carries no identifier and nothing about your downloads or browsing; Cloudflare sees your IP address, as with any web request. The list is kept in the extension's storage. If you never open the menu, nothing is requested.
- It has **no remote code, no analytics and no ads**, and sends nothing about you to us or anyone else.

Its permissions, and why: *downloads* to see and hand over downloads; *cookies* so signed-in downloads work in VDM; *nativeMessaging* to talk to VDM; *contextMenus* for the right-click items; *storage* for its settings; *webRequest* to see forms submitted and video streams loaded (it changes nothing); *declarativeNetRequestWithHostAccess* (Chrome, Edge and other Chromium browsers) to have the files the browser would open (a PDF) downloaded instead, for the types VDM takes; in Firefox, *webRequestBlocking* does that; *scripting* to read a page's links when you ask, and to add the video button to pages already open when the extension is installed; *proxy* to read which proxy the browser uses, so downloads taken from a browser behind a VPN or proxy extension go through it too, only while you have that switched on in the popup (it never changes the browser's proxy; in Firefox it is optional, asked for when you switch it on; Chrome and the other Chromium browsers can't make it optional, and count it under the access to all sites); access to all sites because downloads and videos can come from any site.

## This website

vdm.mikaillab.com is a static site. Three companies take part in showing it to you (Cloudflare also keeps its star ratings and serves its live figures), and a fourth if you play the home page's film:

- **GitHub Pages** hosts it. GitHub receives your IP address and browser details when you visit and may keep them in its server logs for security; see the [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). Download links lead to GitHub Releases.
- **Cloudflare** sits in front of the site: every request passes through its network, which sees your IP address and browser details, protects the site from attacks and may set a cookie needed for that. See [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/).
- **Statcounter** counts visits so we know which pages people read and where they come from. Its script records the page you open, the page that linked to it, your browser, system and screen size, and your approximate location from your IP address, and sets a cookie to tell new visitors from returning ones. We see these as statistics in Statcounter's dashboard; we don't use them to identify you, and we don't sell or share them. See [Statcounter's privacy policy](https://statcounter.com/about/legal/#privacy). Blocking cookies or scripts for statcounter.com in your browser, or a content blocker, keeps you out of the count; the site works the same.
- **Star ratings**, only if you rate VDM on the home or download page: your rating goes to our ratings service, a small program on Cloudflare (Workers, with its database in Cloudflare's D1). It keeps two things: the number of stars, and a salted hash of your IP address, a one-way code made with a secret key, from which the address can't be read back. The hash is what lets you change or remove your rating instead of adding another; your IP address itself is never stored or written to a log. To keep automated votes out, a rating first goes through **Cloudflare Turnstile**, which checks that a person is rating: its script loads, and its check starts, only once you reach for the stars (so that your rating can go as soon as you pick it), and Cloudflare sees your IP address and browser details for that check, under [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/). Your rating and its hash are kept for as long as the site shows ratings, or until you remove it with **Remove my rating**; to limit how often one connection can rate, each attempt (the same hash and its time) is kept for an hour, then deleted. The site shows only the average, the number of ratings and how many gave each number of stars. Your browser also remembers your own rating in its local storage, to show it to you; it is never sent anywhere.
- **Live figures**: the home page asks the same service on Cloudflare for how many times VDM was downloaded from GitHub and how many people use the browser add-on, to show them under the contributors. That request carries only what every request to a website does (your IP address and browser details, which Cloudflare sees); the service keeps nothing of it and writes no log. The figures themselves come from GitHub and the browser stores, read by the service, never by your browser.
- **YouTube** (Google) plays the home page's film, only once you start it: the player then comes from youtube-nocookie.com, and YouTube sees your IP address and browser details and may store data in your browser, under [Google's privacy policy](https://policies.google.com/privacy). Until then, nothing is loaded from YouTube: the picture you see is served from this site.

The site has no ads and no other trackers. Its fonts and scripts are served from the site itself, except Statcounter's and, once you reach for the rating stars, Turnstile's. Your choice of light or dark mode is remembered in your browser's local storage and never sent anywhere.

## Children

The app and the extension collect no personal data from anyone, children included. The website's visit counter and its star ratings don't know who you are or how old you are.

## Your rights

The app and the extension hold no personal data about you, so there is nothing for us to show, correct or delete there. The website's visit statistics are held by Statcounter; to have records of your visits removed, open an issue with the date and time of your visit, or ask Statcounter directly. A star rating can be changed or removed from the same connection at any time (**Remove my rating** under the stars); we can't tell which rating is whose, so we can't find one for you. Data that you send to GitHub (an issue, for example) is handled by GitHub and can be edited or deleted there.

## Changes

If VDM or this website ever needs to use a new service, this page will say so first, and the change will be listed in [What's new](/news.html). Past versions of this page are in the project's history on GitHub.

## Questions

Open an [issue on GitHub]({{REPO}}/issues). For anything sensitive, use GitHub's private [security advisory form]({{REPO}}/security/advisories/new).
