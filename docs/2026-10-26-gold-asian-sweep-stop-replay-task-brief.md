# Task brief: does a wider stop help the Gold Asian Sweep? (research replay, read-only)

Owner: developer. Reviewer: Claude (reviews the pre-registration before any run, and the code and results after).
Estimated effort: 1 to 2 days. Status of live trading: gold live entries are OFF and stay OFF.

## Why this exists
On 2026-10-26 `gold-asian-sweep-v1` (v2) produced one SHORT idea at 14:36 IST. Its stop (sweep extreme 4022.37 + `stopBuffer` 0.40 = 4022.77) was hit at 18:00 IST, price peaked at 4025.42 at 18:04, and the target (4008.08) was reached at 18:53. An outside write-up proposed wider stop buffers and three other rules. Checked against our data, its numbers do not hold (its own proposed buffer, `max(0.5 x ATR15, $2)`, gives a stop of 4024.97 and is still hit). More important: this strategy has produced exactly ONE idea in its life. One afternoon cannot tune anything.
We have 2,119 days of stored XAU_USD bars (from 2020-01-01), so we can get a real answer. Details: memory note `gold-stop-hunt-writeup-checked-2026-10-26`.

## The one question
Using the strategy's own entry rules, does a stop buffer wider than $0.40 improve net expectancy per trade, after real spreads, over 2020 to 2026? Nothing else. Do NOT test the pre-NY filter, the max-age or break-even rule, the cooldown, or any other idea in this task; each is its own future pre-registered study.

## Hard rules (a breach means the work is rejected)
1. **Pre-registration first.** Commit `docs/<date>-gold-asian-sweep-stop-prereg.md` with every rule and threshold below fixed, and send it to the reviewer. No replay is run until the reviewer says "go". The script may be written and unit-tested on synthetic data meanwhile.
2. **No re-tuning.** If a result disappoints, report it. Do not change variants, thresholds, windows or exits and re-run. Any extra analysis is labelled "post hoc" and is not evidence.
3. **Read-only.** SELECT only on the database. Do not edit `gold-asian-sweep-strategy.ts`, its config, or `gold-asian-sweep-config-pin.test.ts`. Do not touch `run-gold-paper-trading-bot.ts`, the scheduler, or any container.
4. **Work in a separate clone and branch, never in the main checkout.** The running containers build from the main checkout; uncommitted files there can break a deploy.
5. **No look-ahead.** At signal time use only bars that already closed. ATR uses only earlier bars.
6. **No secrets in AI tools or chat.** Do not paste database credentials or keys anywhere.
7. Do not push; open a pull request for review.

## Design (fixed in the pre-registration, not chosen after seeing data)
- **Real code, not a copy.** Call `GoldAsianSweepStrategy.evaluate` unmodified, passing a point-in-time context built the way live builds it (reuse the market-context repository and `evaluateAsianSession`; do not reimplement the sweep detection). Defaults: Asia 00:00 to 06:00 UTC, London 06:30 to 11:30 UTC, first sweep of the day only, reward:risk 1.5, minRisk 0.20, maxRisk 15.0.
- **Series:** 5m and 15m (the two series the bot scans) as two separate cells. Check which series produced the 2026-10-26 idea (`trade_ideas.source_candle_id` to `candles.timeframe`) and report it.
- **Stop variants** (the sweep extreme plus a buffer; target stays at 1.5 x the new risk, as the code does):
  - V0 control: $0.40
  - V1: 0.25 x ATR(14) of the same series
  - V2: 0.50 x ATR(14)
  - V3: 1.00 x ATR(14)
  Ideas whose risk falls outside minRisk/maxRisk are dropped, as live does; report how many each variant drops.
- **Fills and costs.** Use the real 1m bid/ask history (`oanda_bid_ask_candles`, instrument `XAU_USD`, granularity `1m`; confirm coverage and report gaps). Enter at the first 1m bar after the signal bar closes: SHORT at the bid, LONG at the ask. Exit on the opposite side. Stop and target are checked on 1m highs and lows; if both are touched in one bar, count the STOP. If the entry bar gaps through the stop, fill at the open (worst case).
- **Exit if neither is hit:** close at 16:00 UTC the same day (21:30 IST, after the US open). Fixed before running.
- **Metric:** net R per trade = (exit - entry, signed) divided by the initial risk distance of THAT variant, after spread. Also report net dollars per trade, win rate and the break-even win rate implied by each variant's reward:risk. Win rate alone is not an acceptable headline: a wider stop raises win rate by shrinking the reward.
- **Statistics:** trades are at most one per day, so bootstrap by day (10,000 resamples). Paired difference of each of V1 to V3 against V0 on the same days. Split the history in half by date; both halves must agree in sign. Holm-correct the 6 comparisons (3 variants x 2 series).
- **Minimum sample:** at least 150 trades per cell, else the cell is reported as underpowered with no verdict. Report the trade count before looking at outcomes.

## Decision rules (fixed now)
- A variant is an IMPROVEMENT only if the paired net-R difference vs V0 has a Holm-adjusted 95% bootstrap lower bound above 0, both halves agree, and it does not rest on a few days (report the result with the 10 best days removed).
- If V0 itself has net R with a 95% upper bound below 0, the strategy loses at its current settings. Report that first; stop-width questions are then secondary.
- If no variant is an IMPROVEMENT, the answer is: keep $0.40 for now. That is a valid result, not a failure.
- Any adoption would be a NEW strategy version (config is pinned), shadow-only, with its own forward evidence. Not part of this task.

## Deliverables, in order
1. The pre-registration commit (above). Wait for "go".
2. The replay script (a CLI under `apps/api/src/interfaces/cli/` or a Python script under `docs/research-scripts/`, matching what is easier to run read-only) plus unit tests: a hand-built day with a known sweep, stop, target and spread, with the expected net R computed by hand, and a test that the script refuses to write to the database.
3. One run, with the raw trade list saved and a results doc `docs/<date>-gold-asian-sweep-stop-results.md`: counts, all variants (including losers), the paired differences, the halves, and a plain-language verdict.
4. A pull request. Do not merge or push to the shared branch.

## What the reviewer will check
Pre-registration committed before any result; real strategy code used; no look-ahead; spread and fills as specified; same-bar rule applied; halves and Holm applied; pinned config and live files untouched; tests present; negative results reported as they are.
