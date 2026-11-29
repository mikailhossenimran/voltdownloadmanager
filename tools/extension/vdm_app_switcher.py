"""One-off: adds MikailLab's 9-dot app switcher to the extension's popup (the same component as
the MediaDock and AdBlocker - MikaiL popups: Blood Community, Portfolio, Applications, ClipKit).

    python -I tools/extension/vdm_app_switcher.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT = ROOT / "extension"

MARKUP = '''      <div class="app-switch" id="appSwitch">
        <button class="icon-btn app-switch-btn" id="appSwitchBtn" type="button" title="Our Services" aria-label="Switch between our services" aria-haspopup="true" aria-expanded="false">
          <svg viewBox="0 0 18 18" fill="currentColor" aria-hidden="true"><circle cx="3" cy="3" r="1.6"/><circle cx="9" cy="3" r="1.6"/><circle cx="15" cy="3" r="1.6"/><circle cx="3" cy="9" r="1.6"/><circle cx="9" cy="9" r="1.6"/><circle cx="15" cy="9" r="1.6"/><circle cx="3" cy="15" r="1.6"/><circle cx="9" cy="15" r="1.6"/><circle cx="15" cy="15" r="1.6"/></svg>
        </button>
        <div class="app-switch-panel" id="appSwitchPanel" role="menu" aria-hidden="true">
          <p class="app-switch-label">Our Services</p>
          <div class="app-switch-grid">
            <a class="app-switch-item" href="https://blood.mikaillab.com" target="_blank" rel="noopener" title="Find and donate blood across Bangladesh" role="menuitem"><span class="app-switch-icon">🩸</span><span class="app-switch-name">Blood Community</span></a>
            <a class="app-switch-item" href="https://mikaillab.com" target="_blank" rel="noopener" title="Mikail Hossain Imran's personal portfolio" role="menuitem"><span class="app-switch-icon">👤</span><span class="app-switch-name">Portfolio</span></a>
            <a class="app-switch-item" href="https://mikaillab.com/applications" target="_blank" rel="noopener" title="Web apps &amp; tools built by Mikail" role="menuitem"><span class="app-switch-icon">🧩</span><span class="app-switch-name">Applications</span></a>
            <a class="app-switch-item" href="https://clipkit.mikaillab.com" target="_blank" rel="noopener" title="ClipKit by MikaiL — download, convert &amp; edit video" role="menuitem"><span class="app-switch-icon">🎬</span><span class="app-switch-name">ClipKit</span></a>
          </div>
        </div>
      </div>
'''

CSS = '''
/* MikailLab's 9-dot app switcher (the same as the MediaDock and AdBlocker - MikaiL popups). */
.app-switch { position: relative; }
.app-switch-btn svg { display: block; width: 16px; height: 16px; }
.app-switch-panel {
  display: none; position: absolute; right: 0; top: calc(100% + 8px); z-index: 50; width: 232px; padding: 12px;
  background: var(--surface); color: var(--text); border: 1px solid var(--line); border-radius: 14px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, .28);
}
.app-switch-panel.open { display: block; }
.app-switch-label { margin: 0; padding: 0 4px 8px; font-size: 10.5px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; opacity: .65; }
.app-switch-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 4px; }
.app-switch-item {
  display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 10px 6px; border-radius: 8px;
  text-align: center; text-decoration: none; color: inherit; transition: background .15s;
}
.app-switch-item:hover, .app-switch-item:focus-visible { background: var(--hover); }
.app-switch-icon { font-size: 20px; line-height: 1; }
.app-switch-name { font-size: 10.5px; line-height: 1.25; opacity: .85; }
'''

JS = '''
// MikailLab's 9-dot app switcher: open/close, close on an outside click or Escape.
(function initAppSwitch() {
  const wrap = document.getElementById("appSwitch");
  const btn = document.getElementById("appSwitchBtn");
  const panel = document.getElementById("appSwitchPanel");
  if (!wrap || !btn || !panel) return;
  const close = () => {
    panel.classList.remove("open");
    btn.setAttribute("aria-expanded", "false");
    panel.setAttribute("aria-hidden", "true");
  };
  btn.addEventListener("click", (e) => {
    e.stopPropagation();
    const open = panel.classList.toggle("open");
    btn.setAttribute("aria-expanded", String(open));
    panel.setAttribute("aria-hidden", String(!open));
  });
  document.addEventListener("click", (e) => { if (!wrap.contains(e.target)) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && panel.classList.contains("open")) close(); });
})();
'''

html = EXT / "popup.html"
t = html.read_bytes().decode("utf-8")
anchor = '      <button id="gear" class="icon-btn" type="button"'
assert t.count(anchor) == 1 and "appSwitch" not in t
html.write_bytes(t.replace(anchor, MARKUP + anchor).encode("utf-8"))
for name, add in (("popup.css", CSS), ("popup.js", JS)):
    f = EXT / name
    s = f.read_bytes().decode("utf-8")
    assert "app-switch" not in s and "appSwitch" not in s
    f.write_bytes((s.rstrip("\n") + "\n" + add).encode("utf-8"))
print("app switcher added to the extension popup")
