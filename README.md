# MarketPulse

A Dash dashboard about the video game industry. It follows two stocks, Take-Two and Sony,
and compares them with the Nasdaq 100. The main question: how do game releases, especially
GTA VI (19 November 2026), move these stocks?

Final project for the Linux, Git & Python course, by team PNLMAKERS.
The choices behind the project are in [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

![The MarketPulse dashboard](docs/dashboard.png)

## Quick start

You need Linux, Git, Python 3.12 and its `venv` module.
On Ubuntu 24.04: `sudo apt install git python3.12 python3.12-venv`.

```bash
git clone https://github.com/Justglz/PNLMAKERS-final-project-g01.git
cd PNLMAKERS-final-project-g01
./scripts/run.sh
```

Then open http://127.0.0.1:8050. Press `Ctrl+C` to stop.

The script creates the virtual environment, installs the dependencies and starts the
dashboard. You can run it again at any time. To change a setting, copy `.env.example`
to `.env`.

## Architecture

Each layer has one job:

| Folder | Role |
| --- | --- |
| `src/data` | Acquire: download prices, check them and keep them in a cache |
| `src/analytics` | Compute: returns, risk and event study |
| `src/app` | Display: the Dash page, charts and callbacks |

`src/config.py` holds the shared settings. `tests/` has one folder per layer.

## Code style

We want code that is clear, simple and easy to understand:

- Short functions that do one thing.
- Names that say what they contain.
- The simplest solution that works.
- Comments that explain why, not what.
- Tests that are short and easy to read.

Ruff checks the formatting, and every pull request is read by another team member.

## Data sources

All prices go through one function, `get_prices`:

1. The saved prices, if they are less than 15 minutes old
2. Yahoo Finance
3. The older saved prices, if Yahoo Finance does not respond. A banner says it.

Bloomberg is not included.

| Company | Yahoo ticker | Currency |
| --- | --- | --- |
| Take-Two Interactive | `TTWO` | USD |
| Sony (ADR) | `SONY` | USD |
| Nasdaq 100 (benchmark) | `^NDX` | USD |

## Development

Run `./scripts/run.sh` once to create the environment, then:

```bash
source .venv/bin/activate
pytest -q
ruff check .
ruff format --check .
```

Optional: check the formatting and look for secrets before each commit.

```bash
pip install pre-commit
pre-commit install
```

Nobody pushes directly to `main`. Each change goes through a branch and a pull request,
with one approval and a green CI.

## Deployment

On a server, the dashboard runs with gunicorn as a systemd service.
See [deploy/README.md](deploy/README.md).

## Results

Prices from Yahoo Finance, retrieved on 30 December 2026.

Over one year, from 30 December 2025 to 30 December 2026:

| | Performance | Difference with the Nasdaq 100 | Volatility | Sharpe ratio |
| --- | --- | --- | --- | --- |
| Take-Two | -20.2 % | -28.4 points | 38.9 % | -0.39 |
| Sony (ADR) | +2.6 % | -5.6 points | 29.2 % | 0.23 |
| Nasdaq 100 | +8.2 % | | 24.3 % | 0.45 |

Around GTA VI, we look at the abnormal return: the return of the stock minus the return
expected from the Nasdaq 100.

| Day | Take-Two | Sony (ADR) |
| --- | --- | --- |
| 2 May 2025, first delay | -7.9 % | -1.2 % |
| 7 November 2025, second delay | -8.0 % | -1.8 % |
| 18 November 2026, first reviews | +6.3 % | -0.1 % |
| 19 November 2026, release | -3.4 % | +1.6 % |

- Take-Two moved much more than Sony on the news about GTA VI.
- Take-Two rose on the day of the reviews and fell on the day of the release. The good news may
  have been in the price already, but our data cannot prove it.
- A successful game did not make a good year: Take-Two stays far behind the Nasdaq 100.

![Abnormal return of Take-Two around the release](docs/event.png)

## Limits

- One event does not prove a cause. Other news can come out on the same days.
- The reviews and the release are one day apart, so their effects are mixed.
- We did not run a statistical test on the abnormal returns.
- Sony depends on many other things than GTA VI, for example the yen.
- The Sharpe ratio uses a risk-free rate of 0 %.
- Yahoo Finance is free and can stop responding. The first start needs Internet.
- Prices are daily. During the trading day, the last one is not final.

## Release

Before the final version, check that:

- [ ] All pull requests are merged and the CI is green on `main`
- [ ] A fresh clone starts with `./scripts/run.sh` on a clean Linux machine
- [ ] The dashboard runs for 10 minutes without an error
- [ ] The dashboard still works without access to Yahoo Finance
- [ ] The systemd service restarts after a kill
- [ ] The screenshot, results and limits are in this README
- [ ] There is no secret in the repository

Then create the tag:

```bash
git switch main
git pull --ff-only
git tag -a v1.0.0 -m "MarketPulse v1.0.0"
git push origin v1.0.0
```

The CI runs all the checks on the tag, then publishes the release on GitHub with an archive
of the code.

## Team

| Member | Part |
| --- | --- |
| Justin | Project base, CI and deployment |
| Killian | Data |
| Flo | Analytics and charts |
| Aaron | Dashboard and final version |
