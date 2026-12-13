# Chrome Web Store listing: Volt Download Manager

Everything the Chrome Web Store Developer Dashboard asks for, ready to paste.

- **Package to upload (1.0.1):** `target/extension/vdm-chrome-store.zip`
  (built by `powershell -File tools/extension/pack.ps1`; the store refuses a manifest with
  `"key"`, so this copy has none).
- **Pictures:** `screenshot-1.png` … `screenshot-4.png` (1280×800) and `promo-small.png`
  (440×280) in this folder. Icon: the 128 px icon inside the package.

> After the store publishes it, it gives the extension its own ID. Give that ID (or the store
> link) to the developer: it is added to the app's browser helper
> (`crates/ipc/src/extension.rs` `STORE_ID`, `crates/nmhost`), so the store's copy can talk to
> the app, and the website's buttons point at the store.

---

## Store listing tab

**Name:** Volt Download Manager

**Short description (≤ 132 characters):**
Hands your browser's downloads and videos to Volt Download Manager: faster, resumable downloads for Windows.

**Category:** Productivity → Tools · **Language:** English

**Detailed description:**

Volt Download Manager (VDM) is a fast download manager for Windows by Mikail Hossain Imran, free to use with an optional Premium.
This extension connects your browser to the VDM desktop app.

What it does:
• Sends the files you download to VDM, with their sign-in cookies, so they download over several
  connections at once and resume after any interruption.
• Adds "Download with Volt Download Manager" to the right-click menu for links, pictures, videos
  and sounds.
• Shows a "Download video" button over videos on web pages; VDM lists the qualities to choose from.
• Finds every picture or link on a page and sends the ones you pick to VDM's Link grabber.
• Shows your latest downloads in the toolbar popup: search them, filter them, open VDM.

Needs the Volt Download Manager desktop app for Windows 10 or 11 (free version available):
https://vdm.mikaillab.com/

When VDM isn't running, downloads are left to the browser as usual.

---

## Privacy practices tab

**Single purpose:**
Hand the browser's downloads, links and videos to the Volt Download Manager desktop app installed
on the same computer, and show that app's downloads in the toolbar popup.

**Permission justifications:**

| Permission | Why it is needed |
|---|---|
| `downloads` | To take over a download the browser starts and hand it to the desktop app (and give it back to the browser when the app isn't running), and to list it in the popup. |
| `nativeMessaging` | The only way the extension talks to the Volt Download Manager desktop app on the same computer. No download information is sent anywhere else. |
| `contextMenus` | Adds "Download with Volt Download Manager" to the right-click menu of links, pictures, videos and sounds. |
| `cookies` | Passes a site's own sign-in cookies for a download to the desktop app, so files behind a sign-in download as they would in the browser. Only for the download being handed over. |
| `storage` | Keeps the extension's own settings (which file types to catch, sites to skip, the button's size and place). |
| `webRequest` | Reads the address, referrer and headers of a download or video request so the desktop app can repeat it exactly. Requests are not changed or blocked. |
| `scripting` | Lists the videos, pictures and links on the current page when the user asks (popup or right-click), so they can be sent to the app. |
| `declarativeNetRequestWithHostAccess` | Lets file types the user chose to catch (opened inline by the browser, such as PDFs) go to the desktop app instead, per the user's settings. |
| `proxy` | Reads the browser's proxy setting so the desktop app downloads through the same proxy. It never changes it. |
| Host permission `<all_urls>` | Downloads and videos can come from any site; the content scripts show the Download video button on any page with a video. |

**Remote code:** No, the extension does not use remote code. All code is in the package. (When the user opens the nine-dot menu, it loads a JSON list of our products and their icons from apps.mikaillab.com; no script.)

**Data usage:** The extension does not collect or sell user data. It passes download information
(the file's address, its page and its cookies) only to the desktop app on the same computer, to
download the file the user asked for. Tick: *"I do not sell or transfer user data to third
parties…"*, *"…not used for purposes unrelated to the item's single purpose"*, *"…not used to
determine creditworthiness…"*.

**Privacy policy URL:** https://vdm.mikaillab.com/privacy.html

---

## Distribution tab

Visibility: Public · Regions: All regions · Pricing: Free

## Developer account

Publisher name: Mikail Hossain Imran · Website: https://vdm.mikaillab.com/
