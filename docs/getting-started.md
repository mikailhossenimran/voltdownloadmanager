# Getting started

[← Back to docs index](README.md)

VDM runs on Windows 10 and Windows 11.

## Choose a download

Every version is on the [Releases](https://github.com/mikailhossenimran/voltdownloadmanager/releases) page. For Windows there are three files:

| File | What it is |
|---|---|
| `VoltDownloadManager-<version>-setup.exe` | The installer. Pick this one unless you have a reason not to. It can set up browser integration and open `.torrent` files and magnet links with VDM. |
| `VoltDownloadManager-<version>-portable.zip` | A portable copy. The download list and settings stay in a `data` folder next to the program, and nothing is written to the registry. Browser integration needs the installer. See [Portable mode](portable.md). |
| `VoltDownloadManager-<version>-x64.zip` | The same programs without an installer. It keeps its data in `%APPDATA%\voltdownloadmanager`, like an installed copy. |

These three are for 64-bit Windows on an Intel or AMD processor (x64), the usual PC. From
version 0.6.0, each comes for two more kinds of PC too, with the processor in its name:

| Files | For |
|---|---|
| `...-setup-arm64.exe`, `...-portable-arm64.zip`, `...-arm64.zip` | **Windows on ARM** (PCs with a Snapdragon or another ARM processor). On Windows 11 the x64 files run there too, translated by Windows, more slowly. The ARM64 setup installed over the x64 one replaces it; your list and settings stay, as they are kept in your profile, not with the program. |
| `...-setup-x86.exe`, `...-portable-x86.zip`, `...-x86.zip` | **32-bit Windows 10.** Not sure which you have? **Settings → System → About → System type** says it. VDM can't download ffmpeg for you there (none is built for 32-bit Windows that VDM can check): to get the best video qualities, choose an ffmpeg of your own in **Helpers...** ([Video](video.md#yt-dlp-and-ffmpeg)). |

**Help → Check for updates** updates each copy to the files for its own processor.

### With WinGet

VDM is also in [WinGet](https://learn.microsoft.com/windows/package-manager/winget/), Windows' package manager. In a terminal, the first line installs VDM and the second updates it to the latest version:

```
winget install MikaiL.VoltDownloadManager
winget upgrade MikaiL.VoltDownloadManager
```

WinGet downloads the setup and installs VDM without the setup's questions.

## Install with the setup

1. Run `VoltDownloadManager-<version>-setup.exe`.
2. Choose the language. Windows' display language is already selected. The setup offers every language VDM has, and VDM starts in the one you pick.
3. Choose whether to install for you only or for everyone on the computer. For you only needs no administrator rights and goes to `%LOCALAPPDATA%\Programs\Volt Download Manager`. For everyone goes to `Program Files`.
4. Pick what the setup should do:
   - **Set up browser integration (Chrome, Edge, Brave, Firefox)**
   - **Open .torrent files and magnet links with Volt Download Manager**
   - **Start Volt Download Manager when Windows starts**
   - **Create a desktop shortcut** (off unless you tick it)
5. Click **Install**, then **Finish** to start VDM.

If VDM is already running, the setup asks it to save and close first. To update, use **Help → Check for updates → Update now**, or run the setup of the new version (or update with [WinGet](#with-winget)); your list and settings stay.

Browser integration needs one more step in each browser: adding the extension. In Firefox, click **Add to Firefox** on [its page on addons.mozilla.org](https://addons.mozilla.org/firefox/addon/volt-download-manager/); in Chrome, Edge, Brave, Opera and Vivaldi, **Add to Chrome** on [its page in the Chrome Web Store](https://chromewebstore.google.com/detail/volt-download-manager/anohbfdfokjmdjmoheiomkjiefcpdpge). [Browser integration](browser-integration.md) shows how.

### Uninstall

Uninstall VDM from Windows **Settings → Apps**. The uninstaller asks whether to delete your download list and settings too. Your downloaded files are never touched.

## Use a zip copy

1. Unzip the file to a folder you can write to (not straight into `Program Files`).
2. Run `voltdownloadmanager.exe`.

The zips hold the same programs as the setup: the app, `voltdownloadmanager-cli.exe` (downloads from the command line; see [Command line and automation](command-line.md)) and the `extension` folder.

## First start and the language

On its first start VDM opens one **Welcome to Volt Download Manager** window that walks you
through what it needs, a step at a time: the steps are named on top, **Back** and **Next** move
between them, and **Finish** on the last one closes it. Each step can be passed with **Next**
without doing anything, **Close** or the window's × ends the setup at any step, and once it is
finished or closed it doesn't come back: everything in it stays in the menus. Steps that aren't
needed are left out.

1. **Language.**
   - **Installed with the setup:** VDM starts in the language you chose in the setup, and this
     step is left out.
   - **Otherwise:** the list of languages, each with its flag and its own name. Click yours: the
     window switches to it at once, right to left for Arabic, Hebrew, Persian and Urdu.

   You can change it at any time in **View → Language**. More in [Languages](languages.md).

   ![The first start's setup at its Language step: every language with its flag, its own name and its English name](images/help/first-language.webp)
   *Pick your language. View → Language changes it later.*

2. **Video helpers** (below).
3. **Browser extension**: each browser VDM found, with **Add the extension** for it, as in
   [Browser integration](browser-integration.md#set-it-up). Left out when a browser's extension
   already reached VDM, or in a portable copy.

## The video helpers

The setup's second step offers VDM's free video helpers: **yt-dlp**, which finds the video on a
page, **ffmpeg**, which joins its picture and sound (on Windows; elsewhere VDM uses your system's),
and **Node.js**, which YouTube needs, when your computer has no JavaScript runtime. Each says
whether it is already there; one that isn't has its own **Install** button, and **Yes, download
them (recommended)** gets every one that is missing. They download in the background, about
100 MB, once, each with its progress in its row, and go on if you close the window. Nothing is
downloaded until you press one. **Next** leaves them for later: the video window offers them when
you first need them. The step is left out when they are all there. More in [Videos](video.md).

![The setup's Video helpers step: yt-dlp and ffmpeg, each with its Install button (or Installed)](images/help/first-helpers.webp)
*Install what's missing (with neither, Yes, download them gets both); Next leaves them for later.*

## The main window

![The main window: the menu bar, the toolbar, the categories on the left and the download list on the right](images/help/main-window.webp)
*1 the menu bar, 2 the toolbar, 3 the categories, 4 the download list.*

From top to bottom:

- **Menu bar.**
  - **Tasks** — add downloads, torrents, magnet links, batch downloads and videos from a page; **Torrent settings**; **Link grabber**; **RSS feeds**; show the drop target; import and export the list; exit.
  - **File** — the selected download: **Stop Download**, **Remove**, **Download Now**, **Redownload**.
  - **Downloads** — **Pause All**, **Stop All**, **Delete All Completed**, **Find**, the **Scheduler**, queues, the **Speed Limiter** and **Options**.
  - **View** — show or hide the categories, sort the list (**Arrange files**), **Dark Mode support**, **Always dark**, **Theme**, **Interface size** (every window larger, 100 % to 200 %; **Ctrl +**, **Ctrl −** and **Ctrl 0** too), **Font** (the interface's own font file and text size, apart from **Interface size**), **Text** (Windows: smooth or classic letters), **Draw with** (OpenGL, or Direct3D on Windows, Vulkan on Linux, Metal on macOS) and **Language**.
  - **Help** — help pages and tutorials (on the website, in your language when it has it), **Keyboard shortcuts**, **Report a problem**, **Check for updates**, **About**, **Tell a friend** and **Support VDM** (its creator's GitHub Sponsors page: optional, nothing in VDM changes).
- **Toolbar.** **Add URL**, **Add Torrent**, **Resume**, **Stop**, **Stop All**, **Delete**, **Delete Completed**, **Options**, **Scheduler**, **Start Queue**, **Stop Queue**. The small arrow next to **Add Torrent**, **Start Queue** and **Stop Queue** opens more choices.
- **Categories** (left). Choose what the list shows: **All Downloads**, **Unfinished**, **Finished** and **Queues**, each with its categories. Drag the gap between the pane and the list to make it wider.
- **Download list** (right). One row per download. See [The download list](download-list.md).

## Dark mode

VDM follows your system: when Windows (or your desktop's light/dark preference on Linux and macOS) is set to dark mode, so is VDM. To keep VDM light whatever the system does, turn off **View → Dark Mode support**. To keep it dark whatever the system does, for example on a desktop that reports no preference, turn on **View → Always dark**.

![The View menu open, with Dark Mode support and Always dark](images/help/view-dark-mode.webp)
*1 Dark Mode support follows the system; 2 Always dark keeps VDM dark.*

## Themes

**View → Theme** changes VDM's look at once, keeping its layout:

- **Classic**: VDM's own look, the default.
- **Native**: your system's colours. Windows' accent colour (Settings → Personalization →
  Colors) and, when it is on, its contrast theme; the desktop's accent colour and its higher
  contrast setting on Linux (GNOME 47 and later, KDE Plasma); the accent colour on macOS. It
  follows them when you change them.
- **High contrast**: black and white, a bright accent, every edge drawn, text at 7:1 or more.
- **Metro**: Windows 8's flat look: square corners, flat buttons and boxes, a coloured title bar
  with the title centred (on Windows, where VDM draws it), and one-colour icons (Microsoft's
  Fluent UI System Icons).
- **Adwaita**: GNOME's look: round corners, flat grey buttons, a rounded focus ring, GNOME's
  check boxes, a header bar with the title in bold and round buttons (on Windows, where VDM
  draws it), and GNOME's Adwaita icons, in colour for files and categories, one colour in the
  toolbar.
- **Breeze**: KDE Plasma's look: rounded corners, buttons and boxes that take the accent's edge
  under the pointer or when focused, KDE's check boxes and focus frame, KDE's title bar with the
  title centred and round buttons (on Windows, where VDM draws it), and KDE's Breeze icons.
- **Luna**: Windows XP's look: buttons shaded from white with an orange glow under the pointer,
  green ticks, square text boxes, progress in green blocks, a deep blue title bar with the title
  in bold (on Windows, where VDM draws it), and colourful icons drawn for VDM in that manner.
- **Aero**: Windows 7's look: glossy buttons that turn light blue under the pointer, quiet check
  boxes, a glossy green progress bar, a glassy title bar with the title on a soft glow (on
  Windows), and glossy icons drawn for VDM in that manner.
- **Aqua**: Mac OS X's look: gel buttons round at the ends (the default one blue), glossy check
  boxes, a blue focus ring, a blue gel progress bar, a grey title bar with small round buttons
  (on Windows), and icons drawn for VDM in that manner.
- **Emerald**: a white canvas with one near-black ink and a ladder of
  neutral greys for structure, emerald fills that always carry near-black text rather than white,
  6-point corners on every control, and Metro's one-colour icons.

![View → Theme open: Classic, Native, High contrast, Metro, Adwaita, Breeze, Luna, Aero, Aqua and Emerald, and Open themes folder](images/help/view-theme.webp)
*View → Theme switches at once, keeping the layout.*

<!-- pictures -->

- ![The main window's toolbar and categories in the Classic theme](images/help/theme-classic.webp)
  *Classic*
- ![The main window's toolbar and categories in the High contrast theme](images/help/theme-high-contrast.webp)
  *High contrast*
- ![The main window's toolbar and categories in the Adwaita theme](images/help/theme-adwaita.webp)
  *Adwaita*
- ![The main window's toolbar and categories in the Breeze theme](images/help/theme-breeze.webp)
  *Breeze*

Each has a light and a dark side: **Dark Mode support** and **Always dark** choose between
them as before. Theme files you put in the themes folder (**View → Theme → Open themes folder**)
are listed there too, and so are Base16 and pywal colour schemes (**View → Theme → Add a theme
file…**; **pywal** follows `wal` as it runs): [Themes](themes.md) says where that folder is, what
a theme file holds (`inherits`, colours, sizes, control shapes, icons), how a scheme's colours are
used, and how to make and share one.

## The tray icon

Closing the main window doesn't quit VDM. It hides in the notification area, and downloads, queues and schedules carry on. To make closing quit (a portable copy's folder can then be deleted), untick **Options → General → Keep running when closing the window**. If there is no icon for VDM at all — not in the notification area, nor behind the ^ hidden icons — the window minimizes to the taskbar instead, so downloads continue and there is a way back. An icon behind ^ can be clicked to bring the window back, and starting VDM again always does. On macOS the window closes into the Dock, as Mac apps' windows do: click VDM's icon in the Dock (or in the menu bar) to bring it back, and quit with **Cmd+Q** or **Volt Download Manager → Quit**.


- Click the tray icon to see what is downloading: a small panel over the icon lists each running download with its progress bar, how much has come of how much, its speed and the time left, and the progress window's **Pause** (then **Resume**; **Stop and save** for a live stream being recorded) and **Cancel** beside it. **Open Volt Download Manager** at its bottom brings the window back. Its **×**, **Esc**, a click elsewhere or another click on the icon closes it.
- Double-click the tray icon to bring the window back straight away (Windows).
- Right-click it for **Add new download**, **Add batch download**, **Downloads in progress**, **Speed Limiter**, **Scheduler**, the main download queue, **Options** and **Exit**.
- **Downloads in progress** lists the running downloads. Choose one to see its progress window.
- **Options → General → Show downloads when the notification area icon is clicked** is ticked in a new copy of VDM. Untick it and a click on the icon brings the window back (or hides it there while it is in front), as it did before the panel. An VDM that was set up before the panel keeps that click: tick it to have the panel.
- On Linux the panel depends on the desktop's tray. KDE Plasma and Xfce send VDM the click, so the panel opens beside the icon. GNOME's AppIndicator extension may open the icon's menu on a left click instead, or send no place for the click: the panel then opens at the top right of the screen, under GNOME's top bar. In a native Wayland session the compositor decides where the panel goes and may not give it the focus, so a click elsewhere doesn't close it there: use its **×** or click the icon again. If the panel doesn't suit your desktop, untick the option above.

Minimize hides the main window there too, while **Minimize to the notification area** is on in **Options → General**. It is on by default; where the tray has no icon, Minimize sends the window to the taskbar instead.

A download's progress window can go there as well, with its Minimize or with its **Hide to the notification area** button: a short dash with an arrow down to the corner.

On Windows that button is in the window's title bar, left of Minimize, and in the title bar's menu (Alt+Space). On Linux and macOS it's at the end of the tab row.

To bring the window back, choose it in **Downloads in progress**, or double-click the download in the list.

To quit, choose **Tasks → Exit** or **Exit** in the tray menu.

## Where VDM keeps its data

The download list and settings are in `%APPDATA%\voltdownloadmanager` (`downloads.json`); on Linux in `~/.local/share/voltdownloadmanager`, on a Mac in `~/Library/Application Support/voltdownloadmanager`. A portable copy keeps them in its `data` folder instead. Downloaded files go to your **Downloads** folder, sorted into a folder per category; you can change that in **Options → Save to**.

## Next steps

- [Download your first file →](guide-first-download.md)
- [Send browser downloads to VDM →](browser-integration.md)
- [Learn the download list →](download-list.md)
