//! VDM: the Premium window (Help → Get Premium, the status bar's badge, and every Premium
//! feature a free copy reaches for): the licence's state, what Premium adds, the prices and
//! where to buy, and the box to activate a key (license.rs asks the licence server).

use egui::Context;

use crate::dialogs::{Outcome, window};
use crate::winui::{self, ButtonKind, r};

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
            [470.0, 300.0],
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
                let prices = crate::i18n::t("Weekly \u{9f3}49 \u{b7} Monthly \u{9f3}149 \u{b7} Yearly \u{9f3}999 \u{b7} one PC per key");
                winui::text(&p, o.x + 14.0, y, prices, ink);
                y += 20.0;
                if winui::link(ui, &p, o.x + 14.0, y, "Buy Premium on WhatsApp", "premium-buy") && !crate::offscreen() {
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
                    r(o, 376.0, 266.0, 80.0, 21.0),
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
