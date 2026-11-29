# Notice

**Volt Download Manager (VDM)** is a modified version (a fork) of
**Mister Download Manager** by Ahmed Nefzaoui and contributors,
<https://github.com/anefzaoui/misterdownloadmanager>, based on its commit `cc3238d`
(2026-11-28, version 0.5.2).

- Original work: Copyright (C) 2026 Ahmed Nefzaoui and contributors.
- Modifications: Copyright (C) 2026 Mikail Hossain Imran (MikaiL).

Both are free software under the GNU General Public License, version 3 or (at your option)
any later version. See [LICENSE](LICENSE). VDM comes with ABSOLUTELY NO WARRANTY.

## What VDM changed

- The name, the short name (VDM), the app icon and the artwork.
- Every runtime identifier (data folder, browser-helper name, bundle ids, extension ids), so VDM
  and Mister Download Manager can be installed side by side without touching each other's data.
- The update source and the release signing key: VDM updates itself only from its own
  download server (https://dl.mikaillab.com/vdm/), signed with VDM's own key.

The rename was done by [tools/rebrand/rebrand.py](tools/rebrand/rebrand.py), which can be run
again after merging new upstream commits.

"Mister Download Manager" and its logo belong to their author. VDM is not affiliated with or
endorsed by Mister Download Manager or its author. The third-party parts each keep their own
licences, listed in [ATTRIBUTION.md](ATTRIBUTION.md).

## Source code

VDM's complete source code is at <https://github.com/mikailhossenimran/voltdownloadmanager>.
Every release's source is the tagged commit of that release (tag `vX.Y.Z`).
