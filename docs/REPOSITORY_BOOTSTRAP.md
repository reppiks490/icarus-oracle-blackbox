# Repository bootstrap: V14 Phase XXII
This is a runnable Phase XXII seed, NOT a replacement for the full 203-test V14 archive. The original 181-test baseline, earlier phase code and evidence remain in the separate downloadable archive. Do not recreate missing files or pretend they are present. Import the original source archive in a separate reviewable branch when accessible; preserve all historical files, and never publish original private images or credentials. The complete V14 archive SHA256 is e0e05d334f301ce00c3a10c19a4f183154468286262d671ecffecf4aa99e89d9. Phase XXII subset includes copied math, 22 new tests, session source rows and findings. Run from repository root:
```sh
python -m unittest discover -s code -p 'test_phase22*.py' -v
python code/phase22.py
python code/phase22_benchmark.py
```
The historical phase20 audit itself requires full V14 data; do not claim that audit runs from this subset. No deploy, live trading, private source circumvention or fees.
Read AGENTS.md and issues #1–5 for baton protocol. All anchor-selection tests were negative on the eight additional days. Keep this holdout frozen.
