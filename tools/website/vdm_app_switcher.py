"""One-off: adds MikailLab's brand-wide 9-dot app switcher to VDM's site header (as on
clipkit.mikaillab.com, mikaillab.com and blood.mikaillab.com; the canonical list is
mikaillab-portfolio/data/brand.ts: Blood Community, Portfolio, Applications).

    python -I tools/website/vdm_app_switcher.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

SWITCHER = '''        <div class="app-switch" id="appSwitch">
          <button class="icon-btn app-switch-btn" id="appSwitchBtn" type="button" aria-label="Switch between our services" aria-expanded="false" aria-controls="appSwitchPanel" title="Our services">
            <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><circle cx="3" cy="3" r="1.6"/><circle cx="9" cy="3" r="1.6"/><circle cx="15" cy="3" r="1.6"/><circle cx="3" cy="9" r="1.6"/><circle cx="9" cy="9" r="1.6"/><circle cx="15" cy="9" r="1.6"/><circle cx="3" cy="15" r="1.6"/><circle cx="9" cy="15" r="1.6"/><circle cx="15" cy="15" r="1.6"/></svg>
          </button>
          <div class="app-switch-panel" id="appSwitchPanel">
            <p class="app-switch-label">Our Services</p>
            <div class="app-switch-grid">
              <a class="app-switch-item" href="https://blood.mikaillab.com" target="_blank" rel="noopener" title="Find and donate blood across Bangladesh"><span class="app-switch-icon" aria-hidden="true">🩸</span><span class="app-switch-name">Blood Community</span></a>
              <a class="app-switch-item" href="https://mikaillab.com" target="_blank" rel="noopener" title="Mikail Hossain Imran's personal portfolio"><span class="app-switch-icon" aria-hidden="true">👤</span><span class="app-switch-name">Portfolio</span></a>
              <a class="app-switch-item" href="https://mikaillab.com/applications" target="_blank" rel="noopener" title="Web apps &amp; tools built by Mikail"><span class="app-switch-icon" aria-hidden="true">🧩</span><span class="app-switch-name">Applications</span></a>
            </div>
          </div>
        </div>
'''

CSS = '''
/* MikailLab's 9-dot app switcher (same list on every MikailLab site: mikaillab-portfolio/data/brand.ts). */
.app-switch { position: relative; }
.icon-btn.app-switch-btn svg { width: 18px; height: 18px; fill: currentColor; }
.app-switch-panel {
  display: none; position: fixed; left: 50%; top: 64px; transform: translateX(-50%);
  width: 85vw; max-width: 256px; z-index: 60; padding: 12px;
  background: var(--paper); color: var(--ink); border: 1px solid var(--line); border-radius: 16px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, .35);
}
.app-switch-panel.open { display: block; }
.app-switch-label { margin: 0; padding: 0 8px 8px; font-size: 11px; font-weight: 650; color: var(--ink-3, #6b7280); }
.app-switch-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; }
.app-switch-item {
  display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 8px;
  border-radius: 12px; text-align: center; text-decoration: none; color: inherit; transition: background .12s;
}
.app-switch-item:hover, .app-switch-item:focus-visible { background: var(--paper-2, #f3f4f6); }
.app-switch-icon { font-size: 22px; line-height: 1; }
.app-switch-name { font-size: 10px; line-height: 1.25; opacity: .8; }
@media (min-width: 768px) {
  .app-switch-panel { position: absolute; left: auto; right: 0; top: calc(100% + 8px); transform: none; width: 256px; }
}
'''

JS = '''
// MikailLab's 9-dot app switcher: open/close, close on an outside click or Escape.
(function () {
  var wrap = document.getElementById("appSwitch");
  var btn = document.getElementById("appSwitchBtn");
  var panel = document.getElementById("appSwitchPanel");
  if (!wrap || !btn || !panel) return;
  function close() { panel.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
  btn.addEventListener("click", function (e) {
    e.stopPropagation();
    var open = panel.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
  document.addEventListener("click", function (e) { if (!wrap.contains(e.target)) close(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
})();
'''

build = ROOT / "tools" / "website" / "build.py"
t = build.read_bytes().decode("utf-8")
anchor = '        <button class="icon-btn theme" type="button"'
assert t.count(anchor) == 1 and "appSwitch" not in t
build.write_bytes(t.replace(anchor, SWITCHER + anchor).encode("utf-8"))

for name, add in (("styles.css", CSS), ("main.js", JS)):
    f = ROOT / "website" / name
    s = f.read_bytes().decode("utf-8")
    assert "app-switch" not in s
    f.write_bytes((s.rstrip("\n") + "\n" + add).encode("utf-8"))
print("app switcher added: build.py header, styles.css, main.js")
