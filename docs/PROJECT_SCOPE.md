# Project scope

MarketPulse compares two video game stocks with the Nasdaq 100 over one year.

## Team

PNLMAKERS, group 1. Instructor: Steve Elanga.
Repository: https://github.com/Justglz/PNLMAKERS-final-project-g01

| Member | Role | Reviews the work of |
| --- | --- | --- |
| Justin Gailliez (team lead) | Project base, CI and deployment | Aaron |
| Killian Calais | Project scope and data | Justin |
| Florian Dubreu--Cazin | Analytics and charts | Killian |
| Aaron Dinguirard | Dashboard and final version | Florian |

Scope written on 30 December 2026.

## Question

**Did the release of GTA VI on 19 November 2026 move Take-Two and Sony differently from the
Nasdaq 100?**

Take-Two publishes the game. Sony sells the PlayStation 5, one of the two consoles it runs on.
The index shows what the rest of the market did at the same time.

The dashboard is for students and individual investors who follow the video game industry.
It does not give investment advice.

## Symbols

| Role | Name | Yahoo ticker | Market | Currency | Link with the index |
| --- | --- | --- | --- | --- | --- |
| Benchmark | Nasdaq 100 | `^NDX` | Nasdaq | USD | |
| Instrument A | Take-Two Interactive | `TTWO` | Nasdaq | USD | Member since December 2023 |
| Instrument B | Sony (ADR) | `SONY` | NYSE | USD | Not a member, same sector as Take-Two |

The three series trade on the same days and in the same currency, so they are easy to compare.

## Data

- **Source:** Yahoo Finance. Bloomberg is not included.
- **Period:** one year by default. The study of GTA VI uses a longer history.
- **Frequency:** daily.
- **Fields:** open, high, low, close and volume.
- **Adjustment:** prices are adjusted for dividends and stock splits.
- **Closed days:** weekends and holidays have no row. We do not fill them.
- **Missing dates:** we compare the three series only on the dates they have in common.
- **Source not available:** the dashboard uses the last saved prices and says that they are not
  up to date.

## Dashboard

Indicators for each stock and for the index:

- last price and its date
- performance over the period
- annualised volatility and Sharpe ratio
- maximum loss from a top
- for the two stocks, the difference with the Nasdaq 100 and the beta

Charts:

- the three series in base 100
- the performance of each stock minus the performance of the index
- the drawdown, which is the loss from the last top
- the effect of an event, with GTA VI selected by default

The user can choose the stocks, the period and the event, and hide the events on the main chart.
A clear message appears if data is missing.

## Backlog

Each task has an issue with its acceptance criteria, a developer and a reviewer.
All tasks are in the [issues](https://github.com/Justglz/PNLMAKERS-final-project-g01/issues?q=is%3Aissue).

| Task | Developer | Reviewer | Issue |
| --- | --- | --- | --- |
| MarketPulse name and release job | Justin | Killian | #4 |
| Project scope | Killian | Florian | #6 |
| Data layer | Killian | Florian | #7 |
| Returns, base 100 and comparison | Florian | Aaron | #10 |
| Event study and charts | Florian | Aaron | #12 |
| Dashboard | Aaron | Justin | #14 |
| Final version | Aaron | Florian | #18 |

## Run and test

```bash
./scripts/run.sh                 # start the dashboard on http://127.0.0.1:8050
source .venv/bin/activate
pytest -q                        # run the tests, without network access
ruff check .
```

## Risks

| Risk | What we do |
| --- | --- |
| Yahoo Finance does not respond or changes its format | Check the data, keep a local copy |
| No access to Bloomberg | The project works without it, with Yahoo Finance only |
| Sony depends on many other things than GTA VI | Say it clearly in the results |
| One event does not prove a cause | Present the result as an observation |

## Out of scope

- More than two stocks
- Price predictions and investment advice
- Real-time prices
- Online hosting
