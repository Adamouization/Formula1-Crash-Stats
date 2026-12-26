# Formula 1 DNF Stats

## Website preferences

- Use **Formula 1 DNF Stats** for the page heading and browser title, and **F1 DNF Stats** in the navbar. Keep the red DNF logo.
- Keep both **New** and **Original** layouts. Use a labelled, keyboard-accessible footer switch. Keep its state in sync with the URL on reload and browser Back/Forward. Preserve filters when switching.
- Keep the site lightweight: Django, plain JavaScript and CSS, and self-hosted assets. Both views use the same F1DB data. Preserve attribution and follow [UPDATE.md](UPDATE.md) for data refreshes.
- Keep changes focused. Update browser tests and CI assertions when changing visible labels or interactions.

## Local checks

Use Python 3.12 and `uv` with the lockfile. Run `uv run --locked manage.py test` and `git diff --check`. For UI changes, start `uv run --locked manage.py runserver 127.0.0.1:8147` and run `uv run --locked --group browser tests/browser.py` in another shell.

The browser suite covers 1440, 390 and 320 px. If Playwright cannot find Chromium, set `CHROMIUM` to an existing compatible executable or follow [README.md](README.md) to install it. Avoid hardcoding a browser cache version.

## Publishing and deployment

Production is [f1-dnf-stats.fly.dev](https://f1-dnf-stats.fly.dev/) on Fly.io, using the existing `f1-dnf-stats` app in London (`lhr`). Keep the existing `fly.toml` and Dockerfile. No hosting migration or new app is needed.

When asked to push and deploy:

1. Check the diff, branch and remote. Commit only the requested changes and push to `origin/master` (`Adamouization/Formula1-Crash-Stats`). Confirm the working tree is clean and `HEAD` matches the pushed commit. Fly builds from the local directory.
2. Use Fly MCP for app inspection and health checks. Use **flyctl for the release**. This combination worked with read-only MCP deployment access and no linked GitHub source. A GitHub push alone does not verify a release. If the user explicitly requires MCP only, respect that constraint.
3. From the repository root, run the following commands. On this Mac, the CLI is installed outside the usual `PATH`; elsewhere use `flyctl` or `fly` from `PATH`.

   ```bash
   ~/.fly/bin/flyctl status -a f1-dnf-stats
   ~/.fly/bin/flyctl deploy --remote-only -a f1-dnf-stats
   ```

   Confirm the target before deploying. Use the existing Fly login and app secrets. Keep tokens and sign-in codes out of chat, logs and commits.
4. Check the final rollout output and Fly MCP `list_app_health_checks`. Verify `/`, `/static/car.svg`, `/api/seasons/2026/` and `/seasons.csv` on production. Run the live browser suite:

   ```bash
   PREVIEW=https://f1-dnf-stats.fly.dev/ uv run --locked --group browser tests/browser.py
   ```

5. Report the live URL, GitHub commit, health status and browser results concisely. State any failed or skipped checks. If the rollout times out, inspect the current release before retrying.
