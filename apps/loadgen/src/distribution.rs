use rand::Rng;
use rand_distr::{Distribution as DistR, Exp};
use serde::{Deserialize, Serialize};

#[derive(Copy, Clone, Debug, Serialize, Deserialize)]
pub enum Distribution {
    Zero,
    Constant(u64),
    Exponential(f64),
    Bimodal(f64, u64, u64),
}

impl Distribution {
    pub fn name(&self) -> &'static str {
        match *self {
            Distribution::Zero => "zero",
            Distribution::Constant(_) => "constant",
            Distribution::Exponential(_) => "exponential",
            Distribution::Bimodal(_, _, _) => "bimodal",
        }
    }
    pub fn sample<R: Rng>(&self, rng: &mut R) -> u64 {
        match *self {
            Distribution::Zero => 0,
            Distribution::Constant(m) => m,
            Distribution::Exponential(m) => Exp::new(1.0 / m).unwrap().sample(rng) as u64,
            Distribution::Bimodal(p, v1, v2) => {
                if rng.gen_bool(p) {
                    v1
                } else {
                    v2
                }
            }
        }
    }

    pub fn create(spec: &str) -> Result<Self, &str> {
        let tokens: Vec<&str> = spec.split(":").collect();
        assert!(tokens.len() > 0);
        match tokens[0] {
            "zero" => Ok(Distribution::Zero),
            "constant" => {
                assert!(tokens.len() == 2);
                let val: u64 = tokens[1].parse().unwrap();
                Ok(Distribution::Constant(val))
            }
            "exponential" => {
                assert!(tokens.len() == 2);
                let val: f64 = tokens[1].parse().unwrap();
                Ok(Distribution::Exponential(val))
            }
            "bimodal" => {
                assert!(tokens.len() == 4);
                let prob: f64 = tokens[1].parse().unwrap();
                let val1: u64 = tokens[2].parse().unwrap();
                let val2: u64 = tokens[3].parse().unwrap();
                Ok(Distribution::Bimodal(prob, val1, val2))
            }
            _ => Err("bad distribution spec"),
        }
    }
}

/// One kind of request in a mix: a name, a service-time distribution (in
/// work iterations), a relative weight, and an optional client-side deadline
/// (microseconds, 0 = none) used only for reporting.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct KindSpec {
    pub name: String,
    pub dist: Distribution,
    pub weight: f64,
    pub deadline_us: u64,
}

/// A weighted mix of request kinds. Each generated request first draws a
/// kind, then its work amount from that kind's distribution. The kind's index
/// is sent to the server, which maps it to a scheduling hint.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct KindMix {
    pub kinds: Vec<KindSpec>,
    cdf: Vec<f64>,
}

impl KindMix {
    pub fn new(kinds: Vec<KindSpec>) -> Result<Self, String> {
        if kinds.is_empty() || kinds.len() > 255 {
            return Err("a kind mix needs between 1 and 255 kinds".to_string());
        }
        if let Some(k) = kinds
            .iter()
            .find(|k| !(k.weight.is_finite() && k.weight >= 0.0))
        {
            return Err(format!("kind '{}' needs a finite weight >= 0", k.name));
        }
        for (i, k) in kinds.iter().enumerate() {
            if k.name.is_empty() || k.name.contains(char::is_whitespace) {
                return Err(format!("kind {} needs a name without spaces", i));
            }
            if kinds[..i].iter().any(|o| o.name == k.name) {
                return Err(format!("kind name '{}' is used twice", k.name));
            }
        }
        let total: f64 = kinds.iter().map(|k| k.weight).sum();
        if total <= 0.0 {
            return Err("kind weights must sum to a positive number".to_string());
        }
        let mut acc = 0.0;
        let mut cdf: Vec<f64> = kinds
            .iter()
            .map(|k| {
                acc += k.weight / total;
                acc
            })
            .collect();
        // end the cdf at exactly 1 at the last kind with a positive weight, so
        // rounding can never pick a zero-weight kind
        let last = kinds.iter().rposition(|k| k.weight > 0.0).unwrap();
        for c in &mut cdf[last..] {
            *c = 1.0;
        }
        Ok(KindMix { kinds, cdf })
    }

    /// A mix with a single kind, used when --kinds is not given.
    pub fn from_distribution(dist: Distribution) -> Self {
        KindMix::new(vec![KindSpec {
            name: "default".to_string(),
            dist,
            weight: 1.0,
            deadline_us: 0,
        }])
        .unwrap()
    }

    /// Parses "name/distspec/weight[/deadline_us],..." e.g.
    /// "short/constant:170/0.2/60,long/exponential:1700/0.8".
    pub fn parse(spec: &str) -> Result<Self, String> {
        let mut kinds = Vec::new();
        for item in spec.split(',') {
            let f: Vec<&str> = item.split('/').collect();
            if f.len() < 3 || f.len() > 4 {
                return Err(format!("bad kind spec '{}'", item));
            }
            let dist = Distribution::create(f[1]).map_err(|e| e.to_string())?;
            let weight: f64 = f[2]
                .parse()
                .map_err(|_| format!("bad weight in '{}'", item))?;
            let deadline_us: u64 = if f.len() == 4 {
                f[3].parse()
                    .map_err(|_| format!("bad deadline in '{}'", item))?
            } else {
                0
            };
            kinds.push(KindSpec {
                name: f[0].to_string(),
                dist,
                weight,
                deadline_us,
            });
        }
        KindMix::new(kinds)
    }

    /// Draws a kind and a work amount; returns (kind index, work iterations).
    pub fn sample<R: Rng>(&self, rng: &mut R) -> (u8, u64) {
        let u: f64 = rng.gen();
        let idx = self.cdf.iter().position(|c| u < *c).unwrap();
        (idx as u8, self.kinds[idx].dist.sample(rng))
    }

    /// Name used in result rows: the distribution name for a single kind,
    /// "mix" otherwise.
    pub fn name(&self) -> &'static str {
        if self.kinds.len() == 1 {
            self.kinds[0].dist.name()
        } else {
            "mix"
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use rand::SeedableRng;

    #[test]
    fn parses_and_validates_kinds() {
        let m = KindMix::parse("short/constant:170/0.2/60,long/exponential:1700/0.8").unwrap();
        assert_eq!(m.kinds.len(), 2);
        assert_eq!(m.kinds[0].deadline_us, 60);
        assert_eq!(m.kinds[1].deadline_us, 0);
        for bad in [
            "a/constant:1",
            "/constant:1/1",
            "a b/constant:1/1",
            "a/constant:1/1,a/constant:1/1",
            "a/constant:1/0",
            "a/constant:1/-1",
            "a/constant:1/nan",
            "a/constant:1/1/x",
        ] {
            assert!(KindMix::parse(bad).is_err(), "accepted '{}'", bad);
        }
    }

    #[test]
    fn never_samples_zero_weight_kinds() {
        let m = KindMix::parse(
            "z0/constant:1/0,a/constant:1/1,z1/constant:1/0,b/constant:1/3,z2/constant:1/0",
        )
        .unwrap();
        let mut rng = rand::rngs::StdRng::seed_from_u64(1);
        let mut n = [0usize; 5];
        for _ in 0..40000 {
            n[m.sample(&mut rng).0 as usize] += 1;
        }
        assert_eq!((n[0], n[2], n[4]), (0, 0, 0));
        assert!((n[3] as f64 / n[1] as f64 - 3.0).abs() < 0.2, "{:?}", n);
    }
}
