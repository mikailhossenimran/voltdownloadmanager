//! VDM: Premium. The licence state (free, trial, premium) as VDM's licence server last signed it
//! (vdm_tools::license), kept in `license.json` in the data folder so it holds offline, and
//! asked again at start, every six hours and when the user enters a key (premium.rs, the
//! Activate Premium window). `premium()` is what every Premium feature asks.

use std::sync::{OnceLock, RwLock};
use std::time::Duration;

use serde::{Deserialize, Serialize};
use vdm_tools::license::{self as lic, Entitlement, Tier};

/// What a free copy keeps: connections per download, downloads at once, the highest video
/// quality (its height) and audio bitrate (kbit/s).
pub const FREE_CONNECTIONS: u32 = 4;
pub const FREE_SIMULTANEOUS: usize = 2;
pub const FREE_MAX_HEIGHT: u32 = 720;
pub const FREE_MAX_AUDIO_KBPS: u32 = 128;
/// The themes a free copy offers.
pub const FREE_THEMES: [&str; 2] = ["classic", "native"];
/// Where to buy (WhatsApp, the owner's number, as on mikaillab.com).
/// The website's plans, how to activate a key, and the developer's contacts.
pub const PLANS_URL: &str = "https://vdm.mikaillab.com/#pricing";
pub const ACTIVATE_URL: &str = "https://vdm.mikaillab.com/#activate";
pub const CONTACT_URL: &str = "https://vdm.mikaillab.com/#contact";
pub const BUY_URL: &str = "https://wa.me/8801730524440?text=Hi%2C%20I%20want%20to%20buy%20Volt%20Download%20Manager%20Premium.";

/// The licence as last known.
#[derive(Debug, Clone, Default)]
pub struct State {
    pub entitlement: Option<Entitlement>,
    /// The key in use, masked (VDM-AB12-****-CD34), for a premium licence.
    pub key: Option<String>,
    /// Why the last key given wasn't taken, or why the server couldn't be asked.
    pub error: Option<String>,
    /// A check is on its way.
    pub busy: bool,
    /// The last key activation went through.
    pub activated: bool,
}

#[derive(Serialize, Deserialize, Default)]
struct Saved {
    token: String,
    #[serde(default)]
    key: Option<String>,
}

fn state() -> &'static RwLock<State> {
    static S: OnceLock<RwLock<State>> = OnceLock::new();
    S.get_or_init(|| RwLock::new(load()))
}

fn now() -> i64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs() as i64)
        .unwrap_or(0)
}

/// This PC's id for the licence server (a hash, never the identity itself): from the
/// motherboard (SMBIOS), which a new Windows install keeps, so a key bought for this PC
/// activates again after one; else from the system's machine id (`legacy_device`).
pub fn device() -> &'static str {
    static D: OnceLock<String> = OnceLock::new();
    D.get_or_init(|| {
        #[cfg(windows)]
        if let Some(hw) = crate::win32::hardware_identity() {
            return lic::hardware_device_id(&hw);
        }
        legacy_id()
    })
}

/// The id older copies sent (the machine id's hash): the server moves what was bound to it.
pub fn legacy_device() -> Option<&'static str> {
    static L: OnceLock<String> = OnceLock::new();
    let l = L.get_or_init(legacy_id);
    (l != device()).then_some(l.as_str())
}

fn legacy_id() -> String {
    {
        #[cfg(windows)]
        let machine = crate::win32::machine_guid();
        #[cfg(not(windows))]
        let machine = crate::unix::machine_guid();
        let machine = machine.unwrap_or_else(|| {
            let file = vdm_ipc::data_dir().map(|d| d.join("device-id"));
            if let Some(id) = file.as_ref().and_then(|f| std::fs::read_to_string(f).ok()) {
                return id.trim().to_owned();
            }
            let id = format!("{:032x}", rand_u128());
            if let Some(f) = file {
                let _ = std::fs::write(f, &id);
            }
            id
        });
        lic::device_id(&machine)
    }
}

fn rand_u128() -> u128 {
    use std::hash::{BuildHasher, Hasher};
    let mut a = std::collections::hash_map::RandomState::new().build_hasher();
    a.write_u64(now() as u64);
    let mut b = std::collections::hash_map::RandomState::new().build_hasher();
    b.write_u32(std::process::id());
    (u128::from(a.finish()) << 64) | u128::from(b.finish())
}

fn device_name() -> String {
    std::env::var("COMPUTERNAME")
        .or_else(|_| std::env::var("HOSTNAME"))
        .unwrap_or_default()
}

fn file() -> Option<std::path::PathBuf> {
    vdm_ipc::data_dir().map(|d| d.join("license.json"))
}

/// The licence kept from the last check (verified again: a file edited by hand counts for
/// nothing).
fn load() -> State {
    let saved: Option<Saved> = file()
        .and_then(|f| std::fs::read(f).ok())
        .and_then(|b| serde_json::from_slice(&b).ok());
    match saved {
        Some(s) => State {
            entitlement: lic::verify(&s.token, device()),
            key: s.key,
            ..State::default()
        },
        None => State::default(),
    }
}

fn save(token: &str, key: Option<&str>) {
    if let Some(f) = file() {
        let saved = Saved {
            token: token.to_owned(),
            key: key.map(str::to_owned),
        };
        if let Ok(b) = serde_json::to_vec(&saved) {
            let _ = craft_atomic::atomic_write(&f, &b);
        }
    }
}

/// Premium features are open now (premium or a trial, in its time).
pub fn premium() -> bool {
    // The app's own tests run with every feature, as before Premium existed.
    if cfg!(test) {
        return true;
    }
    // The help pages' screenshots (tools/lab/docs-shots.ps1) show every window: an off-screen
    // run whose windows stay far off every screen (no VDM_OFFSCREEN_AT), which nobody can use as
    // a download manager, has them all.
    if crate::offscreen() && std::env::var_os("VDM_OFFSCREEN_AT").is_none() {
        return true;
    }
    state()
        .read()
        .ok()
        .and_then(|s| s.entitlement.as_ref().map(|e| e.premium_at(now())))
        .unwrap_or(false)
}

/// The state, to note an error the window found itself (a key that can't be one).
pub fn state_mut() -> std::sync::LockResult<std::sync::RwLockWriteGuard<'static, State>> {
    state().write()
}

/// The licence as last known, for the window and the status bar.
pub fn snapshot() -> State {
    state().read().map(|s| s.clone()).unwrap_or_default()
}

/// What the status bar says: "Premium · 23 days", "Premium trial · 2 days", "Free".
pub fn badge() -> (String, bool) {
    let s = snapshot();
    let t = now();
    match &s.entitlement {
        Some(e) if e.premium_at(t) && e.tier == Tier::Trial => (
            crate::i18n::fmt(
                crate::i18n::t("Premium trial \u{b7} {days} days left"),
                &[("days", &e.days_left(t).to_string())],
            ),
            true,
        ),
        Some(e) if e.premium_at(t) && e.plan == "lifetime" => {
            (crate::i18n::t("Premium \u{b7} lifetime").to_owned(), true)
        }
        Some(e) if e.premium_at(t) => (
            crate::i18n::fmt(
                crate::i18n::t("Premium \u{b7} {days} days left"),
                &[("days", &e.days_left(t).to_string())],
            ),
            true,
        ),
        _ => (crate::i18n::t("Free \u{b7} Get Premium").to_owned(), false),
    }
}

/// A server error code in the user's words.
pub fn error_text(code: &str) -> String {
    match code {
        // i18n: Activate Premium: the key typed isn't one the licence server made
        "invalid_key" => crate::i18n::t("This key isn't valid. Check it and try again.").to_owned(),
        // i18n: Activate Premium: the key was turned off by the seller
        "disabled" => crate::i18n::t("This key has been turned off.").to_owned(),
        // i18n: Activate Premium: the key is bound to another computer
        "other_device" => crate::i18n::t("This key is already in use on as many PCs as it allows. Message the developer to move it.").to_owned(),
        // i18n: Activate Premium: the key's plan is over
        "expired" => crate::i18n::t("This key's time is over. Renew it to keep Premium.").to_owned(),
        other => crate::i18n::fmt(
            // i18n: Activate Premium: the licence server couldn't be reached; {error} = why
            crate::i18n::t("Couldn't reach the licence server: {error}"),
            &[("error", other)],
        ),
    }
}

/// Asks the licence server (with `key` when the user activates one), off the window's thread,
/// and repaints `ctx` when the answer is in.
pub fn refresh(rt: &tokio::runtime::Handle, key: Option<String>, ctx: Option<egui::Context>) {
    if let Ok(mut s) = state().write() {
        s.busy = true;
        if key.is_some() {
            s.error = None;
            s.activated = false;
        }
    }
    rt.spawn(async move {
        let result = ask(key.as_deref()).await;
        if let Ok(mut s) = state().write() {
            s.busy = false;
            match result {
                Ok((answer, entitlement)) => {
                    save(&answer.token, answer.key.as_deref());
                    s.entitlement = Some(entitlement);
                    s.key = answer.key;
                    s.error = answer.error;
                    s.activated = key.is_some() && answer.status == Tier::Premium && s.error.is_none();
                }
                // Offline: the last token holds until its offline limit.
                Err(e) => {
                    tracing::info!("licence check: {e}");
                    if key.is_some() {
                        s.error = Some(e);
                    }
                }
            }
        }
        if let Some(ctx) = ctx {
            ctx.request_repaint();
        }
    });
}

async fn ask(key: Option<&str>) -> Result<(lic::Answer, Entitlement), String> {
    let url = url::Url::parse(lic::SERVER).map_err(|e| e.to_string())?;
    let net = vdm_engine::Options {
        connect_timeout: Duration::from_secs(20),
        read_timeout: Duration::from_secs(20),
        ..crate::settings::own_net()
    };
    let client = vdm_engine::http_client(&net, &url).map_err(|e| e.to_string())?;
    let answer = lic::check(&client, device(), &device_name(), crate::help::VERSION, key, legacy_device()).await?;
    let entitlement = lic::verify(&answer.token, device())
        .ok_or_else(|| "the licence server's answer isn't signed by it".to_owned())?;
    Ok((answer, entitlement))
}

/// At start: the kept licence is read now; the server is asked at once, then every six hours.
pub fn start(rt: &tokio::runtime::Handle, ctx: &egui::Context) {
    let _ = state();
    // An off-screen run (the screenshots, GitHub's runner) starts no trial on the licence
    // server, unless VDM_LICENSE_ONLINE=1 asks it to (a check of the real flow).
    if crate::offscreen() && std::env::var_os("VDM_LICENSE_ONLINE").is_none_or(|v| v != "1") {
        return;
    }
    let (rt2, ctx) = (rt.clone(), ctx.clone());
    rt.spawn(async move {
        loop {
            refresh(&rt2, None, Some(ctx.clone()));
            tokio::time::sleep(Duration::from_secs(6 * 3600)).await;
        }
    });
}

#[cfg(all(test, windows))]
mod hw_tests {
    /// On a real PC: the motherboard gives an identity (run with --ignored).
    #[test]
    #[ignore]
    fn this_pc_has_a_hardware_identity() {
        let hw = crate::win32::hardware_identity().expect("no SMBIOS identity");
        let (uuid, serial) = hw.split_once('|').unwrap();
        println!("uuid {} chars, serial {} chars", uuid.len(), serial.len());
        println!("device {}", vdm_tools::license::hardware_device_id(&hw));
    }
}
