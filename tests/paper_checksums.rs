//! Check the frozen data checksums the paper cites (#118): every `<sha256>  <path>`
//! line of `paper/data-checksums.txt` must still match the file it names.
//!
//! The check only means something in the repository. The published crate ships
//! `tests/**` but not the frozen data, so this test skips itself there, with a
//! note on stderr, rather than failing for a tree that cannot hold the data.
//! When the checksums are present, the check is strict: a missing or changed
//! data file fails the test.

use std::path::Path;

use sha2::{Digest, Sha256};

#[test]
fn paper_data_checksums_still_match() {
    let root = env!("CARGO_MANIFEST_DIR");
    let list_path = Path::new(root).join("paper/data-checksums.txt");
    if !list_path.is_file() {
        eprintln!("skipped: paper/ is not in this source tree (published crate)");
        return;
    }
    let list = std::fs::read_to_string(&list_path).expect("cannot read paper/data-checksums.txt");

    let mut checked = 0;
    let mut failures = Vec::new();
    for line in list.lines() {
        let line = line.trim_end();
        if line.is_empty() {
            continue;
        }
        let Some((hash, path)) = line.split_once("  ") else {
            panic!("malformed line in paper/data-checksums.txt: {line:?}");
        };
        checked += 1;
        match std::fs::read(Path::new(root).join(path)) {
            Ok(data) => {
                let actual = format!("{:x}", Sha256::digest(&data));
                if actual != hash {
                    failures.push(format!("{path}: recorded {hash}, computed {actual}"));
                }
            }
            Err(e) => failures.push(format!("{path}: cannot read the file: {e}")),
        }
    }

    assert!(checked > 0, "paper/data-checksums.txt lists no files");
    if !failures.is_empty() {
        panic!(
            "{} of {checked} frozen data checksums do not match:\n{}\n\
             A changed hash means the data moved since the checksums were frozen: \
             re-check the number the section cites, or update the checksums and \
             say so in the change (paper/README.md).",
            failures.len(),
            failures.join("\n"),
        );
    }
}
