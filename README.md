# DNF Archive · Formula 1 Crash Stats

[![Build and test](https://github.com/Adamouization/Formula1-Crash-Stats/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/Adamouization/Formula1-Crash-Stats/actions/workflows/ci.yml)

An independent Django explorer for 77 seasons of championship racing. One stacked chart and a sortable season table share a date range. Switch to DNFs per race, isolate causes, or compare a season with the trailing five-year average. Select a bar or year to search the underlying driver results by race, name or reason.

## Local development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage Python 3.12 and the project environment. The app uses Django 5.2 LTS. No database, migrations, Node build, API key or runtime data requests to third parties.

```bash
uv sync --locked
uv run --locked manage.py test
uv run --locked manage.py runserver 127.0.0.1:8147
```

Open [the explorer](http://127.0.0.1:8147/). Use arrow keys or Home/End to move between bars, Enter to open details and Escape to close. The season table works without JavaScript. The custom chart, sorting, filters and detail dialog use plain browser JavaScript. For a CSV export, request [the CSV endpoint](http://127.0.0.1:8147/seasons.csv) directly.

For optional end-to-end checks with the server running, use a second shell. The `browser` dependency group is only needed for these checks:

```bash
uv run --locked --group browser playwright install chromium
uv run --locked --group browser tests/browser.py
```

Override `CHROMIUM` for an existing browser executable or `PREVIEW` for a different base URL. The script exercises desktop and touch layouts, including a 320 px viewport.

When dependencies change, run `uv lock` and include `uv.lock` with the `pyproject.toml` change. To refresh Django within the supported LTS series, run `uv lock --upgrade-package django`.

## Data and definitions

Derived from [F1DB v2026.23.0](https://github.com/f1db/f1db/releases/tag/v2026.23.0), released 6 December 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: join drivers and races, group reasons, aggregate season totals and retain selected fields for DNF details. Credit F1DB and indicate modifications when sharing the data.

- 1950 through Abu Dhabi 2026: **1,172 races, 27,797 result rows, 8,800 DNFs**. Only championship race results, including championship Indianapolis 500s. No sprints.
- Each `positionText == "DNF"` driver result counts once. Shared cars can have multiple results. Classified drivers who stopped early are excluded. There are **1,868 crash DNFs**: Accident, Accident damage, Accident on formation lap, Fatal accident, Collision, Collision damage or Fatal collision. Two drivers retiring from one collision count twice. This archive cannot measure all incidents, injuries or safety risk.
- Spin and Spun off (case-insensitive) account for 663 DNFs. The other 6,269 include mechanical failures and 25 unspecified reasons. Numeric classifications, NC, DSQ, DNS, DNQ, DNPQ, DNP and EX remain separate. Classification conventions and reason completeness vary historically.
- Per race = selected DNFs divided by all championship races that year. The optional line uses the arithmetic mean of five annual values, including the current year and pre-filter history. It begins in 1954. Chart cause toggles leave the full table and CSV intact.
- `GET /api/seasons/2026/` returns `year` and `records` arrays of `[round, Grand Prix ID formatted for display, driver name, reason, category]`. `GET /seasons.csv?from=1984&to=1986` exports inclusive annual totals; omit bounds for the full dataset.

The original Flask application read manually saved Wikipedia HTML for 1950–2021, including non-starts and qualifying failures in its DNF total. Those files remain in `app/raw_data/` for historical reference. Their counts are not mixed with this series. See [UPDATE.md](UPDATE.md) for reproducibility.

## Fly.io

`fly.toml` targets the existing [f1-dnf-stats](https://f1-dnf-stats.fly.dev/) app. The Docker image installs locked dependencies, collects static files for WhiteNoise and runs Django with Gunicorn on port 8080. Keep both generated JSON files in `app/data/` committed. No volume or database is required.

From the repository root, check `fly secrets list`. If `DJANGO_SECRET_KEY` is missing, stage it once before deploying:

```bash
fly secrets set --stage DJANGO_SECRET_KEY="$(openssl rand -hex 48)"
```

Run `fly deploy` to release. Fly supplies `FLY_APP_NAME`, which disables debug mode, allows the app's `.fly.dev` hostname and enables HTTPS detection behind Fly Proxy. Set `DJANGO_ALLOWED_HOSTS` for additional comma-separated custom hostnames. A missing production key prevents startup. To verify locally with these environment variables set:

```bash
uv run --locked manage.py check --deploy
uv run --locked manage.py collectstatic --noinput
```

The default one-year HSTS policy is host-only. Django warns about subdomains and preload (W005/W021). Set `DJANGO_HSTS_SUBDOMAINS=1` only when all subdomains support HTTPS. Additionally set `DJANGO_HSTS_PRELOAD=1` only if the domain owner intends to opt into preloading. These settings do not submit a domain to the preload list.

After deployment, check `fly status`, `/`, `/static/car.svg`, `/api/seasons/2026/` and `/seasons.csv`.

## Credits

Project by [Adam Jaamour](https://adam.jaamour.com/). Code: [LICENSE](LICENSE). Data: F1DB, CC BY 4.0. Self-hosted [Inter](app/static/inter-license.txt) and [Barlow Condensed](app/static/barlow-license.txt) Latin WOFF2 files via Fontsource, SIL OFL. Independent fan project, unaffiliated with Formula 1.
