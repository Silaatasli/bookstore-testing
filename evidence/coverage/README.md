# Coverage before and after the fixes

| Measure | Before (original code, starter tests) | After (fixed code, full suite) |
|---|---|---|
| Statement | 30/50 = 60.0% | 50/50 = 100% |
| Branch | 11/26 = 42.3% | 26/26 = 100% |
| Tests | 2 passed | 87 passed |

Before: `evidence/baseline/`. After: this folder, run on 2026-12-12 with Python 3.12.10 on the code after
DEF-O1, DEF-O2 and DEF-P1 were fixed (`python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing`).
