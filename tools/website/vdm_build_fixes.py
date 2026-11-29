"""One-off: takes upstream's services and credits that aren't VDM's out of tools/website/build.py
(Statcounter project, ratings/stats Worker, Sponsors links, author), and empties the
store figures cache. Each replacement must match exactly the given count.

    python -I tools/website/vdm_build_fixes.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
f = ROOT / "tools" / "website" / "build.py"
t = f.read_bytes().decode("utf-8")

PAIRS = [
    # No ratings / stats Worker of VDM's yet: no widget, no live tallies.
    ('RATINGS_API_LIVE = "https://ratings.vdm.mikaillab.com/api/ratings"', 'RATINGS_API_LIVE = ""', 1),
    ('TURNSTILE_SITEKEY_LIVE = "0x4AAAAAAGPdSmAxeZS1XKuZ"', 'TURNSTILE_SITEKEY_LIVE = ""', 1),
    ('STATS_API_LIVE = "https://ratings.vdm.mikaillab.com/api/stats"', 'STATS_API_LIVE = ""', 1),
    # Upstream's Statcounter project counts upstream's visits: none on VDM's site.
    ('    return "" if os.environ.get("VDM_SITE_NO_STATS") == "1" else STATCOUNTER',
     '    return ""  # VDM: no visit counter (upstream\'s Statcounter project is not ours)', 1),
    # The tallies board (upstream's add-on users and downloads): left out.
    ('def tallies_board() -> str:\n    baked = baked_figures()',
     'def tallies_board() -> str:\n    return ""  # VDM: no store listing yet, no figures shown\n    baked = baked_figures()', 1),
    # Sponsors: none.
    ('        <a class="icon-btn top-sponsor" href="{SPONSORS}" aria-label="Sponsor the creator on GitHub" title="Sponsor"><svg aria-hidden="true"><use href="#i-heart"/></svg></a>\n', '', 1),
    ('            <a href="{SPONSORS}">Sponsor</a>\n', '', 1),
    ('          <a class="text-link foot-star" href="{SPONSORS}"><svg aria-hidden="true"><use href="#i-heart"/></svg> Sponsor the creator</a>\n', '', 1),
    ('SPONSORS = "https://github.com/sponsors/anefzaoui"', 'SPONSORS = "https://github.com/mikailhossenimran/voltdownloadmanager"', 1),
    # Credits
    ('Free, open source and written from scratch in Rust.</p>',
     'Free, open source and written in Rust, based on Volt Download Manager.</p>', 1),
    ('        <p>© {year} Ahmed Nefzaoui and contributors</p>',
     '        <p>© {year} MikaiL · based on <a href="https://github.com/mikailhossenimran/voltdownloadmanager">Volt Download Manager</a> © Ahmed Nefzaoui and contributors</p>', 1),
    ('"author": {"@type": "Person", "name": "Ahmed Nefzaoui", "url": "https://github.com/anefzaoui"},',
     '"author": {"@type": "Person", "name": "MikaiL", "url": "https://github.com/mikailhossenimran"},', 1),
    ('"author": {"@type": "Person", "name": "Ahmed Nefzaoui"}})', '"author": {"@type": "Person", "name": "MikaiL"}})', 1),
    ('  <author><name>Ahmed Nefzaoui</name></author>', '  <author><name>MikaiL</name></author>', 1),
]
for old, new, want in PAIRS:
    n = t.count(old)
    if n != want:
        raise SystemExit(f"build.py: expected {want}, found {n}: {old[:80]!r}")
    t = t.replace(old, new)
f.write_bytes(t.encode("utf-8"))
print("fixed tools/website/build.py")

# Upstream's store figures are upstream's: VDM's extension isn't listed yet.
(ROOT / "website" / "content" / "stores.json").write_text("{}\n", encoding="utf-8", newline="\n")
print("emptied website/content/stores.json")
