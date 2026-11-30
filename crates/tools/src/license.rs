//! VDM: the licence (Premium) check against VDM's licence server (vdm-license.mikaillab.com,
//! the VDM License Server folder beside this repository). The server decides free, trial (3 days, once per PC)
//! or premium (a key bound to this PC) and answers a token signed with its Ed25519 key; the
//! public half is pinned here, so an answer can't be forged, and the app keeps the last token to
//! stay premium offline until the token's offline limit.
//!
//! Token: `base64url(json).base64url(signature)`, the signature over the JSON bytes; the JSON:
//! `{"v":1,"d":<device>,"s":"free|trial|premium","p":<plan>,"e":<expiry>,"i":<issued>,"o":<offline limit>}`
//! (times in Unix seconds).

use aws_lc_rs::signature::{self, UnparsedPublicKey};
use base64::Engine as _;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

/// The licence server.
pub const SERVER: &str = "https://vdm-license.mikaillab.com";
/// The server's token-signing key (Ed25519, raw 32 bytes, base64).
const PUBLIC_KEY: &str = "h2DIARhYf4qYwo7A8INQ+N9cnAMDgIHiUGkFBMaY2kQ=";

/// What a token grants.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Tier {
    Free,
    Trial,
    Premium,
}

/// A verified token.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Entitlement {
    pub tier: Tier,
    /// weekly, monthly, yearly, lifetime, custom (premium); trial; free.
    pub plan: String,
    /// When the plan ends (Unix seconds).
    pub expires: i64,
    /// When the token was signed.
    pub issued: i64,
    /// Until when it holds without a newer one (the server's offline limit).
    pub offline_until: i64,
}

impl Entitlement {
    /// Premium features open at `now`: a trial or premium token, in its time and its offline
    /// limit. A clock set back before the token was signed doesn't count.
    pub fn premium_at(&self, now: i64) -> bool {
        matches!(self.tier, Tier::Trial | Tier::Premium)
            && now >= self.issued - 300
            && now < self.expires
            && now < self.offline_until
    }

    /// Whole days left of the plan at `now` (rounded up; 0 when over).
    pub fn days_left(&self, now: i64) -> i64 {
        ((self.expires - now).max(0) + 86_399) / 86_400
    }
}

#[derive(Deserialize)]
struct Payload {
    v: u32,
    d: String,
    s: Tier,
    p: String,
    e: i64,
    i: i64,
    o: i64,
}

/// The token's grant, when the server signed it for this `device`.
pub fn verify(token: &str, device: &str) -> Option<Entitlement> {
    let (body, sig) = token.split_once('.')?;
    let b64 = base64::engine::general_purpose::URL_SAFE_NO_PAD;
    let body = b64.decode(body).ok()?;
    let sig = b64.decode(sig).ok()?;
    let key = base64::engine::general_purpose::STANDARD.decode(PUBLIC_KEY).ok()?;
    UnparsedPublicKey::new(&signature::ED25519, key)
        .verify(&body, &sig)
        .ok()?;
    let p: Payload = serde_json::from_slice(&body).ok()?;
    (p.v == 1 && p.d == device).then(|| Entitlement {
        tier: p.s,
        plan: p.p,
        expires: p.e,
        issued: p.i,
        offline_until: p.o,
    })
}

/// This PC's id for the server: a hash of Windows' machine id (MachineGuid), never the id
/// itself. `machine` is that id, or any stable per-PC string elsewhere.
pub fn device_id(machine: &str) -> String {
    let mut h = Sha256::new();
    h.update(b"vdm-device-v1|");
    h.update(machine.trim().to_ascii_lowercase().as_bytes());
    hex::encode(h.finalize())
}

/// This PC's id from its hardware (`smbios_identity`), which a new Windows install keeps; the
/// licence server binds keys and trials to it.
pub fn hardware_device_id(identity: &str) -> String {
    let mut h = Sha256::new();
    h.update(b"vdm-device-v2|");
    h.update(identity.trim().to_ascii_lowercase().as_bytes());
    hex::encode(h.finalize())
}

/// The motherboard's identity in a raw SMBIOS table (Windows' GetSystemFirmwareTable 'RSMB':
/// an 8-byte header, then the structures): the system UUID (type 1) and the board's serial
/// number (type 2), as "uuid|serial". Placeholder values the makers leave (all zeros, all ones,
/// "To be filled by O.E.M." …) are left out; None when neither is real.
pub fn smbios_identity(raw: &[u8]) -> Option<String> {
    let len = u32::from_le_bytes(raw.get(4..8)?.try_into().ok()?) as usize;
    let table = raw.get(8..8 + len.min(raw.len().saturating_sub(8)))?;
    let (mut uuid, mut serial) = (None::<String>, None::<String>);
    let mut at = 0;
    while at + 4 <= table.len() {
        let (kind, size) = (table[at], table[at + 1] as usize);
        if size < 4 || at + size > table.len() {
            break;
        }
        let formatted = &table[at..at + size];
        // The strings after the formatted area, up to a double NUL.
        let mut end = at + size;
        while end + 1 < table.len() && !(table[end] == 0 && table[end + 1] == 0) {
            end += 1;
        }
        let strings: Vec<&[u8]> = table[at + size..end].split(|b| *b == 0).collect();
        let string = |index: u8| -> Option<String> {
            let s = strings.get(usize::from(index).checked_sub(1)?)?;
            let s = String::from_utf8_lossy(s).trim().to_owned();
            (!s.is_empty()).then_some(s)
        };
        match kind {
            1 if size >= 0x18 && uuid.is_none() => {
                let id = &formatted[0x08..0x18];
                let blank = id.iter().all(|b| *b == 0) || id.iter().all(|b| *b == 0xff);
                // A UUID many boards share (an unprogrammed AMI default).
                let shared = hex::encode(id) == "00020003000400050006000700080009";
                if !blank && !shared {
                    uuid = Some(hex::encode(id));
                }
            }
            2 if size > 0x07 && serial.is_none() => {
                serial = string(formatted[0x07]).filter(|s| !placeholder(s));
            }
            127 => break,
            _ => {}
        }
        at = end + 2;
    }
    match (uuid, serial) {
        (None, None) => None,
        (u, s) => Some(format!("{}|{}", u.unwrap_or_default(), s.unwrap_or_default())),
    }
}

/// A serial number the maker never filled in.
fn placeholder(s: &str) -> bool {
    let l = s.to_ascii_lowercase();
    l.len() < 4
        || l.chars().all(|c| c == '0' || c == ' ' || c == 'x' || c == '-')
        || ["o.e.m", "oem", "default string", "not specified", "not applicable", "none", "base board serial", "serial number", "system serial", "123456789"]
            .iter()
            .any(|p| l.contains(p))
}

/// The server's answer.
#[derive(Debug, Clone, Deserialize)]
pub struct Answer {
    pub status: Tier,
    #[serde(default)]
    pub plan: String,
    #[serde(default)]
    pub expires_at: Option<String>,
    /// The key, masked (VDM-AB12-****-CD34), for a premium answer.
    #[serde(default)]
    pub key: Option<String>,
    /// Why a key given wasn't taken: invalid_key, disabled, other_device, expired.
    #[serde(default)]
    pub error: Option<String>,
    pub token: String,
}

#[derive(Serialize)]
struct Ask<'a> {
    device_id: &'a str,
    device_name: &'a str,
    app_version: &'a str,
    #[serde(skip_serializing_if = "Option::is_none")]
    key: Option<&'a str>,
    /// The id an older copy used (from Windows' MachineGuid): the server moves a key or trial
    /// bound to it over to `device_id`.
    #[serde(skip_serializing_if = "Option::is_none")]
    legacy_device_id: Option<&'a str>,
}

/// Asks the server (with `key` when the user activates one).
pub async fn check(
    client: &reqwest::Client,
    device: &str,
    device_name: &str,
    version: &str,
    key: Option<&str>,
    legacy: Option<&str>,
) -> Result<Answer, String> {
    let url = format!("{SERVER}/v1/check");
    let body = serde_json::to_vec(&Ask {
        device_id: device,
        device_name,
        app_version: version,
        key,
        legacy_device_id: legacy.filter(|l| *l != device),
    })
    .map_err(|e| e.to_string())?;
    let resp = client
        .post(&url)
        .header(reqwest::header::CONTENT_TYPE, "application/json")
        .body(body)
        .send()
        .await
        .map_err(|e| e.to_string())?;
    let status = resp.status();
    let text = resp.text().await.map_err(|e| e.to_string())?;
    match serde_json::from_str::<Answer>(&text) {
        Ok(a) => Ok(a),
        Err(_) => {
            let err = serde_json::from_str::<serde_json::Value>(&text)
                .ok()
                .and_then(|v| v["error"].as_str().map(str::to_owned))
                .unwrap_or_else(|| format!("HTTP {status}"));
            Err(err)
        }
    }
}

/// A key as the user may type it (spaces, lower case, no dashes) in VDM-XXXX-XXXX-XXXX form,
/// when it can be one.
pub fn normalise_key(typed: &str) -> Option<String> {
    let chars: String = typed
        .chars()
        .filter(char::is_ascii_alphanumeric)
        .map(|c| c.to_ascii_uppercase())
        .collect();
    let body = chars.strip_prefix("VDM").unwrap_or(&chars);
    (body.len() == 12).then(|| format!("VDM-{}-{}-{}", &body[..4], &body[4..8], &body[8..]))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn premium_needs_time_and_tier() {
        let e = Entitlement { tier: Tier::Premium, plan: "monthly".into(), expires: 1000, issued: 100, offline_until: 800 };
        assert!(e.premium_at(500));
        assert!(!e.premium_at(900), "past the offline limit");
        assert!(!e.premium_at(1100), "past the plan");
        assert!(!e.premium_at(-500), "a clock set back before the token");
        let free = Entitlement { tier: Tier::Free, ..e.clone() };
        assert!(!free.premium_at(500));
        assert_eq!(e.days_left(1000 - 86_400 - 5), 2);
    }

    #[test]
    fn a_token_not_signed_by_the_server_is_refused() {
        // Right shape, made-up signature.
        let b64 = base64::engine::general_purpose::URL_SAFE_NO_PAD;
        let body = br#"{"v":1,"d":"abc","s":"premium","p":"lifetime","e":4070908800,"i":1,"o":4070908800}"#;
        let token = format!("{}.{}", b64.encode(body), b64.encode([7u8; 64]));
        assert_eq!(verify(&token, "abc"), None);
        assert_eq!(verify("garbage", "abc"), None);
    }

    /// A token the deployed server signed (a 3-day trial for a test device, 2026-11-30): the
    /// pinned key verifies it, for that device only.
    #[test]
    fn a_real_server_token_verifies() {
        const DEV: &str = "a0db7a68ae0814e7cb644ec7dab5f110cda293035ae771f9c32ea5e1357661e5";
        const TOKEN: &str = "eyJ2IjoxLCJkIjoiYTBkYjdhNjhhZTA4MTRlN2NiNjQ0ZWM3ZGFiNWYxMTBjZGEyOTMwMzVhZTc3MWY5YzMyZWE1ZTEzNTc2NjFlNSIsInMiOiJ0cmlhbCIsInAiOiJ0cmlhbCIsImUiOjE3OTYyOTE5OTcsImkiOjE3OTYwMzI3OTcsIm8iOjE3OTYyOTE5OTd9.xzrJnxNwPuwnbRYqF60czJ2yJDtkKIQsz67ei7U3j3r2H7OL_CGOEI8PhN6aq3bo6XN3t9Za0RgTbmKq2J4xCw";
        let e = verify(TOKEN, DEV).expect("the server's signature");
        assert_eq!(e.tier, Tier::Trial);
        assert!(e.premium_at(e.issued + 3600));
        assert!(!e.premium_at(e.expires + 1));
        assert_eq!(verify(TOKEN, &"0".repeat(64)), None, "another PC's token");
        // The body re-written to say premium, the server's signature kept: refused.
        let b64 = base64::engine::general_purpose::URL_SAFE_NO_PAD;
        let (body, sig) = TOKEN.split_once('.').unwrap();
        let text = String::from_utf8(b64.decode(body).unwrap()).unwrap();
        let premium = text.replace("\"s\":\"trial\"", "\"s\":\"premium\"");
        assert_ne!(premium, text);
        let forged = format!("{}.{sig}", b64.encode(premium));
        assert_eq!(verify(&forged, DEV), None);
    }

    #[test]
    fn keys_are_read_as_typed() {
        assert_eq!(normalise_key(" vdm-wxy9 jruw wsb8 ").as_deref(), Some("VDM-WXY9-JRUW-WSB8"));
        assert_eq!(normalise_key("WXY9JRUWWSB8").as_deref(), Some("VDM-WXY9-JRUW-WSB8"));
        assert_eq!(normalise_key("VDM-123"), None);
    }

    #[test]
    fn the_device_id_is_a_hash() {
        let id = device_id("{ABC-123}");
        assert_eq!(id.len(), 64);
        assert_eq!(id, device_id("{abc-123} "));
        assert_ne!(id, device_id("{ABC-124}"));
    }

    /// A tiny SMBIOS table: a type 1 with `uuid`, a type 2 with `serial`, the end.
    fn table(uuid: [u8; 16], serial: &str) -> Vec<u8> {
        let mut s = Vec::new();
        // Type 1, length 0x1b: header, 4 string indexes, UUID, wake-up type, SKU, family.
        s.extend([1u8, 0x1b, 0, 0, 0, 0, 0, 0]);
        s.extend(uuid);
        s.extend([0u8, 0, 0]);
        s.extend([0u8, 0]);
        // Type 2, length 0x08: header, manufacturer 0, product 0, version 0, serial = string 1.
        s.extend([2u8, 0x08, 1, 0, 0, 0, 0, 1]);
        s.extend(serial.as_bytes());
        s.extend([0u8, 0]);
        s.extend([127u8, 4, 2, 0, 0, 0]);
        let mut raw = vec![0u8, 3, 4, 0];
        raw.extend((s.len() as u32).to_le_bytes());
        raw.extend(s);
        raw
    }

    #[test]
    fn smbios_gives_the_boards_uuid_and_serial() {
        let u = [0x4c, 0x4c, 0x45, 0x44, 0, 0x33, 0x10, 0x80, 0x52, 0x31, 0xb7, 0xc0, 0x4f, 0x50, 0x34, 0x32];
        assert_eq!(
            smbios_identity(&table(u, "PF2ABCDE")).as_deref(),
            Some("4c4c4544003310805231b7c04f503432|PF2ABCDE")
        );
        // Placeholders left out; nothing real at all: none.
        assert_eq!(
            smbios_identity(&table(u, "To be filled by O.E.M.")).as_deref(),
            Some("4c4c4544003310805231b7c04f503432|")
        );
        assert_eq!(smbios_identity(&table([0xff; 16], "Default string")), None);
        assert_eq!(smbios_identity(&table([0; 16], "PF2ABCDE")).as_deref(), Some("|PF2ABCDE"));
        assert_eq!(smbios_identity(&[1, 2, 3]), None);
        // The hardware id differs from the MachineGuid one.
        assert_ne!(hardware_device_id("a|b"), device_id("a|b"));
    }
}

