use crate::Buffer;
use crate::Connection;
use crate::LoadgenProtocol;
use crate::Packet;
use crate::Response;
use crate::Transport;

use byteorder::{BigEndian, ReadBytesExt, WriteBytesExt};
use serde::{Deserialize, Serialize};
use std::io;
use std::io::Read;

/// Synthetic request/response payload.
///
/// `hint` is a packed word used to carry scheduling-hint information between
/// client and server:
///   bits 0..8   request kind, chosen by the client (index into the server's
///               hint map; 0 = default kind)
///   bits 8..16  priority class the server tagged the handler thread with,
///               filled in by the server on the reply
///               (`HINT_CLASS_IGNORED` if the server ignores hints)
///   on replies from the UDP spawner whose runtime is built with
///   CONFIG_SCHED_TRACE=y, the server's timing of the request:
///   bits 16..24 kthread that queued the handler thread
///   bits 24..32 kthread that ran it
///   bits 32..56 handler start minus enqueue, in cycles (saturating)
///   bits 56..62 kthread whose RX queue the request arrived on
///   bit  63     set if the timing fields are filled in (otherwise bits
///               16..64 are zero, as in the request)
///   and the reply's work_iterations is the handler start rdtsc (its
///   randomness is the handler end rdtsc)
pub struct Payload {
    pub work_iterations: u64,
    pub index: u64,
    pub randomness: u64,
    pub hint: u64,
}

pub const PAYLOAD_SIZE: usize = 32;

/// The server's timing of one request (same TSC as the client: one node).
#[derive(Clone, Copy, Debug, Default, Serialize, Deserialize)]
pub struct Stamps {
    pub enqueue_tsc: u64,
    pub start_tsc: u64,
    pub rx_kthread: u8,
    pub enqueue_kthread: u8,
    pub run_kthread: u8,
}

const STAMP_FLAG: u64 = 1 << 63;
const STAMP_ENQUEUE_K_SHIFT: u64 = 16;
const STAMP_RUN_K_SHIFT: u64 = 24;
const STAMP_DELTA_SHIFT: u64 = 32;
const STAMP_DELTA_MAX: u64 = (1 << 24) - 1;
const STAMP_RX_SHIFT: u64 = 56;

/// Value of the tagged-class field when the server ignores hints.
pub const HINT_CLASS_IGNORED: u8 = 0xff;

const HINT_CLASS_SHIFT: u64 = 8;
/// Byte offset of the hint word in a serialized payload (the last field).
const HINT_OFFSET: usize = PAYLOAD_SIZE - 8;

/// The request kind field of hint word `hint`.
const fn kind_of(hint: u64) -> u8 {
    hint as u8
}

/// Hint word `hint` with its tagged-class field set to `class`.
const fn with_class(hint: u64, class: u8) -> u64 {
    (hint & !(0xffu64 << HINT_CLASS_SHIFT)) | ((class as u64) << HINT_CLASS_SHIFT)
}

#[derive(Clone, Copy, Serialize, Deserialize)]
pub struct SyntheticProtocol {}

impl LoadgenProtocol for SyntheticProtocol {
    fn uses_ordered_requests(&self) -> bool {
        false
    }

    fn gen_req(&self, i: usize, p: &Packet, buf: &mut Vec<u8>) {
        Payload {
            work_iterations: p.work_iterations,
            index: i as u64,
            randomness: p.randomness,
            hint: Payload::hint_for_kind(p.kind),
        }
        .serialize_into(buf)
        .unwrap();
    }

    fn read_response(&self, mut sock: &Connection, buf: &mut Buffer) -> io::Result<Response> {
        let scratch = buf.get_empty_buf();
        sock.read_exact(&mut scratch[..PAYLOAD_SIZE])?;
        let payload = Payload::deserialize(&mut &scratch[..])?;
        Ok((
            payload.index as usize,
            payload.randomness,
            Some(payload.class_tagged()),
            payload.stamps(),
        ))
    }
}

impl SyntheticProtocol {
    pub fn with_args(_matches: &clap::ArgMatches, _tport: Transport) -> Self {
        SyntheticProtocol {}
    }

    pub fn args() -> Vec<clap::Arg> {
        vec![]
    }
}

impl Payload {
    /// Builds the hint word a client sends for request kind `kind`.
    pub fn hint_for_kind(kind: u8) -> u64 {
        kind as u64
    }

    /// The request kind chosen by the client.
    pub fn kind(&self) -> u8 {
        kind_of(self.hint)
    }

    /// The priority class the server reported tagging the handler thread with
    /// (see `HINT_CLASS_IGNORED`).
    pub fn class_tagged(&self) -> u8 {
        (self.hint >> HINT_CLASS_SHIFT) as u8
    }

    /// Records, on the server, when and where the request was handled.
    pub fn set_stamps(&mut self, s: Stamps) {
        let delta = s
            .start_tsc
            .saturating_sub(s.enqueue_tsc)
            .min(STAMP_DELTA_MAX);
        self.work_iterations = s.start_tsc;
        self.hint &= (1 << STAMP_ENQUEUE_K_SHIFT) - 1; // keep the kind and tagged class
        self.hint |= STAMP_FLAG
            | (((s.rx_kthread & 0x3f) as u64) << STAMP_RX_SHIFT)
            | (delta << STAMP_DELTA_SHIFT)
            | ((s.run_kthread as u64) << STAMP_RUN_K_SHIFT)
            | ((s.enqueue_kthread as u64) << STAMP_ENQUEUE_K_SHIFT);
    }

    /// The server's timing, if the reply carries it.
    pub fn stamps(&self) -> Option<Stamps> {
        if self.hint & STAMP_FLAG == 0 {
            return None;
        }
        let delta = (self.hint >> STAMP_DELTA_SHIFT) & STAMP_DELTA_MAX;
        Some(Stamps {
            enqueue_tsc: self.work_iterations.saturating_sub(delta),
            start_tsc: self.work_iterations,
            rx_kthread: ((self.hint >> STAMP_RX_SHIFT) & 0x3f) as u8,
            enqueue_kthread: (self.hint >> STAMP_ENQUEUE_K_SHIFT) as u8,
            run_kthread: (self.hint >> STAMP_RUN_K_SHIFT) as u8,
        })
    }

    /// Records, on the server, which class the handler thread was tagged with.
    pub fn set_class_tagged(&mut self, class: u8) {
        self.hint = with_class(self.hint, class);
    }

    /// Reads the request kind straight from a serialized payload, without
    /// decoding the rest (used by the UDP classifier, which must be cheap).
    pub fn kind_from_wire(buf: &[u8]) -> Option<u8> {
        let w: [u8; 8] = buf.get(HINT_OFFSET..HINT_OFFSET + 8)?.try_into().ok()?;
        Some(kind_of(u64::from_be_bytes(w)))
    }

    /// Sets the tagged-class field directly in a serialized payload.
    pub fn set_class_tagged_on_wire(buf: &mut [u8], class: u8) {
        if let Some(w) = buf.get_mut(HINT_OFFSET..HINT_OFFSET + 8) {
            let h = u64::from_be_bytes((&*w).try_into().unwrap());
            w.copy_from_slice(&with_class(h, class).to_be_bytes());
        }
    }

    pub fn serialize_into<W: io::Write>(&self, writer: &mut W) -> io::Result<()> {
        writer.write_u64::<BigEndian>(self.work_iterations)?;
        writer.write_u64::<BigEndian>(self.index)?;
        writer.write_u64::<BigEndian>(self.randomness)?;
        writer.write_u64::<BigEndian>(self.hint)?;
        Ok(())
    }

    pub fn deserialize<R: io::Read>(reader: &mut R) -> io::Result<Payload> {
        let p = Payload {
            work_iterations: reader.read_u64::<BigEndian>()?,
            index: reader.read_u64::<BigEndian>()?,
            randomness: reader.read_u64::<BigEndian>()?,
            hint: reader.read_u64::<BigEndian>()?,
        };
        return Ok(p);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn request(kind: u8) -> Payload {
        Payload {
            work_iterations: 7,
            index: 3,
            randomness: 11,
            hint: Payload::hint_for_kind(kind),
        }
    }

    #[test]
    fn stamps_absent_unless_set() {
        // a server without CONFIG_SCHED_TRACE only tags the class
        let mut p = request(2);
        p.set_class_tagged(1);
        assert!(p.stamps().is_none());
        assert_eq!((p.kind(), p.class_tagged(), p.work_iterations), (2, 1, 7));
    }

    #[test]
    fn stamps_round_trip() {
        let mut p = request(2);
        let s = Stamps {
            enqueue_tsc: 1_000_000,
            start_tsc: 1_000_500,
            rx_kthread: 3,
            enqueue_kthread: 4,
            run_kthread: 5,
        };
        p.set_stamps(s);
        p.set_class_tagged(1);
        let mut wire = Vec::new();
        p.serialize_into(&mut wire).unwrap();
        let q = Payload::deserialize(&mut &wire[..]).unwrap();
        let t = q.stamps().unwrap();
        assert_eq!((q.kind(), q.class_tagged()), (2, 1));
        assert_eq!((t.enqueue_tsc, t.start_tsc), (s.enqueue_tsc, s.start_tsc));
        assert_eq!(
            (t.rx_kthread, t.enqueue_kthread, t.run_kthread),
            (s.rx_kthread, s.enqueue_kthread, s.run_kthread)
        );
    }
}
