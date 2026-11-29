feat(cli): --measured-at for stamp, --at for check and ttl

Add `fid stamp --measured-at`, `fid check --at`, and `fid ttl --at` with RFC 3339 validation. Explicit timestamps may not be in the future, and assessment times may not precede the artifact's `measured_at`. Update the draft, README Usage, and Unreleased changelog, with end-to-end tests for stale fidelity, fixed-time fidelity, and invalid timestamps.

This addresses the CLI limitation that required users to edit stamped envelopes by hand when recording an earlier measurement. With a 400-day-old database fact, a 30-day half-life checks as NOISE; a 400-day half-life checks at 0.450 fidelity.

Tested: `cargo fmt --check`; `cargo clippy --locked --all-targets -- -D warnings`; `cargo test --locked`; `python3 conformance/generate.py` (no vector changes retained; platform floating-point differences); `python3 spec/traceability.py`; `ruff check .`; `ruff format --check .`. Python unit tests could not import `fid` because the package was not installed and `maturin` is unavailable.

Spec: stamping, cli

Session-Id: ses_dd73cc68affexwhGg00E3SzD3b
