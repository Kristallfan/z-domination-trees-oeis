# Environment (recorded 2026-12-20)

- OS: Ubuntu 24.04 (VM, 1.5 CPU)
- g++ 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1), C++17, OpenMP
- Python 3.12.3
- G1/G2 check scripts additionally need networkx and pynauty
  (`pip install networkx pynauty`); the exact versions used for
  the original n=17/n=18 G1/G2 runs were not recorded — honest gap,
  to be pinned in the clean-environment run before publication.
- n=19: both unchanged solvers/generators were run in 12
  index-modulo shards per implementation after VM restarts had
  interrupted unsharded runs. Shard sums were about 59 min
  (implementation 1) and 68 min (implementation 2). The n=19 G2
  nauty check used networkx 3.7 and pynauty 2.8.8.1 and passed,
  including equality with the networkx certificate set.
- The included GitHub Actions workflow targets `ubuntu-24.04`; it
  was executed on the private repository; run #6 (2026-12-20)
  reproduced n=13 successfully on the hosted runner.
