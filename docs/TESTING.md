# Testing

Run setup first, then from the project root on Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test.ps1
# Include browser tests (Microsoft Edge required):
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test.ps1 -Browser
```

The script starts the isolated PostgreSQL 17 test service, runs pytest, Ruff, Alembic's schema check, frontend lint, Vitest and the production build. Pytest refuses any database URL whose database name is not `masar_test`. Integration fixtures use PostgreSQL; SQLite is never substituted. Test data is synthetic. Model and SMTP calls are mocked in deterministic backend tests.

Generated reports, local evaluation exports and screenshots are not part of the public source. Test success does not establish legal compliance, general PDF extraction accuracy or production readiness.

Optional live evaluation scripts are documented in the [demo walkthrough](HACKATHON_DEMO.md). Review their effects first: live demos can create synthetic records and sandbox email. Real SMTP requires explicit configuration and authorization; SMTP acceptance is distinct from delivery.
