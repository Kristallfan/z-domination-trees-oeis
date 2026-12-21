# Changelog

## v1.1.0 staging — 2026-12-20 (unpublished)

- Integrated the verified n=19 enumeration (317,955 trees) under the
  agreed cutoff rule: raw per-tree data for both implementations,
  counts CSV renamed to `counts-n4-n19.csv`, and all five b-files
  extended through n=19.
- README, result/gates documentation, OEIS draft, citation/Zenodo
  metadata drafts and `reproduce.sh` updated to n=17..19; the default
  reproduction now checks 17, 18 and 19.
- G2 check extended to n=19; ENVIRONMENT.md records the n=19 shard
  procedure and the networkx/pynauty versions used for its G2 run.
- Added `.github/workflows/reproduce.yml` for a selected-n
  reproduction run. It is included in the manifest as part of the
  repository state.
- Licence decision 2026-12-20: the single Zenodo/Citation
  software-record licence field is MIT for the code; data and
  documentation remain separately CC BY 4.0. Author: Dieter.
- G1 reference sample at n=19 (240/240 exact) and shard/merge
  documentation integrated (Lumen delta gates), together with the
  shard sources `code/zdom{1,2}-shard.cpp`, the runner
  `code/n19-shard-run.sh` and the logs `docs/n19-lauf.log` and
  `docs/g2-n19.log` named in that documentation.
- Pushed to the private GitHub repository only; no Zenodo
  connection, OEIS submission or public publication
  has been made from this staging.

## v1.0.1 — 2026-12-20 (prepared, not published)

- Fix found in external review (Lumen): reproduce.sh now also
  compares implementation 2 against its archived raw data.
- ENVIRONMENT.md added with recorded tool versions.
- Manifest regenerated; stale outer-package hash for
  g2_nauty_check.py corrected (release manifest was correct:
  728ada49...).

## v1.0.0 — 2026-12-20 (prepared, not published)

- Exact counts a(17) and a(18) for OEIS A339585–A339589.
- Two independent implementations, byte-identical per-tree data.
- Validation gates G1 (naive reference, n=4..12) and G2 (nauty
  tree-set verification, n=17/18); both implementations reproduce
  all documented terms n=4..16.
- Raw per-tree data, b-files, counts CSV, reproduction scripts,
  SHA-256 manifest.
- Open: author, licence, publication venue, human OEIS submission.
