//! Server-side mapping from request kind to scheduling hints.
//!
//! The client only says which kind each request is; the server decides which
//! scheduling hints that kind gets. Spec format:
//!
//!   kind=class[:deadline_us[:service_us]],...
//!
//! where kind is the index of the kind in the client's --kinds list, class is
//! normal, high, or low, deadline_us is relative to when the hint is applied
//! (0 or omitted = none), and service_us is the expected run time (0 or
//! omitted = unknown). Both are at most 1e9 (1000 s). Example:
//! "0=high:60:10,1=normal". Kinds not listed run without hints.

use crate::payload::HINT_CLASS_IGNORED;
use shenango::thread::{Hints, PRIO_HIGH, PRIO_LOW, PRIO_NORMAL};

/// Largest deadline or service time accepted, in microseconds (1000 s), so
/// the runtime's conversion to cycles cannot overflow.
const MAX_HINT_US: u64 = 1_000_000_000;

/// The class named `name` (normal, high, or low).
pub fn parse_class(name: &str) -> Option<u8> {
    match name {
        "normal" => Some(PRIO_NORMAL),
        "high" => Some(PRIO_HIGH),
        "low" => Some(PRIO_LOW),
        _ => None,
    }
}

/// The name of a class a server reported in a reply.
pub fn class_name(class: u8) -> String {
    match class {
        PRIO_NORMAL => "normal".to_string(),
        PRIO_HIGH => "high".to_string(),
        PRIO_LOW => "low".to_string(),
        HINT_CLASS_IGNORED => "ignored".to_string(),
        c => format!("c{}", c),
    }
}

#[derive(Clone, Debug, Default)]
pub struct HintMap {
    table: Vec<Hints>,
    spec: String,
}

impl HintMap {
    pub fn parse(spec: &str) -> Result<Self, String> {
        let mut table: Vec<Hints> = Vec::new();
        let mut seen: Vec<usize> = Vec::new();
        for item in spec.split(',').filter(|s| !s.is_empty()) {
            let (kind, rest) = item
                .split_once('=')
                .ok_or_else(|| format!("bad hint map entry '{}'", item))?;
            let kind: usize = kind
                .parse()
                .map_err(|_| format!("bad kind index in '{}'", item))?;
            if kind >= 255 {
                return Err(format!("kind index too large in '{}'", item));
            }
            let f: Vec<&str> = rest.split(':').collect();
            if f.len() > 3 {
                return Err(format!("too many fields in '{}'", item));
            }
            let class = parse_class(f[0])
                .ok_or_else(|| format!("unknown class '{}' in '{}'", f[0], item))?;
            let num = |i: usize| -> Result<u64, String> {
                let v: u64 = match f.get(i) {
                    Some(v) => v.parse().map_err(|_| format!("bad number in '{}'", item))?,
                    None => 0,
                };
                if v > MAX_HINT_US {
                    return Err(format!("value above {} us in '{}'", MAX_HINT_US, item));
                }
                Ok(v)
            };
            if seen.contains(&kind) {
                return Err(format!("kind {} is mapped twice", kind));
            }
            seen.push(kind);
            if table.len() <= kind {
                table.resize(kind + 1, Hints::default());
            }
            table[kind] = Hints {
                class,
                relative_deadline_us: num(1)?,
                service_us: num(2)?,
            };
        }
        Ok(HintMap {
            table,
            spec: spec.to_string(),
        })
    }

    /// The spec this map was parsed from.
    pub fn spec(&self) -> &str {
        &self.spec
    }

    /// The hints for request kind `kind` (no hints if the kind is unlisted).
    pub fn get(&self, kind: u8) -> Hints {
        self.table.get(kind as usize).copied().unwrap_or_default()
    }

    /// True if any kind is mapped to a deadline.
    pub fn has_deadlines(&self) -> bool {
        self.table.iter().any(|h| h.relative_deadline_us > 0)
    }

    pub fn is_empty(&self) -> bool {
        self.table.iter().all(|h| *h == Hints::default())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_classes_and_values() {
        let m = HintMap::parse("0=high:60:10,2=low").unwrap();
        assert_eq!(
            m.get(0),
            Hints {
                class: PRIO_HIGH,
                relative_deadline_us: 60,
                service_us: 10
            }
        );
        assert_eq!(m.get(1), Hints::default());
        assert_eq!(m.get(2).class, PRIO_LOW);
        assert_eq!(m.get(200), Hints::default());
        assert!(m.has_deadlines() && !m.is_empty());
        assert!(HintMap::parse("").unwrap().is_empty());
        assert!(HintMap::parse("0=normal").unwrap().is_empty());
    }

    #[test]
    fn rejects_bad_specs() {
        for bad in [
            "0",
            "x=high",
            "0=urgent",
            "0=high:1:2:3",
            "0=high:-1",
            "255=high",
            "0=high:1000000001",
            "0=high:0:1000000001",
            "0=high,0=low",
        ] {
            assert!(HintMap::parse(bad).is_err(), "accepted '{}'", bad);
        }
        assert!(HintMap::parse("254=high:1000000000").is_ok());
    }
}
