// Made by App Switcher/scripts/files.mjs ext. Don't edit here.
// MikailLab's nine-dot app switcher: the ONE copy every site and extension uses.
//
//   <mikail-apps><!-- old markup: shown until (or if never) this script loads --></mikail-apps>
//
// Attributes (all optional): theme="light|dark" (default: follow the page), theme="auto"
// (a page that follows the system without saying so in color-scheme),
// lang="bn|en" (default: follow <html lang>). A coloured header can set the dots'
// colour with the CSS variable --mikail-apps-dot.
// The look and the list come from MikailApps.set(config); nothing else is remote.
(function () {
  "use strict";
  if (window.MikailApps) return;

  var BASE = "https://apps.mikaillab.com/";
  var config = null;
  var live = new Set();
  var SVG = "http://www.w3.org/2000/svg";

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  function dots() {
    var s = document.createElementNS(SVG, "svg");
    s.setAttribute("viewBox", "0 0 18 18");
    s.setAttribute("aria-hidden", "true");
    for (var i = 0; i < 9; i++) {
      var c = document.createElementNS(SVG, "circle");
      c.setAttribute("cx", 3 + (i % 3) * 6);
      c.setAttribute("cy", 3 + Math.floor(i / 3) * 6);
      c.setAttribute("r", "1.6");
      s.appendChild(c);
    }
    return s;
  }

  // The page's own light / dark choice. A page that says nothing is light.
  function pageTheme(auto) {
    var r = document.documentElement, t = r.getAttribute("data-theme");
    if (t === "dark" || t === "light") return t;
    if (r.classList.contains("dark")) return "dark";
    if (r.classList.contains("light")) return "light";
    var cs = auto ? "light dark" : getComputedStyle(r).colorScheme || "";
    var d = cs.indexOf("dark") >= 0, l = cs.indexOf("light") >= 0;
    if (d && l) return matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    return d ? "dark" : "light";
  }

  function css(d) {
    function pal(p) {
      return "--bg:" + p.bg + ";--text:" + p.text + ";--muted:" + p.muted + ";--line:" + p.line +
        ";--hover:" + p.hover + ";--dot:" + p.dot + ";";
    }
    return ":host{display:inline-flex;flex:none;position:relative;vertical-align:middle;" + pal(d.light) + "}" +
      ":host([hidden]){display:none}" +
      ":host([data-mode=dark]){" + pal(d.dark) + "}" +
      "*{box-sizing:border-box}" +
      "button{all:unset;box-sizing:border-box;width:36px;height:36px;border-radius:50%;display:flex;align-items:center;" +
      "justify-content:center;cursor:pointer;color:var(--mikail-apps-dot,var(--dot));transition:background .15s}" +
      "button:hover,button[aria-expanded=true]{background:color-mix(in srgb,currentColor 13%,transparent)}" +
      "button:focus-visible,a:focus-visible{outline:2px solid #3b82f6;outline-offset:1px}" +
      "button svg{width:18px;height:18px;fill:currentColor;display:block}" +
      ".panel{position:fixed;inset:auto;margin:0;z-index:2147483000;width:" + d.width + "px;max-width:calc(100vw - 16px);" +
      "padding:14px 12px 12px;border:1px solid var(--line);border-radius:" + d.radius + "px;background:var(--bg);color:var(--text);" +
      "box-shadow:0 24px 48px -12px rgba(0,0,0,.35);overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;" +
      "font-family:\"Segoe UI\",system-ui,-apple-system,Roboto,\"Noto Sans Bengali\",\"Hind Siliguri\",sans-serif;" +
      "font-size:13px;font-weight:400;line-height:1.3;letter-spacing:normal;text-align:center;text-transform:none;cursor:default}" +
      ".panel:not(.open){display:none}" +
      "h2{margin:0;padding:0 6px 10px;font-size:13px;font-weight:600;color:var(--muted);text-align:left}" +
      ".grid{display:grid;grid-template-columns:repeat(" + d.columns + ",minmax(0,1fr));gap:4px}" +
      "a{display:flex;flex-direction:column;align-items:center;gap:7px;padding:10px 4px;border-radius:" + d.itemRadius + "px;" +
      "color:inherit;text-decoration:none;transition:background .15s}" +
      "a:hover,a:focus-visible{background:var(--hover)}" +
      ".ic{width:" + d.iconSize + "px;height:" + d.iconSize + "px;display:flex;align-items:center;justify-content:center;" +
      "font-size:" + Math.round(d.iconSize * 0.8) + "px;line-height:1}" +
      ".ic img{width:100%;height:100%;object-fit:contain;display:block}" +
      ".nm{font-size:" + d.nameSize + "px;overflow-wrap:break-word;max-width:100%;display:-webkit-box;-webkit-box-orient:vertical;" +
      "-webkit-line-clamp:2;overflow:hidden}" +
      "@media (prefers-reduced-motion:no-preference){.panel.open{animation:in .14s ease-out}@keyframes in{from{opacity:0;transform:translateY(-4px)}}}";
  }

  class MikailAppsElement extends HTMLElement {
    static get observedAttributes() { return ["theme", "lang"]; }

    constructor() {
      super();
      this._open = false;
      this._own = null; // a config for this element only (the admin panel's preview)
      this._outside = this._outside.bind(this);
      this._key = this._key.bind(this);
      this._place = this._place.bind(this);
      this._theme = this._theme.bind(this);
    }

    connectedCallback() {
      live.add(this);
      this._watch = new MutationObserver(() => { this._theme(); this._lang(); });
      this._watch.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "data-theme", "style", "lang"] });
      this._mq = matchMedia("(prefers-color-scheme: dark)");
      this._mq.addEventListener("change", this._theme);
      this.render();
    }

    disconnectedCallback() {
      this.close();
      live.delete(this);
      if (this._watch) this._watch.disconnect();
      if (this._mq) this._mq.removeEventListener("change", this._theme);
    }

    attributeChangedCallback() { if (this.isConnected) { this._theme(); this._lang(); } }

    set config(c) { this._own = c; this.render(); }

    isBn() {
      var l = this.getAttribute("lang") || document.documentElement.lang || "";
      return l.toLowerCase().indexOf("bn") === 0;
    }

    _lang() { if (this.shadowRoot && this._bn !== this.isBn()) this.render(); }

    _theme() {
      var t = this.getAttribute("theme");
      if (t !== "dark" && t !== "light") t = pageTheme(t === "auto");
      if (this.getAttribute("data-mode") !== t) this.setAttribute("data-mode", t);
    }

    render() {
      var c = this._own || config;
      if (!c || !this.isConnected) return; // the old markup stays visible
      var wasOpen = this._open;
      this.close();
      // With a shadow root and no <slot>, the old markup inside is simply not shown.
      var root = this.shadowRoot || this.attachShadow({ mode: "open" });
      var bn = this._bn = this.isBn();
      var ext = /extension:$/.test(location.protocol);
      var say = function (en, b) { return (bn && b) || en; };

      var style = el("style");
      style.textContent = css(c.design);

      var btn = this._btn = el("button");
      btn.type = "button";
      btn.setAttribute("part", "button");
      btn.setAttribute("aria-label", say(c.title.en, c.title.bn));
      btn.title = say(c.title.en, c.title.bn);
      btn.setAttribute("aria-expanded", "false");
      btn.appendChild(dots());
      btn.addEventListener("click", () => { if (this._open) this.close(); else this.open(); });

      var panel = this._panel = el("div", "panel");
      if ("popover" in panel) panel.popover = "manual"; // top layer: no header can clip it
      panel.appendChild(el("h2", "", say(c.title.en, c.title.bn)));
      var grid = panel.appendChild(el("div", "grid"));
      c.items.forEach((it) => {
        if (ext && it.ext === false) return;
        var a = el("a");
        a.href = it.url;
        a.target = "_blank";
        a.rel = "noopener";
        var d = say(it.desc, it.descBn);
        if (d) a.title = d;
        var ic = el("span", "ic");
        if (it.img) {
          var im = el("img");
          im.src = /^(data:|blob:)/.test(it.img) ? it.img : BASE + it.img;
          im.alt = "";
          im.loading = "lazy";
          im.addEventListener("error", function () { ic.textContent = it.emoji || "🧩"; });
          ic.appendChild(im);
        } else ic.textContent = it.emoji || "🧩";
        a.appendChild(ic);
        a.appendChild(el("span", "nm", say(it.name, it.nameBn)));
        a.addEventListener("click", () => this.close());
        grid.appendChild(a);
      });

      root.replaceChildren(style, btn, panel);
      this._theme();
      if (wasOpen) this.open();
    }

    open() {
      if (this._open || !this._panel) return;
      this._open = true;
      var p = this._panel;
      p.classList.add("open");
      if (p.popover && p.showPopover) try { p.showPopover(); } catch (e) { /* stays a plain fixed box */ }
      // A browser-action popup is only as tall as its page: make room first.
      if (/extension:$/.test(location.protocol)) {
        this._minH = document.body.style.minHeight;
        var need = Math.ceil(this._btn.getBoundingClientRect().bottom + 8 + p.scrollHeight + 12);
        document.body.style.minHeight = Math.min(need, 580) + "px";
      }
      this._btn.setAttribute("aria-expanded", "true");
      this._place();
      document.addEventListener("click", this._outside, true);
      document.addEventListener("keydown", this._key, true);
      window.addEventListener("resize", this._place);
      window.addEventListener("scroll", this._place, { capture: true, passive: true });
    }

    close() {
      if (!this._open) return;
      this._open = false;
      var p = this._panel;
      if (p.popover && p.hidePopover) try { p.hidePopover(); } catch (e) { /* not shown as a popover */ }
      p.classList.remove("open");
      this._btn.setAttribute("aria-expanded", "false");
      if (this._minH !== undefined) { document.body.style.minHeight = this._minH; this._minH = undefined; }
      document.removeEventListener("click", this._outside, true);
      document.removeEventListener("keydown", this._key, true);
      window.removeEventListener("resize", this._place);
      window.removeEventListener("scroll", this._place, true);
    }

    _outside(e) { if (e.composedPath().indexOf(this) < 0) this.close(); }

    _key(e) { if (e.key === "Escape") { this.close(); this._btn.focus(); } }

    // Under the button, its right edge on the button's; centred on a phone; never off screen.
    _place() {
      var p = this._panel, b = this._btn.getBoundingClientRect();
      var vw = document.documentElement.clientWidth, vh = window.innerHeight, w = p.offsetWidth;
      var left = vw < 600 ? (vw - w) / 2 : Math.max(8, Math.min(b.right - w, vw - w - 8));
      var top = Math.max(8, b.bottom + 8);
      p.style.left = Math.round(left) + "px";
      p.style.top = Math.round(top) + "px";
      p.style.maxHeight = Math.max(160, vh - top - 12) + "px";
    }
  }

  window.MikailApps = {
    set: function (c) {
      if (!c || !c.items || !c.design || !c.title) return;
      config = c;
      live.forEach(function (n) { n.render(); });
    },
  };
  if (!customElements.get("mikail-apps")) customElements.define("mikail-apps", MikailAppsElement);
})();

// The nine-dot menu inside a browser extension. Browsers allow no remote code in one, so the
// component above is packed with the extension; only the list and the colours (JSON, no code)
// come from apps.mikaillab.com, and only when the person opens the menu.
//
//   <mikail-apps></mikail-apps> <script src="mikail-apps.js"></script>
//   data-dark="css selector": the popup is dark while <html> or <body> matches it.
(function (packed) {
  "use strict";
  var KEY = "mikail-apps", now = packed, asked = false;

  function usable(c) {
    return c && c.v > now.v && c.title && c.design && c.design.light && c.design.dark && Array.isArray(c.items) &&
      c.items.length > 0 && c.items.every(function (i) { return /^https:\/\//.test(i.url); });
  }
  try { // the list of the last time, newer than the packed one
    var saved = JSON.parse(localStorage.getItem(KEY));
    if (usable(saved)) now = saved;
  } catch (e) { /* nothing saved */ }

  function themes() {
    document.querySelectorAll("mikail-apps[data-dark]").forEach(function (n) {
      var q = n.getAttribute("data-dark");
      n.setAttribute("theme", document.documentElement.matches(q) || document.body.matches(q) ? "dark" : "light");
    });
  }
  themes();
  new MutationObserver(themes).observe(document.body, { attributes: true, attributeFilter: ["class", "data-theme"] });

  MikailApps.set(now);

  document.addEventListener("click", function (e) {
    if (asked || !e.target.closest || !e.target.closest("mikail-apps")) return;
    asked = true;
    fetch("https://apps.mikaillab.com/config.json", { credentials: "omit", referrerPolicy: "no-referrer" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (c) {
        if (!usable(c)) return;
        now = c;
        try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) { /* asked again next time */ }
        MikailApps.set(c);
      })
      .catch(function () { asked = false; }); // offline: the list it has
  }, true);
})({"v":3,"title":{"en":"Our Services","bn":"আমাদের সেবা"},"design":{"light":{"bg":"#ffffff","text":"#1f2937","muted":"#6b7280","line":"#e5e7eb","hover":"#f1f4f9","dot":"#5f6673"},"dark":{"bg":"#171b26","text":"#e6e9f0","muted":"#9aa3b5","line":"#2b3142","hover":"#242a3a","dot":"#b4bccb"},"columns":3,"width":320,"radius":18,"itemRadius":12,"iconSize":36,"nameSize":11},"items":[{"id":"portfolio","name":"Portfolio","nameBn":"পোর্টফোলিও","desc":"Mikail Hossain Imran's personal portfolio","descBn":"মিকাইল হোসেন ইমরানের ব্যক্তিগত পোর্টফোলিও","url":"https://mikaillab.com/","emoji":"👤","img":"i/d051b4c7d2b1a509.webp","ext":true},{"id":"blood-community","name":"Blood Community","nameBn":"ব্লাড কমিউনিটি","desc":"Find and donate blood across Bangladesh","descBn":"বাংলাদেশ জুড়ে রক্ত খুঁজুন ও দান করুন","url":"https://blood.mikaillab.com/","emoji":"🩸","img":"","ext":true},{"id":"cricket-pilot","name":"Cricket Pilot","nameBn":"ক্রিকেট পাইলট","desc":"Live-cricket graphics for OBS","descBn":"OBS-এর জন্য লাইভ ক্রিকেট গ্রাফিক্স","url":"https://mikaillab.com/applications/cricket-pilot","emoji":"🏏","img":"i/4222536383f050ba.webp","ext":true},{"id":"volt-download-manager","name":"Volt Download Manager","nameBn":"","desc":"A fast download manager for Windows","descBn":"উইন্ডোজের দ্রুত ডাউনলোড ম্যানেজার","url":"https://vdm.mikaillab.com/","emoji":"⚡","img":"i/c32225c61d59e755.webp","ext":true},{"id":"clipkit","name":"ClipKit","nameBn":"","desc":"Download, convert & edit video","descBn":"ভিডিও ডাউনলোড, কনভার্ট ও এডিট","url":"https://clipkit.mikaillab.com/","emoji":"🎬","img":"i/dc572c34056de8c8.webp","ext":true},{"id":"video-to-audio-converter","name":"Video to Audio Converter","nameBn":"","desc":"Any video in, any audio format out","descBn":"যেকোনো ভিডিও থেকে অডিও","url":"https://vac.mikaillab.com/","emoji":"🎧","img":"i/765ca319959d6f1d.webp","ext":true},{"id":"image-converter","name":"Image Converter","nameBn":"","desc":"Any image in, any format out","descBn":"যেকোনো ছবি যেকোনো ফরম্যাটে","url":"https://imc.mikaillab.com/","emoji":"🖼️","img":"i/0aafa45bcdf60dc1.webp","ext":true},{"id":"bazarbondhu","name":"BazarBondhu","nameBn":"বাজারবন্ধু","desc":"Bangla grocery list and expense tracker","descBn":"বাজারের ফর্দ ও খরচের হিসাব","url":"https://bazar.mikaillab.com/","emoji":"🛍️","img":"i/fbbf908e97d496f1.webp","ext":true},{"id":"lekha-keyboard","name":"Lekha Keyboard","nameBn":"লেখা কীবোর্ড","desc":"Bangla phonetic keyboard that translates as you type","descBn":"বাংলা ফোনেটিক কীবোর্ড, লেখার সাথে অনুবাদ","url":"https://mikaillab.com/applications/lekha-keyboard","emoji":"⌨️","img":"i/58d4e338242cdfd9.webp","ext":true},{"id":"work-tracker","name":"Work Tracker","nameBn":"","desc":"Know where your work time goes","descBn":"কাজের সময় কোথায় যায়, জানুন","url":"https://wtr.mikaillab.com/","emoji":"⏱️","img":"i/5a6e6e60439e6089.webp","ext":true},{"id":"mediadock","name":"MediaDock","nameBn":"","desc":"Picture-in-Picture, Auto Scroll and image downloads for Chrome","descBn":"Chrome-এ PiP, অটো স্ক্রল ও ছবি ডাউনলোড","url":"https://mikaillab.com/extensions/mediadock","emoji":"📥","img":"i/fbd8214e38fcb994.webp","ext":true},{"id":"adblocker-mikail","name":"AdBlocker","nameBn":"","desc":"Block ads on every website","descBn":"সব ওয়েবসাইটে বিজ্ঞাপন বন্ধ","url":"https://mikaillab.com/extensions/adblocker-mikail","emoji":"🛡️","img":"i/78680d0080cd5d97.webp","ext":true},{"id":"applications","name":"Applications","nameBn":"অ্যাপ্লিকেশন","desc":"Web apps & tools built by Mikail","descBn":"মিকাইলের তৈরি ওয়েব অ্যাপ ও টুলস","url":"https://mikaillab.com/applications","emoji":"🧩","img":"","ext":true}]});
