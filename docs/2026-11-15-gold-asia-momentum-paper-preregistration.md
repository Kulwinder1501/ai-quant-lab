# Gold Asia-session momentum: paper-only forward test (frozen 2026-11-15)

Paper only. No orders, no bot, no live switch. Gold live entries stay off (decision of 2026-10-07).

## Rule (frozen)
Instrument XAU_USD, 15-minute candles, UTC days.
1. Signal = close of the 06:45 bar / open of the 00:00 bar - 1 (the 00:00-07:00 UTC move).
2. Trade only if |signal| > 1.0 x the mean |signal| of the previous 60 days (at least 30 days of history).
3. Direction = sign of the signal. Enter at the 07:00 bar open, exit at the 15:45 bar close (16:00 UTC).
4. Net return = gross - 2 bps round trip. Also reported at 4 and 6 bps.
5. Days with fewer than 80 bars are skipped. A day is settled only when the 15:45 bar exists.

## Where it comes from (all in-sample, NOT evidence)
Search of 186 gold rules, 2020-2026. This rule: development (to 2023) Sharpe 0.94, holdout (2024+) 1.06, full sample Sharpe 0.99, t 2.5, 648 trades, about 3.5 bps net per trade at 2 bps cost. t 2.5 is what the best of ~190 trials gives by chance. Everything up to 2026-11-13 is already used. Script: `docs/research-scripts/2026-11-15-strategy-search/`.

## Forward test
- Window opens Monday 2026-11-16 (UTC day). Earlier days never count.
- Ledger: `docs/2026-11-15-gold-asia-momentum-paper-ledger.csv`, rebuilt from stored candles by `gold_asia_paper_tracker.py` (idempotent, run whenever).
- Interim look: at 100 forward trades, report only (count, mean, Sharpe). No rule change.
- Verdict, judged once: at 250 forward trades or 2028-12-31, whichever is first.
  - PASS: mean net per trade > 0 at 2 bps and day-level t >= 1.65 (one-sided 5%).
  - FAIL: otherwise. A FAIL closes the idea.
  - If fewer than 100 trades by 2028-12-31: not assessable.
- No parameter, filter, or cost change after this date. A change is a new study with its own date.
- Expected pace: about 95 trades a year, so 250 trades is about 2.6 years.

## Honest limits
Real fills on gold may cost more than 2 bps; the 4 and 6 bps rows are reported so that this is visible. Half the in-sample profit came from ten days, so a flat or negative first year is not evidence against it.
