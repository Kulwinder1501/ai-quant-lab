# The user's FVG + order-block retest method, written as testable rules (frozen 2026-11-16, before any outcome was computed)

Source: the user's own description (chat, 2026-11-16): mark day top and bottom; when the market falls and forms an order block (OB) and a fair value gap (FVG) on the 5m chart with support there, wait for price to tap that FVG again and enter; target at least 100 points, book profit at 80% of target; FRVP low-volume gaps as targets. Mirror for rallies.

What cannot be tested, and why: (1) FRVP low-volume targets: index volume is zero and futures 1m bars exist only since 2026-09-01 (about 55 sessions); the target is therefore the user's own "at least 100 points" (BANKNIFTY), booked at 80%. (2) The user's discretion in judging which zones "look good", and the hand-chosen exit. This test measures the mechanical version only; a positive result would not prove the discretionary version, and a negative one would not disprove it.

## Rules (all frozen)
Data: index 5m candles (BANKNIFTY, NIFTY50), IST sessions. Primary: 5m, 2026-01-01 to 2026-11-13. Secondary replication: 15m, 2023-01-02 to 2026-11-13 (same rules, same percentages; bar counts scaled by timeframe as noted).

Long setup, formed on bar i (5m), all must hold:
- bar i-2 is bearish (close < open): it is the order block (OB), zone = its high-low.
- FVG: low[i] > high[i-2]; gap = [high[i-2], low[i]], gap height at least 0.02% of price.
- Prior fall: close[i-2] < close[i-14] (a 60-minute decline; 15m: close[i-2] < close[i-6]).
- Support: low[i-2] is within 0.15% above the day's lowest low so far, or within 0.15% of the previous session's low.
- Bar i closes between 09:30 and 14:30 IST.
Entry: the first retest. Over the next 36 bars (15m: 12 bars), the first bar j with low[j] <= low[i] (the gap top). Fill at the gap top, or at open[j] if the bar opens below it. Dead (no trade) if any bar between i+1 and j-1 closes below the OB low. No new entries after 15:00 or while a position is open.
Stop: OB low minus 0.02% of price. Target: entry plus 0.145% (80% of a 100-point BANKNIFTY target at about 55,000, scaled by price; the same percentage is used for NIFTY50). Time exit: close of the 15:10 bar (15:15 session end).
Within one bar, if stop and target are both touched, the stop is taken first. The entry bar is checked for the stop but not for the target (the order of events inside the bar is unknown, so a same-bar win is not allowed). A bar that opens beyond the stop or target exits at its open.
Mirror (short): bar i-2 bullish (the OB), FVG high[i] < low[i-2], gap = [high[i], low[i-2]], prior rise close[i-2] > close[i-14], resistance: high[i-2] within 0.15% below the day's highest high so far or the previous session's high; retest = high[j] >= high[i]; stop = OB high plus 0.02%; target = entry minus 0.145%.
Costs: 4 bps round trip of price, charged on every trade (index-futures style). Results are also shown gross. No option-premium modelling (it would add spread and theta on top).

## Variants (all reported, the primary named)
- P1 (primary): the rules above.
- V2: P1 without the support condition.
- V3: P1 with the target at the full 0.18% (100 points) instead of 0.145%.
No other variants. No parameter is changed after seeing results.

## Judgement (once)
Dev = setups formed up to 2026-06-30; holdout = from 2026-07-01 (5m). Statistic: mean net return per trade in bps, standard error clustered on session date.
P1 PASSES only if: holdout mean net > 0 with clustered t >= 2.0, dev mean net > 0, and the holdout mean is positive for both BANKNIFTY and NIFTY50 separately. Otherwise FAIL. The 15m run is a replication, reported alongside; a 15m FAIL with a 5m PASS is reported as unreplicated.
The 15m replication has no pass gate: it is reported by calendar year (2023, 2024, 2025, 2026), per instrument, and judged only as "same sign as the 5m result or not".
Power note: expect only tens of holdout trades per instrument; a FAIL on size alone is reported as UNDERPOWERED, not as disproof.

## Result (run 2026-11-16, script `docs/research-scripts/2026-11-15-strategy-search/zone_retest.py`)
P1 on 5m: FAIL. Pooled holdout (2026-07-01+): 67 trades, 47 sessions, win 38.8%, gross -2.0 bps, net -6.0 bps per trade, clustered t -3.0; pooled dev: 110 trades, gross +0.6, net -3.4 (t -2.3). BANKNIFTY holdout net -6.6 bps (t -2.6), NIFTY50 holdout net -5.1 (t -2.0): both negative. V2 (no support) and V3 (full target) also negative: pooled holdout net -4.6 (t -2.8) and -5.9 (t -2.6). 15m replication, 267 trades over 2023-2026 (P1): gross -0.7 bps, net -4.7 (t -3.8); same sign in every year and both instruments; long entries worst (NIFTY50 longs gross -4.6 bps), shorts about +1 to +2 bps gross, still negative net. Reading: the mechanical retest has no gross edge (about 0 bps before the 4 bps cost); the cost makes the net clearly negative. Limit that matters: the user gave no stop; the stop here is the OB edge, which averages 14-33 bps of risk against a 14.5 bps target, so reward is smaller than risk (needs a win rate near 63%); the user's actual stop is unknown. Not tested: FRVP low-volume targets, the hand-judged choice of zones, the hand-managed exits, option-premium execution.
