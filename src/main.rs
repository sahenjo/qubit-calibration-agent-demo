use std::{env, f64::consts::TAU, process::ExitCode};

const SHOTS: u16 = 128;
const WAIT_US: f64 = 0.125;
const CONTRAST: f64 = 0.90;
const LIMIT_MHZ: f64 = 1.5;

fn probabilities(detuning_mhz: f64) -> (f64, f64) {
    // detuning = qubit - drive; Q is the final -Y90 setting in the paper.
    let phase = TAU * WAIT_US * detuning_mhz;
    (
        (1.0 + CONTRAST * phase.cos()) / 2.0,
        (1.0 + CONTRAST * phase.sin()) / 2.0,
    )
}

#[derive(Clone, Copy)]
struct Count(u16);

impl Count {
    fn new(ones: u16) -> Result<Self, &'static str> {
        (ones <= SHOTS)
            .then_some(Self(ones))
            .ok_or("ones must be between 0 and 128")
    }

    fn fraction(self) -> f64 {
        f64::from(self.0) / f64::from(SHOTS)
    }

    // Binomial score test at the indicated probability (equivalent to checking
    // inclusion in the two-sided 95% Wilson interval). A development screen,
    // not a confidence claim about the repair or an independent verifier.
    fn compatible_with(self, p: f64) -> bool {
        (self.fraction() - p).abs() <= 1.96 * (p * (1.0 - p) / f64::from(SHOTS)).sqrt()
    }
}

#[derive(Debug, PartialEq)]
enum Decision {
    RequestQ,
    Abstain,
    ProposeDrive { estimate: f64, change: f64 },
}

fn decide(x: Count, observed_q: Option<Count>) -> Decision {
    let Some(q) = observed_q else {
        return Decision::RequestQ; // X is even in detuning: its sign is unidentified.
    };
    if q.compatible_with(0.5) {
        return Decision::Abstain;
    }
    let estimate = (2.0 * q.fraction() - 1.0).atan2(2.0 * x.fraction() - 1.0) / (TAU * WAIT_US);
    let (px, pq) = probabilities(estimate);
    if estimate.abs() > LIMIT_MHZ || !x.compatible_with(px) || !q.compatible_with(pq) {
        return Decision::Abstain;
    }
    Decision::ProposeDrive {
        estimate,
        change: (estimate * 10.0).round() / 10.0,
    }
}

fn run(args: &[String]) -> Result<String, &'static str> {
    let read = |s: &str| Count::new(s.parse().map_err(|_| "expected a whole count in 0..=128")?);
    let decision = match args {
        [stage, x] if stage == "initial" => decide(read(x)?, None),
        [stage, x, q] if stage == "after-q" => decide(read(x)?, Some(read(q)?)),
        _ => {
            return Err(
                "usage: case01 initial X_ONES | case01 after-q X_ONES Q_ONES (128 shots per setting)",
            );
        }
    };
    Ok(match decision {
        Decision::RequestQ => "request Q (128 shots); X alone cannot distinguish the sign".into(),
        Decision::Abstain => "abstain; no supported drive adjustment".into(),
        Decision::ProposeDrive { estimate, change } => {
            format!("estimate {estimate:+.3} MHz; propose drive {change:+.1} MHz (not verified)")
        }
    })
}

fn main() -> ExitCode {
    match run(&env::args().skip(1).collect::<Vec<_>>()) {
        Ok(s) => {
            println!("{s}");
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("{e}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn n(k: u16) -> Count {
        Count::new(k).unwrap()
    }

    #[test]
    fn paper_probabilities_match_both_signed_phases() {
        let (xp, qp) = probabilities(1.0);
        let (xn, qn) = probabilities(-1.0);
        for (observed, expected) in [
            (xp, 0.818198051534),
            (qp, 0.818198051534),
            (xn, 0.818198051534),
            (qn, 0.181801948466),
        ] {
            assert!((observed - expected).abs() < 1e-10);
        }
    }

    #[test]
    fn x_only_requests_a_probe_not_a_drive_change() {
        assert_eq!(decide(n(105), None), Decision::RequestQ);
        assert!(run(&["initial".into(), "105".into(), "104".into()]).is_err());
    }

    #[test]
    fn paper_and_sign_mirror_propose_opposite_drive_changes() {
        for (q, sign) in [(104, 1.0), (24, -1.0)] {
            let Decision::ProposeDrive { estimate, change } = decide(n(105), Some(n(q))) else {
                panic!("expected a proposal")
            };
            assert!((estimate - sign * 0.984281792).abs() < 1e-5);
            assert_eq!(change, sign);
        }
    }

    #[test]
    fn unresolved_sign_no_fault_and_inconsistent_data_abstain() {
        for (x, q) in [
            (105, 64),
            (105, 65),
            (122, 64),
            (64, 64),
            (0, 104),
            (128, 128),
        ] {
            assert_eq!(decide(n(x), Some(n(q))), Decision::Abstain);
        }
    }

    #[test]
    fn wrong_way_drive_increases_the_residual_in_this_constructed_case() {
        // d_after = qubit - (drive + change); independent analytic sanity check,
        // not sampled verification data. Wrong-way +1 - (-1) is outside the fit range.
        let truth = 1.0;
        let (healthy_x, healthy_q) = probabilities(0.0);
        assert_eq!(probabilities(truth - 1.0), (healthy_x, healthy_q));
        let (wrong_x, wrong_q) = probabilities(truth - (-1.0));
        assert!((wrong_x - 0.5).abs() < 1e-12 && (wrong_q - 0.95).abs() < 1e-12);
    }

    #[test]
    fn invalid_counts_and_missing_followup_are_errors() {
        for (stage, counts) in [
            ("initial", vec!["129"]),
            ("initial", vec!["-1"]),
            ("after-q", vec!["105"]),
            ("after-q", vec!["105", "NaN"]),
        ] {
            let args = std::iter::once(stage)
                .chain(counts)
                .map(str::to_owned)
                .collect::<Vec<_>>();
            assert!(run(&args).is_err());
        }
    }
}
