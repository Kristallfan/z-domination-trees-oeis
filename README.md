# Z-domination game on trees: counts for n = 17, 18 and 19

Release v1.1.0 staging, prepared 2026-12-20. **Unpublished staging; not a public release.**
Author: Dieter. Code MIT (LICENSE-CODE), data/documentation CC BY 4.0 (LICENSE-DATA).

> **Licence note:** By Dieter's decision on 2026-12-20, the single Zenodo/Citation software-record licence field is MIT for the code. Data and documentation remain separately licensed CC BY 4.0; see `LICENSE`, `LICENSE-CODE` and `LICENSE-DATA`.

## What this is

Bujtás, Iršič and Klavžar (arXiv:1911.08889, 2019; Discrete
Mathematics 343 (2020), 112076) tabulated, for all unlabeled trees
with up to 16 vertices, how often the Z-domination game number
gamma_Zg compares equal to / greater than / less than four related
invariants. The five counts are OEIS A339585–A339589 (offset n=4,
last documented state 2020, ending at n=16).

This staging extends the table by exact enumeration to n=17
(48,629 trees), n=18 (123,867 trees) and n=19 (317,955 trees):

| OEIS | comparison | a(17) | a(18) | a(19) |
|---|---|---:|---:|---:|
| A339585 | gamma_Zg = gamma_g | 32112 | 79193 | 197912 |
| A339586 | gamma_Zg = gamma_tg | 1036 | 1990 | 3805 |
| A339587 | gamma_Zg = gamma | 1045 | 1699 | 2699 |
| A339588 | gamma_Zg > gamma_t | 12818 | 35688 | 99305 |
| A339589 | gamma_Zg < gamma_t | 8118 | 20381 | 50600 |

The derived equality remainder gamma_Zg = gamma_t is 27,693 at
n=17, 67,798 at n=18 and 168,050 at n=19. Full counts n=4..19:
`data/counts-n4-n19.csv`; b-files in `data/`.

## Definitions

All games are D-games: Dominator moves first and minimises the
total number of moves, Staller maximises it. S = set of vertices
chosen so far.

- Domination game (gamma_g): move v legal iff
  N[v] \ union_{u in S} N[u] is nonempty.
- Total domination game (gamma_tg): move v legal iff
  N(v) \ union_{u in S} N(u) is nonempty.
- Z-domination game (gamma_Zg): move v legal iff
  N(v) \ union_{u in S} N[u] is nonempty, i.e. v has a neighbour
  not yet dominated; after the move all of N[v] is dominated.
- gamma: minimum |S| with N[S] = V.
- gamma_t: minimum |S| with N(S) = V.

Games end when no legal move exists; for trees with n>=2 this
coincides with full domination.

## Method and validation

Two independent C++17 implementations (`code/zdom1.cpp`,
`code/zdom2.cpp`) with different tree generators (centroid
decomposition vs. leaf-growth with AHU deduplication) and different
solvers (recursive minimax + branch-and-bound vs. iterative mask
DP + subset enumeration):

1. Both reproduce all documented counts n=4..16 exactly; tree
   counts match OEIS A000055.
2. Per-tree results are byte-identical between the two
   implementations for n=13..19 (raw data for n=17..19 in
   `data/*.gz`, SHA-256 in `MANIFEST.sha256`; uncompressed results:
   n=17 5fcef9b9a928f199f3298a0f6ab126fae530204f76d9e1d260d01e506f6f4802,
   n=18 95ad3370ee6effe3139af87dcb356147bb37472a22776f9508dcdea24257cc9a,
   n=19 d9b497a4cfef8cdf551bce10d80761e5517d911fd31c341b2b8366f5f606ac59).
   The n=19 runs used 12 index-modulo shards per implementation after
   VM restarts interrupted unsharded runs; solver and generator logic
   were unchanged, and the sharding pipeline had been verified
   byte-identically at n=13 and n=16.
3. G1: a third, deliberately naive Python reference implementation
   (`code/g1_reference.py`, literal set-based game semantics,
   trees from networkx) agrees for n=4..12.
4. G2: nauty certificates (pynauty, `code/g2_nauty_check.py`) of
   all generated trees at n=17, n=18 and n=19 are pairwise distinct
   and their count equals A000055, so each generated set is provably
   the set of all unlabeled trees; networkx.nonisomorphic_trees
   gives the identical certificate set in each case.

Sanity checks: gamma <= gamma_Zg <= gamma_g and gamma_Zg <= gamma_tg
hold for every tree at n=17, n=18 and n=19, zero violations.

## Reproduce

Requirements: g++ with C++17 and OpenMP (developed with
g++ 13.3.0, Ubuntu 24.04), Python 3.12 for the check scripts;
`pip install networkx pynauty` for G1/G2.

    cd code
    ./reproduce.sh          # builds both, recomputes n=17, n=18 and n=19,
                            # compares hashes with the archived data
    ./reproduce.sh 13       # quick test at n=13

Manual equivalent:

    g++ -O3 -fopenmp -o zdom1 zdom1.cpp && ./zdom1 17 out1.txt
    g++ -O3 -fopenmp -o zdom2 zdom2.cpp && ./zdom2 17 out2.txt
    cmp out1.txt out2.txt

Runtimes on the original VM (1.5 CPU): n=17 about 6 min per
implementation, n=18 about 25 min; the recorded n=19 shard sums were
about 59 min (implementation 1) and 68 min (implementation 2). The
default reproduction is therefore a multi-hour sequential run on that
VM. A GitHub Actions workflow for a single selected n is included at
`.github/workflows/reproduce.yml`; it has been run successfully
on the private repository staging for n=13. The hosted workflow
has not been run for n=17-19.

Verify this package: `./verify_manifest.sh` in the release root.

## Novelty boundary (honest statement)

A literature check on 2026-12-20 (OEIS, arXiv, GitHub, Zenodo,
MathWorld, phrase and number searches) found no documented
continuation beyond n=16. That is a statement about the documented
record, not a claim of worldwide first computation; unpublished
tables are not excluded. This is an incremental enumeration
result, not a new theorem; the asymptotic question (Problem 7.1
of the original paper, proportion with gamma_Zg = gamma_g) remains
open.

## Transparency

The computation and this package were prepared with AI assistance
(Juno, an AI agent) under human direction. Human responsibility:
Dieter (author; split-licence intention recorded 2026-12-20). No part
of this staging has been submitted to OEIS, connected to Zenodo or
published anywhere.

## Files

- `README.md`, `CHANGELOG.md`, `MANIFEST.sha256`,
  `verify_manifest.sh`, `CITATION.cff`, `.zenodo.json` (drafts)
- `data/`: counts CSV n=4..19, five b-files through n=19, per-tree
  raw results n=17/n=18/n=19 for both implementations (gzip;
  decompress with `gzip -d`, format per line: canonical encoding,
  then gamma_Zg gamma_g gamma_tg gamma gamma_t)
- `code/`: both C++ implementations, G1/G2 Python checks,
  `reproduce.sh`, plus the n=19 shard sources
  `zdom1-shard.cpp` / `zdom2-shard.cpp` and their resumable runner
  `n19-shard-run.sh` (build as `zdom{1,2}-n19-shard` with
  `g++ -O3 -fopenmp`; see `docs/n19-shard-dokumentation.md`)
- `docs/ (incl. G1 n=19 sample `docs/g1-n19-stichprobe.md`, shard/merge documentation `docs/n19-shard-dokumentation.md`, and the run/G2 logs `docs/n19-lauf.log` and `docs/g2-n19.log`)`: frozen protocol, result reports including n=19,
  validation gates report, OEIS draft (German working documents)
- `.github/workflows/reproduce.yml`: manually dispatched or
  path-triggered reproduction workflow; included in
  `MANIFEST.sha256` because it is part of the repository state and
  affects reproducibility.
