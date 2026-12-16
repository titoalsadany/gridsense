# networks build benchmark

Run on 2026-12-11, CPU Intel64 Family 6 Model 170 Stepping 4, GenuineIntel, Windows-11-10.0.26300-SP0. One dataset per network (EV share 50 %, seed 0), built from scratch twice. Stage times and total come from the first, untraced build. Peak MB comes from the second build, run under tracemalloc (Python allocations only; it excludes memory held outside Python's allocator and so can understate the process size). Disk MB is the size of the built folder. Source is the card's source_kind; the max diff columns are the card's largest differences between the fast solver and pandapower over the sampled validation steps.

| network | load s | solve s | validate s | write s | total s | peak MB | disk MB | source | max vm diff p.u. | max line diff % | max trafo diff % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| urban6 | 0.319 | 1.682 | 0.987 | 1.049 | 4.036 | 425.5 | 20.79 | gridform | 7.4e-09 | 1.1e-05 | 4.4e-06 |
| urban6_2024 | 0.307 | 1.634 | 0.8 | 0.703 | 3.444 | 426.9 | 20.9 | gridform | 7.3e-09 | 1.1e-05 | 4.4e-06 |
| urban6_2034 | 0.33 | 1.653 | 0.833 | 0.774 | 3.589 | 447.7 | 21.55 | gridform | 5.3e-12 | 4.6e-09 | 3.8e-09 |
| rural3 | 0.289 | 4.646 | 0.972 | 1.048 | 6.954 | 810.9 | 31.15 | gridform | 9.9e-09 | 9.4e-06 | 5.1e-06 |
| rural3_2024 | 0.328 | 4.807 | 0.879 | 1.061 | 7.074 | 836.0 | 32.57 | gridform | 9.7e-12 | 8.3e-09 | 9.3e-09 |
| rural3_2034 | 0.354 | 4.689 | 0.874 | 1.065 | 6.982 | 843.3 | 32.97 | gridform | 1.1e-11 | 1.2e-08 | 1.8e-08 |

Versions: python 3.12.10, numpy 2.4.6, pandas 2.3.3, pyarrow 26.0.1, pandapower 3.2.1, simbench 1.6.1, sklearn 1.10.0
