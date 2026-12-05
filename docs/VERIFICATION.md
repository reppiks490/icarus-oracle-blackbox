# V14 verification and artifact locations
Date: 2026-12-05. Research only.
- V13 original ZIP SHA256: 0c8f44d72a990e0e911ad430864eb310413718d9d7b3d0fb81f6f0e8a613c8b3. Fresh local 181/181 tests; 158/158 manifest.
- V14 full ZIP SHA256: e0e05d334f301ce00c3a10c19a4f183154468286262d671ecffecf4aa99e89d9. Fresh 203/203 tests (0.149s); 175/175 manifest entries; zip integrity OK. All 152 unchanged V13 entries identical, 6 documentation files extended, 0 missing. Full ZIP is separately downloadable in the current conversation, not in this repo.
- Remote evidence ZIP on NQMoney_Machine: C:\Users\tripl\ICARUS_BLACKBOX_RESEARCH\ORACLE_V14_REMOTE_EVIDENCE_20261205.zip. SHA256 15b51c89237ed40bba04e407f945927ae8267ca438b6ddc437587534c454935d; 40/40 entries matched original hashes; four full MP4 decodes exit 0. Raw media not copied into GitHub.
- Actual remote clone: C:\Users\tripl\ICARUS_BLACKBOX_RESEARCH\oracle-github-workspace. HEAD tested 826b3e89f70a6996712c476b6916c6d03c5f52d1. Python 3.11: python -m unittest discover -s code -p 'test_phase22*.py' -v => 22/22 pass in 0.047s, exit 0. python code/phase22_benchmark.py => exit 0; combined MAEs 107.46875/220.8125/187.953125/231.8125, exactly reproduced. This checkout is a runnable Phase XXII seed, not the full 203-test source tree. No market edge established.
- Do not run production, broker or unrelated repository actions. No live orders.
