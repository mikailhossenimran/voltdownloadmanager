//! VDM: the Premium window (Help → Get Premium, the status bar's badge, and every Premium
//! feature a free copy reaches for): the licence's state, what Premium adds, the prices and
//! where to buy, and the box to activate a key (license.rs asks the licence server).

use egui::Context;

use crate::dialogs::{Outcome, window};
use crate::winui::{self, ButtonKind, r};

/// The licence at the menu bar's far end (`o`, `width`: the bar's): "Free User | Upgrade →" in
/// amber, "Premium · 7 days left" in green; true when clicked (the Premium window opens). Left
/// out when the bar's titles (a long translation) would reach it.
pub fn bar_pill(ui: &egui::Ui, o: egui::Pos2, width: f32) -> bool {
    use egui::{Color32, Rect, Sense, pos2, vec2};
    let p = ui.painter().clone();
    let (label, on) = pill_text();
    let tw = winui::text_width(&p, &label);
    let (w, h) = (tw + 20.0, 16.0);
    let x = o.x + width - w - 8.0;
    let titles_end = crate::chrome::menus(&p)
        .last()
        .map_or(0.0, |(_, tx, tw, _)| o.x + tx + tw);
    if x < titles_end + 12.0 {
        return false;
    }
    let rc = winui::rect(Rect::from_min_size(pos2(x, o.y + 1.0), vec2(w, h)));
    let resp = ui
        .interact(rc, egui::Id::unique("vdm-premium-pill"), Sense::click())
        .on_hover_cursor(egui::CursorIcon::PointingHand);
    winui::expose(&resp, egui::Role::Button, &label, true, None);
    let dark = ui.visuals().dark_mode;
    let (bg, border, ink) = match (on, dark) {
        (false, false) => (
            Color32::from_rgb(0xff, 0xf3, 0xdc),
            Color32::from_rgb(0xf0, 0xb4, 0x5a),
            Color32::from_rgb(0x9a, 0x5b, 0x08),
        ),
        (false, true) => (
            Color32::from_rgb(0x4a, 0x35, 0x12),
            Color32::from_rgb(0xb7, 0x7d, 0x24),
            Color32::from_rgb(0xff, 0xd3, 0x8a),
        ),
        (true, false) => (
            Color32::from_rgb(0xe3, 0xf7, 0xea),
            Color32::from_rgb(0x5c, 0xc0, 0x84),
            Color32::from_rgb(0x12, 0x6b, 0x38),
        ),
        (true, true) => (
            Color32::from_rgb(0x13, 0x3d, 0x24),
            Color32::from_rgb(0x2f, 0x8f, 0x55),
            Color32::from_rgb(0x9b, 0xe8, 0xb8),
        ),
    };
    let fill = if resp.hovered() { border.gamma_multiply(0.35) } else { bg };
    p.rect_filled(rc, 8.0, fill);
    p.rect_stroke(rc, 8.0, egui::Stroke::new(1.0, border), egui::StrokeKind::Inside);
    winui::text(&p, x + 10.0, o.y + 13.0, &label, ink);
    winui::show_focus(ui, &resp, rc.expand(1.0));
    resp.clicked()
}

/// The pill's words and whether Premium (or its trial) is on.
fn pill_text() -> (String, bool) {
    let (badge, on) = crate::license::badge();
    if !on {
        // i18n: the menu bar's far end in a free copy: opens the Premium window
        return (crate::i18n::t("Free User | Upgrade \u{2192}").to_owned(), false);
    }
    let trial = crate::license::snapshot()
        .entitlement
        .is_some_and(|e| e.tier == vdm_tools::license::Tier::Trial);
    if trial {
        // i18n: the menu bar's far end during the trial; {badge} = "Premium trial · 3 days left"
        let s = crate::i18n::fmt(crate::i18n::t("{badge} | Upgrade \u{2192}"), &[("badge", &badge)]);
        return (s, true);
    }
    (badge, true)
}

/// The window: `feature` names the Premium feature that opened it, if one did.
#[derive(Default)]
pub struct Premium {
    feature: Option<&'static str>,
    key: String,
    sent: bool,
}

impl Premium {
    pub fn new(feature: Option<&'static str>) -> Self {
        Premium {
            feature,
            ..Premium::default()
        }
    }

    pub fn show(&mut self, ctx: &Context, rt: &tokio::runtime::Handle) -> Outcome<()> {
        let state = crate::license::snapshot();
        let premium = crate::license::premium();
        window(
            ctx,
            "premium",
            crate::i18n::t("Volt Download Manager Premium"),
            [470.0, 262.0],
            false,
            winui::BG(),
            |ui, o| {
                let p = ui.painter().clone();
                let ink = winui::TEXT();
                let mut y = o.y + 22.0;
                // What opened it.
                if let Some(feature) = self.feature.filter(|_| !premium) {
                    let line = crate::i18n::fmt(
                        // i18n: Premium window: a free copy reached for a Premium feature; {feature} = its name
                        crate::i18n::t("{feature} is a Premium feature."),
                        &[("feature", crate::i18n::t(feature))],
                    );
                    winui::text(&p, o.x + 14.0, y, &line, winui::ERROR());
                    y += 22.0;
                }
                // The licence now.
                let (badge, on) = crate::license::badge();
                winui::text(&p, o.x + 14.0, y, &badge, if on { winui::TEXT() } else { winui::MUTED() });
                if let (true, Some(key)) = (on, &state.key) {
                    let w = winui::text_width(&p, &badge);
                    winui::text(&p, o.x + 24.0 + w, y, key, winui::MUTED());
                }
                y += 24.0;
                // What Premium adds.
                let adds = crate::i18n::t(
                    "Premium: up to 32 connections per download, any number at once, video in 1080p, 2K, 4K and 8K, MP3 320 kbps and FLAC, playlists and channels, torrents, image galleries, Link grabber and batch downloads, queues and the scheduler, site rules and proxies, and every theme.",
                );
                let lines = winui::paragraph(&p, o.x + 14.0, y, adds, ink, o.x + 456.0, 13.0);
                y += 13.0 * lines as f32 + 12.0;
                // No prices here (they change on the website, never needing a new build).
                let plans = crate::i18n::t("Weekly, monthly, yearly and lifetime plans \u{b7} keys for one or two PCs");
                winui::text(&p, o.x + 14.0, y, plans, ink);
                y += 20.0;
                if winui::link(ui, &p, o.x + 14.0, y, "See plans and prices", "premium-plans") && !crate::offscreen() {
                    crate::launch::open(crate::license::PLANS_URL);
                }
                let plans_w = winui::text_width(&p, crate::i18n::t("See plans and prices"));
                if winui::link(ui, &p, o.x + 34.0 + plans_w, y, "Buy Premium on WhatsApp", "premium-buy")
                    && !crate::offscreen()
                {
                    crate::launch::open(crate::license::BUY_URL);
                }
                y += 26.0;

                // The key.
                winui::text(&p, o.x + 14.0, y + 2.0, crate::i18n::t("License key"), ink);
                let edit_rc = r(o, 100.0, y - o.y - 13.0, 250.0, 21.0);
                let edit = winui::edit(ui, edit_rc, &mut self.key, !state.busy, false);
                if ui.memory(|m| m.focused().is_none()) && !premium {
                    edit.request_focus();
                }
                let activate = winui::button(
                    ui,
                    r(o, 358.0, y - o.y - 13.0, 98.0, 21.0),
                    "Activate",
                    ButtonKind::Default,
                    state.busy,
                    None,
                )
                .clicked();
                y += 24.0;
                // The answer.
                let (msg, colour) = if state.busy {
                    (crate::i18n::t("Checking the key\u{2026}").to_owned(), winui::MUTED())
                } else if let (true, Some(e)) = (self.sent, &state.error) {
                    (crate::license::error_text(e), winui::ERROR())
                } else if self.sent && state.activated {
                    (crate::i18n::t("Premium is on. Thank you!").to_owned(), winui::TEXT())
                } else {
                    (String::new(), ink)
                };
                if !msg.is_empty() {
                    winui::fit(ui, &p, o.x + 100.0, y, &msg, colour, o.x + 456.0, "premium-msg");
                }
                let enter = winui::enter_pressed(ui);
                if (activate || enter) && !state.busy {
                    match vdm_tools::license::normalise_key(&self.key) {
                        Some(key) => {
                            self.key.clone_from(&key);
                            self.sent = true;
                            crate::license::refresh(rt, Some(key), Some(ctx.clone()));
                        }
                        None => {
                            self.sent = true;
                            if let Ok(mut s) = crate::license::state_mut() {
                                s.error = Some("invalid_key".into());
                            }
                        }
                    }
                }

                let close = winui::button(
                    ui,
                    r(o, 376.0, 228.0, 80.0, 21.0),
                    "Close",
                    ButtonKind::Normal,
                    false,
                    None,
                )
                .clicked();
                if close || winui::escape_pressed(ui) {
                    return Outcome::Closed;
                }
                Outcome::Open
            },
        )
    }
}
