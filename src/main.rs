use std::io::Read;

use chrono::{DateTime, Utc};
use clap::{Args, Parser, Subcommand};
use fid::check::{assess, report};
use fid::envelope::{FidStatus, Read as Artifact, SourceClass, Stamped};
use fid::registry::{HalfLives, NoiseModel};
use fid::stamp::{stamp, StampOptions};

/// fid — information fidelity measurement for computing systems.
///
/// Measures the degree to which stored data still corresponds
/// to the reality it represents.
///
/// Exit codes:
///   0  SIGNAL   — fidelity above threshold
///   1  NOISE    — fidelity below floor
///   2  UNKNOWN  — source fidelity indeterminate
///   3  ERROR    — bad arguments, unreadable or malformed input
#[derive(Parser)]
#[command(name = "fid", version, about)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

/// Options for `fid stamp`.
///
/// Registries supply measured values by name; explicit flags override them.
#[derive(Args)]
struct StampArgs {
    /// Source identifier (who/what produced this data)
    #[arg(long)]
    source: String,

    /// Source class (root stamps only; defaults to unknown):
    /// instrument | human_observation | human_attestation | database |
    /// llm_grounded | llm_ungrounded | hearsay | unknown
    #[arg(long)]
    source_class: Option<String>,

    /// Transform noise (0.0 to 1.0); overrides --noise-model
    #[arg(long)]
    noise: Option<f64>,

    /// Half-life duration (e.g. "7d", "6h", "30s"); overrides --half-lives
    #[arg(long)]
    half_life: Option<String>,

    /// Baseline the fact decays toward instead of 0 (0.0 to 1.0); overrides --half-lives
    #[arg(long)]
    baseline: Option<f64>,

    /// Measured fidelity when fresh (0.0 to 1.0), replacing the source class
    /// constant; overrides --half-lives. Root stamps only
    #[arg(long)]
    source_fidelity: Option<f64>,

    /// Half-life registry (YAML) to look up --type and --state in
    #[arg(long, requires = "info_type")]
    half_lives: Option<String>,

    /// Information type (e.g. "vessel_position")
    #[arg(long = "type")]
    info_type: Option<String>,

    /// State of the observed thing (e.g. "underway", "moored")
    #[arg(long)]
    state: Option<String>,

    /// Noise model (YAML) to look up --transform and --condition in
    #[arg(long, requires = "transform")]
    noise_model: Option<String>,

    /// Transform name in the noise model (e.g. "flight_leg")
    #[arg(long, requires = "noise_model")]
    transform: Option<String>,

    /// Upstream condition this step's noise depends on (e.g. "previous_leg_late")
    #[arg(long)]
    condition: Option<String>,

    /// Derived-from: path to the upstream fid-stamped artifact
    #[arg(long)]
    derived_from: Option<String>,

    /// When the fact was measured (RFC 3339); defaults to now
    #[arg(long)]
    measured_at: Option<String>,
}

// Parsed once per run, so the size gap between variants costs nothing.
#[allow(clippy::large_enum_variant)]
#[derive(Subcommand)]
enum Commands {
    /// Check fidelity against a threshold (exit code is the answer)
    Check {
        /// Path to the fid-stamped file ("-" for stdin)
        path: String,

        /// Fidelity floor — exit 0 if above, exit 1 if below
        #[arg(long, default_value = "0.50")]
        floor: f64,

        /// Assess fidelity at this RFC 3339 time instead of now
        #[arg(long)]
        at: Option<String>,
    },

    /// Stamp a fidelity envelope onto stdin content
    Stamp(StampArgs),

    /// Inspect the fidelity chain of a stamped artifact
    Chain {
        /// Path to the fid-stamped file ("-" for stdin)
        path: String,

        /// Fidelity floor shown in the TOTAL line
        #[arg(long, default_value = "0.50")]
        floor: f64,
    },

    /// When a stamped fact falls below a floor (its TTL); exit code as `check`
    ///
    /// Prints expires_at (RFC 3339) or "never" to stdout.
    Ttl {
        /// Path to the fid-stamped file ("-" for stdin)
        path: String,

        /// Fidelity floor
        #[arg(long, default_value = "0.50")]
        floor: f64,

        /// Assess fidelity at this RFC 3339 time instead of now
        #[arg(long)]
        at: Option<String>,
    },

    /// When to re-check a stamped fact so a re-check budget is spent well
    ///
    /// Picks the interval that minimizes mean staleness + price × re-checks
    /// per day, from the fact's measured decay; or, with --staleness, the
    /// longest interval that keeps mean staleness at or below a target.
    /// Prints the re-check time (RFC 3339) or "never"; exit code as `check`.
    Schedule {
        /// Path to the fid-stamped file ("-" for stdin)
        path: String,

        /// What one more re-check a day is worth, in staleness (e.g. 0.001:
        /// a daily re-check must cut staleness by 0.1 percentage points)
        #[arg(
            long,
            required_unless_present = "staleness",
            conflicts_with = "staleness"
        )]
        price: Option<f64>,

        /// Keep mean staleness at or below this instead (e.g. 0.05)
        #[arg(long)]
        staleness: Option<f64>,

        /// Never later than when fidelity falls below this floor
        #[arg(long)]
        floor: Option<f64>,
    },

    /// Fit half-life and baseline from re-checked facts; print registry YAML
    ///
    /// CSV columns: entity, correct, and age (seconds or e.g. 30d) or
    /// observed_at + checked_at (RFC 3339); optional state.
    Calibrate {
        /// Path to the CSV ("-" for stdin)
        path: String,

        /// Information type to name in the registry (e.g. "company_ceo")
        #[arg(long = "type")]
        info_type: String,

        /// Refuse when the half-life's 95% range spans more than this factor
        /// (high end ÷ low end)
        #[arg(long, default_value_t = fid::calibrate::MAX_SPREAD)]
        max_spread: f64,

        /// Test for a fact that comes back every period (e.g. "24h"); the
        /// echo is written only if it beats plain decay on held-out data
        #[arg(long)]
        period: Option<String>,
    },

    /// Test a registry against recent re-checks; exit 0 current, 1 drifted, 2 unknown
    ///
    /// Prints "current", "drifted" or "unknown" to stdout, the report to stderr.
    Drift {
        /// Recent re-checks, CSV as `calibrate` reads ("-" for stdin)
        path: String,

        /// Information type in the registry (e.g. "company_ceo")
        #[arg(long = "type")]
        info_type: String,

        /// Half-life registry (YAML) in force
        #[arg(long)]
        half_lives: String,

        /// Say unknown, not current, when the recent half-life's 95% range
        /// spans more than this factor
        #[arg(long, default_value_t = fid::calibrate::MAX_SPREAD)]
        max_spread: f64,
    },
}

/// Exit code for operational errors, kept distinct from the epistemic
/// codes 0/1/2 so a broken input is never mistaken for UNKNOWN.
const EXIT_ERROR: i32 = 3;

fn main() {
    let cli = Cli::try_parse().unwrap_or_else(|e| {
        let code = if e.use_stderr() { EXIT_ERROR } else { 0 };
        let _ = e.print();
        std::process::exit(code);
    });

    match cli.command {
        Commands::Check { path, floor, at } => match run_check(&path, floor, at.as_deref()) {
            Ok(code) => std::process::exit(code),
            Err(e) => {
                eprintln!("fid check: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        },
        Commands::Stamp(args) => {
            if let Err(e) = run_stamp(args) {
                eprintln!("fid stamp: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        }
        Commands::Chain { path, floor } => {
            if let Err(e) = run_chain(&path, floor) {
                eprintln!("fid chain: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        }
        Commands::Ttl { path, floor, at } => match run_ttl(&path, floor, at.as_deref()) {
            Ok(code) => std::process::exit(code),
            Err(e) => {
                eprintln!("fid ttl: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        },
        Commands::Schedule {
            path,
            price,
            staleness,
            floor,
        } => match run_schedule(&path, price, staleness, floor) {
            Ok(code) => std::process::exit(code),
            Err(e) => {
                eprintln!("fid schedule: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        },
        Commands::Calibrate {
            path,
            info_type,
            max_spread,
            period,
        } => {
            match run_calibrate(&path, &info_type, max_spread, period.as_deref()) {
                Ok(()) => {}
                // The evidence cannot tell: an answer, like UNKNOWN, not an error
                Err(fid::calibrate::CalibrateError::Refused(e)) => {
                    eprintln!("fid calibrate: refused: {}", e);
                    std::process::exit(2);
                }
                Err(fid::calibrate::CalibrateError::Invalid(e)) => {
                    eprintln!("fid calibrate: {}", e);
                    std::process::exit(EXIT_ERROR);
                }
            }
        }
        Commands::Drift {
            path,
            info_type,
            half_lives,
            max_spread,
        } => match run_drift(&path, &info_type, &half_lives, max_spread) {
            Ok(code) => std::process::exit(code),
            Err(e) => {
                eprintln!("fid drift: {}", e);
                std::process::exit(EXIT_ERROR);
            }
        },
    }
}

/// Read stdin, wrap it in a fidelity envelope, write JSON to stdout.
fn run_stamp(args: StampArgs) -> Result<(), String> {
    let source_class = args
        .source_class
        .as_deref()
        .map(str::parse::<SourceClass>)
        .transpose()?;

    // Registry values first, explicit flags override.
    let (mut half_life, mut baseline, mut source_fidelity, mut echo, mut fast, mut shape) =
        (None, None, None, None, None, None);
    if let Some(path) = &args.half_lives {
        let info_type = args.info_type.as_deref().expect("clap enforces --type");
        let spec = HalfLives::load(path)?.lookup(info_type, args.state.as_deref())?;
        half_life = Some(spec.half_life);
        baseline = spec.baseline;
        source_fidelity = spec.source_fidelity;
        echo = spec.echo;
        fast = spec.fast;
        shape = spec.shape;
    }
    half_life = args.half_life.or(half_life);
    baseline = args.baseline.or(baseline);
    source_fidelity = args.source_fidelity.or(source_fidelity);

    let mut noise = 0.0;
    if let Some(path) = &args.noise_model {
        let transform = args
            .transform
            .as_deref()
            .expect("clap enforces --transform");
        noise = NoiseModel::load(path)?.lookup(transform, args.condition.as_deref())?;
    }
    let noise = args.noise.unwrap_or(noise);
    let derived_from = args.derived_from;

    let upstream_file = match &derived_from {
        Some(path) => {
            let text = std::fs::read_to_string(path)
                .map_err(|e| format!("cannot read --derived-from {}: {}", path, e))?;
            match fid::envelope::read(&text) {
                Ok(Artifact::Understood(upstream)) => Some(upstream.fid),
                // A writer cannot carry forward fields it does not know
                Ok(Artifact::NotUnderstood(why)) => {
                    return Err(format!(
                        "cannot derive from --derived-from {}: {}",
                        path, why
                    ))
                }
                Err(e) => {
                    return Err(format!(
                        "--derived-from {} is not a valid fid-stamped artifact: {}",
                        path, e
                    ))
                }
            }
        }
        None => None,
    };

    let mut input = String::new();
    std::io::stdin()
        .read_to_string(&mut input)
        .map_err(|e| format!("cannot read stdin: {}", e))?;
    if args.measured_at.is_some()
        && (upstream_file.is_some() || fid::stamp::parse_input(&input)?.1.is_some())
    {
        return Err("--measured-at applies only to a root stamp; a derived stamp inherits measured_at from upstream".to_string());
    }

    let opts = StampOptions {
        source: args.source,
        source_class,
        noise,
        half_life,
        baseline,
        source_fidelity,
        echo,
        fast,
        shape,
        info_type: args.info_type,
        state: args.state,
        condition: args.condition,
        derived_from,
    };
    let measured_at = match args.measured_at.as_deref() {
        Some(s) => parse_not_future(s, "--measured-at")?,
        None => Utc::now(),
    };
    let out = stamp(&input, &opts, upstream_file, measured_at)?;

    for warning in &out.warnings {
        eprintln!("fid stamp: warning: {}", warning);
    }
    let json = serde_json::to_string(&out.stamped).map_err(|e| e.to_string())?;
    println!("{}", json);
    Ok(())
}

/// Read a stamped artifact from a path, or stdin if the path is "-".
fn read_stamped(path: &str) -> Result<Artifact, String> {
    let text = if path == "-" {
        let mut input = String::new();
        std::io::stdin()
            .read_to_string(&mut input)
            .map_err(|e| format!("cannot read stdin: {}", e))?;
        input
    } else {
        std::fs::read_to_string(path).map_err(|e| format!("cannot read {}: {}", path, e))?
    };
    fid::envelope::read(&text)
        .map_err(|e| format!("{} is not a valid fid-stamped artifact: {}", path, e))
}

/// The artifact, when this fid understands its envelope. Otherwise say why on
/// stderr, print `unknown` to stdout when the command prints a result, and
/// give None: the answer is UNKNOWN (draft, Versioning).
fn understood(read: Artifact, prints_result: bool) -> Option<Stamped> {
    match read {
        Artifact::Understood(stamped) => Some(stamped),
        Artifact::NotUnderstood(why) => {
            eprintln!("UNKNOWN  envelope not understood: {}", why);
            if prints_result {
                println!("unknown");
            }
            None
        }
    }
}

/// Read a stamped artifact, assess it, report to stderr, return the exit code.
fn parse_not_future(value: &str, option: &str) -> Result<DateTime<Utc>, String> {
    let parsed = DateTime::parse_from_rfc3339(value)
        .map_err(|_| format!("{} must be an RFC 3339 timestamp", option))?
        .with_timezone(&Utc);
    if parsed > Utc::now() {
        return Err(format!("{} cannot be in the future", option));
    }
    Ok(parsed)
}

fn run_check(path: &str, floor: f64, at: Option<&str>) -> Result<i32, String> {
    fid::registry::check_unit(floor, "floor")?;
    let Some(stamped) = understood(read_stamped(path)?, false) else {
        return Ok(FidStatus::Unknown.exit_code());
    };
    let now = at
        .map(|s| parse_not_future(s, "--at"))
        .transpose()?
        .unwrap_or_else(Utc::now);
    if now < stamped.fid.measured_at {
        return Err("--at cannot be before measured_at".to_string());
    }
    let result = assess(&stamped, floor, now)?;
    eprintln!("{}", report(&stamped, &result));
    Ok(result.assessment.status.exit_code())
}

/// Read a stamped artifact and print its fidelity chain to stdout.
fn run_chain(path: &str, floor: f64) -> Result<(), String> {
    let Some(stamped) = understood(read_stamped(path)?, false) else {
        return Ok(());
    };
    let result = assess(&stamped, floor, Utc::now())?;
    println!("{}", fid::chain::report(&stamped, &result));
    Ok(())
}

/// Fit decay from a CSV of re-checked facts: report to stderr, registry YAML to stdout.
fn run_calibrate(
    path: &str,
    info_type: &str,
    max_spread: f64,
    period: Option<&str>,
) -> Result<(), fid::calibrate::CalibrateError> {
    let period = period
        .map(|p| {
            fid::compute::parse_half_life(p)?
                .ok_or_else(|| "--period cannot be infinite".to_string())
        })
        .transpose()?;
    let fits = fid::calibrate::calibrate_periodic(&read_ledger(path)?, max_spread, period)?;
    eprint!("{}", fid::calibrate::report(info_type, &fits));
    print!("{}", fid::calibrate::registry_yaml(info_type, &fits));
    Ok(())
}

fn read_ledger(path: &str) -> Result<Vec<fid::calibrate::Observation>, String> {
    if path == "-" {
        fid::calibrate::read_csv(std::io::stdin())
    } else {
        let file = std::fs::File::open(path).map_err(|e| format!("cannot read {}: {}", path, e))?;
        fid::calibrate::read_csv(file)
    }
}

/// Test the registry against recent re-checks; the exit code is the verdict.
fn run_drift(
    path: &str,
    info_type: &str,
    half_lives: &str,
    max_spread: f64,
) -> Result<i32, String> {
    let registry = HalfLives::load(half_lives)?;
    let drifts = fid::drift::drift(&read_ledger(path)?, &registry, info_type, max_spread)?;
    eprint!("{}", fid::drift::report(info_type, &drifts, max_spread));
    let verdict = fid::drift::overall(&drifts);
    println!("{}", format!("{:?}", verdict).to_lowercase());
    Ok(verdict.exit_code())
}

/// Print when to re-check a stamped fact; exit code as `check` at the floor (0.5 if none).
fn run_schedule(
    path: &str,
    price: Option<f64>,
    staleness: Option<f64>,
    floor: Option<f64>,
) -> Result<i32, String> {
    if let Some(f) = floor {
        fid::registry::check_unit(f, "floor")?;
    }
    let Some(stamped) = understood(read_stamped(path)?, true) else {
        return Ok(FidStatus::Unknown.exit_code());
    };
    let result = assess(&stamped, floor.unwrap_or(0.5), Utc::now())?;
    let at = match (price, staleness) {
        (Some(p), None) => stamped.fid.recheck_at(p, floor)?,
        (None, Some(s)) => stamped.fid.recheck_for_staleness(s, floor)?,
        _ => return Err("give --price or --staleness".to_string()),
    };
    let how = match (price, staleness) {
        (Some(p), _) => format!("price {} per daily re-check", p),
        (_, Some(s)) => format!("mean staleness at most {}", s),
        _ => unreachable!(),
    };
    let guard = floor
        .map(|f| format!(", floor {:.2}", f))
        .unwrap_or_default();
    match at {
        None => {
            eprintln!(
                "UNKNOWN  fidelity indeterminate (unknown source, or no half-life); no schedule"
            );
            println!("unknown");
        }
        Some(fid::envelope::Expiry::Never) => {
            eprintln!(
                "never    a re-check removes less staleness than it costs ({}{})",
                how, guard
            );
            println!("never");
        }
        Some(fid::envelope::Expiry::At(t)) => {
            let every = (t - stamped.fid.measured_at).num_milliseconds() as f64 / 1000.0;
            eprintln!(
                "recheck  {} (every {}; {}{})",
                t.to_rfc3339_opts(chrono::SecondsFormat::Millis, true),
                fid::check::format_age(every),
                how,
                guard
            );
            println!("{}", t.to_rfc3339_opts(chrono::SecondsFormat::Millis, true));
        }
    }
    Ok(result.assessment.status.exit_code())
}

/// Print when a stamped fact falls below the floor; exit code as `check`.
fn run_ttl(path: &str, floor: f64, at: Option<&str>) -> Result<i32, String> {
    fid::registry::check_unit(floor, "floor")?;
    let Some(stamped) = understood(read_stamped(path)?, true) else {
        return Ok(FidStatus::Unknown.exit_code());
    };
    let now = at
        .map(|s| parse_not_future(s, "--at"))
        .transpose()?
        .unwrap_or_else(Utc::now);
    if now < stamped.fid.measured_at {
        return Err("--at cannot be before measured_at".to_string());
    }
    let result = assess(&stamped, floor, now)?;
    let expiry = stamped.fid.expires_at(floor)?;
    match expiry {
        None => {
            eprintln!("UNKNOWN  fidelity indeterminate (unknown source, or no half-life); no TTL");
            println!("unknown");
        }
        Some(fid::envelope::Expiry::Never) => {
            eprintln!(
                "never    stays at or above floor {:.2} (no decay, or baseline at or above it)",
                floor
            );
            println!("never");
        }
        Some(fid::envelope::Expiry::At(at)) => {
            let remaining = (at - now).num_milliseconds() as f64 / 1000.0;
            let when = if remaining > 0.0 {
                format!("in {}", fid::check::format_age(remaining))
            } else {
                format!("{} ago", fid::check::format_age(-remaining))
            };
            eprintln!(
                "expires  {} ({}), floor {:.2}",
                at.to_rfc3339_opts(chrono::SecondsFormat::Secs, true),
                when,
                floor
            );
            if let Some(e) = &stamped.fid.echo {
                eprintln!("         first time below the floor; the fact comes back every {}, so check again later", e.period);
            }
            println!("{}", at.to_rfc3339_opts(chrono::SecondsFormat::Secs, true));
        }
    }
    if !result.integrity_ok {
        eprintln!("integrity mismatch: content changed since last stamp");
    }
    Ok(result.assessment.status.exit_code())
}
