# Test results

Run from the project root:

```powershell
python -m pytest -q
```

The test suite covers clinical priority ordering, the two-strike no-show policy, and automatic ETA adjustment when a doctor records a delay or break.

Latest local verification: **2 passed**. The optional regression model evaluates at **MAE 12.13 minutes** on its synthetic dataset. Tests use a temporary SQLite database and do not change `backend/data/smartq.db`.
