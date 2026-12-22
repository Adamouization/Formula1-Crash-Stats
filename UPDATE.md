# Rebuild the race archive

The production site reads only `app/data/summary.json` and `app/data/details.json`. Rebuild offline from the [F1DB CSV release](https://github.com/f1db/f1db/releases/tag/v2026.23.0) after downloading it:

```bash
uv sync --locked
curl -fL https://github.com/f1db/f1db/releases/download/v2026.23.0/f1db-csv.zip -o .venv/results.zip
uv run --locked scripts/import_results.py .venv/results.zip
uv run --locked manage.py test
git diff -- app/data
```

`scripts/import_results.py` checks the release SHA-256 before reading any CSV. It reads the exact `f1db-races-race-results.csv` member (a wildcard also matches sprint results), validates race IDs and season/round pairs against `f1db-races.csv`, resolves names from `f1db-drivers.csv`, and checks that every race has results. The ZIP is disposable and excluded from Git.

For a new snapshot:

1. Pick a completed championship release. Check [release metadata](https://api.github.com/repos/f1db/f1db/releases/latest), license, asset `digest` and final round. Update `VERSION`, `DIGEST` and expected year range in the importer.
2. Audit any new status and retirement reason values, missing reasons and shared drives. Keep explicit classifications and document any change in definitions. Confirm calendar completeness and separately check the last event.
3. Rebuild both files. Reconcile counts against the source CSV and review any historical revisions. Adjust coverage dates, counts, tests, methodology and release links. Run Django tests and browser checks from the README.
4. Commit the importer and both JSON files together. Retain F1DB attribution and the CC BY 4.0 link.
