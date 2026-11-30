feat(cli): support fixed-time stamping and assessment — #122

Add `fid stamp --measured-at` and `--at` options for `fid check` and `fid ttl`, with RFC 3339 validation and bounds against future times and the artifact's `measured_at`. Specify the behavior, document it in the README and changelog, and add CLI tests and generated traceability entries.

This addresses #122 by allowing earlier measurements to be stamped and fidelity assessments to be reproduced at a fixed time.

Tested: `cargo fmt --check`; `cargo clippy --locked --all-targets -- -D warnings`; `cargo test --locked`; `python3 spec/traceability.py`; `ruff check .`; `ruff format --check .`. `python3 conformance/generate.py` ran but produced platform floating-point differences, so no vector changes are included. Python unit tests could not import `fid` because the package is not installed in this environment.

Spec: #122

Session-Id: ses_fid_cli_measured_at_anchored_replacement
