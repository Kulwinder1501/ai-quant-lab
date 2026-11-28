# Forward test: does the NIFTY50 60-minute volatility-expansion flag separate better and worse bot entries? (pre-registered, DRAFT until committed)

Status: written 2026-11-02. It binds when committed. The window **does not open until the predictor stream is running again** (section 3): the stream is down today because of a defect found while writing this document, and the day it resumes is recorded in a dated note, not chosen here.

## 1. What question this asks, and what it does not

The one signal that survived our earlier research is volatility expansion: given range and ATR features, a model predicts whether the next two 60-minute bars will have a larger, similar or smaller high-low range than the last two. It has statistical skill (rolling-origin walk-forward on NIFTY50 60m/2-bar: beat trivial in 10 of 10 windows) and **no trading edge on its own** (the option market already prices it; the straddle vehicle is closed). Its recorded use is as risk and regime context, not as a trade.

This test asks a narrow, practical question: **when the live system's own stored prediction says the next two hours will contract, do the paper bots' NIFTY50 entries do worse?** If so, a filter that skips those entries is worth a separately pre-registered shadow trial. It does not ask whether the bots make money, whether the model is accurate, or anything about BANKNIFTY.

It does not test the existing `VolatilityRiskControl` rule (which halves option-buying size when the 5m production champion says EXPANSION). The outcome below is divided by planned risk, so position size does not affect it.

## 2. Hypothesis (one primary)

**H1.** Closed NIFTY50 trades by AutoBot-Sniper and AutoBot-Scalp1m that open while the applicable stored prediction (section 4) is **CONTRACTION** have a **lower** mean net result per planned risk than such trades opened while it is STABLE or EXPANSION.

Direction and reason fixed now: both bots buy options on momentum entries, which need the range to extend; a compressing range means decay and chop. CONTRACTION is the comparison class because it is the large class (about 46% of covered trades and 34% of stored 60m predictions), so both groups have enough trades. EXPANSION against the rest has too few days to test (about 9%) and is descriptive only.

## 3. Status of the predictor stream (why the window is closed today)

The NIFTY50 60m/2-bar family wrote 213 predictions from 2026-08-13 to 2026-10-30 and **nothing since**, along with about 300 to 380 other volatility shadow predictions a day on the `ml-feature-v7` schema and two of the six directional models. Cause, found 2026-11-02: the `ml-feature-v7-pa4` schema added on 2026-10-31 (commit `26f2c4ec`, deployed 10-31) has exactly v7's columns, and a lookup from columns to schema version in `reference_data.py` returned the later name for every v7 artifact, so inference rejected all of them ("Reference metadata has an incompatible feature-schema version"). 125 registered models fail on the running code; 0 fail on the fix, which is committed in the clean clone and not yet deployed.

The window opens on the first session after the fix is deployed on which the family writes predictions again. A dated note records that session. Sessions before it are not in the window.

## 4. The predictor (frozen) and when it applies

Rows of `auxiliary_model_predictions` joined to `model_versions` and `candles` (the source bar) where:
- instrument is NIFTY50 and `label_scheme` is `volatility-expansion-v1`;
- `model_key` begins `volatility-expansion-lightgbm--NIFTY50--60m--h2--`, with any feature-schema suffix (today `ml-feature-v7`; a later `ml-feature-v7-pa4` model of the same family is included) and any stage;
- one row per source bar; if several models wrote the same bar, the latest `created_at`, then the smaller `model_key`.

**Availability** is `created_at` (never `evidence_cutoff_at`, which in stored rows can be later than `created_at`). **Applicability:** a prediction applies to a trade if `created_at <= opened_at` and the trade opens within **120 NSE session minutes after the source bar's close**, counting only 09:15 to 15:30 on trading days (holidays from `nse_holidays`), with the source bar's close capped at 15:30. If several apply, the one with the latest source-bar close wins. A trade with no applicable prediction is **not in the population** and is counted.

The label is the stored `prediction` text. Nothing is recomputed or re-run.

## 5. Population and outcome

- Trades: `paper_trades.status = 'CLOSED'`, not `excluded_from_evidence`, account AutoBot-Sniper or AutoBot-Scalp1m, underlying NIFTY50, opened at or after the window start, with planned risk `(entry_price - initial_stop_loss) * quantity > 0`.
- **Outcome per trade (same definition as the FRVP study):** `realized_pnl / ((entry_price - initial_stop_loss) * quantity)`, net of fees (`realized_pnl` already is).
- BANKNIFTY and the third bot are excluded: no 60m stream exists for BANKNIFTY, and AutoBot has too few trades.

## 6. Test and the single look

- **Statistic:** mean outcome of in-population trades flagged STABLE or EXPANSION minus the mean outcome of those flagged CONTRACTION (trade-weighted).
- **Interval:** day-clustered bootstrap (resample trading days with replacement, 10,000 draws, seed 20261102), 95% two-sided. Trades on one day share a market, so the day is the unit.
- **Sample rule, judged once:** at least 200 in-population trades, at least 50 trading days with at least one, and at least 60 trades in each flag group. Interim counts only; no interval, mean or p-value of the outcome by flag before then. If the rule is not met by 2027-06-30 the result is "not assessable".

## 7. Pass rule (all four)

1. The lower end of the interval is above zero.
2. The difference is positive in **each bot separately** (sign only; the smaller bot is too small for an interval).
3. The difference is positive in **both halves** of the in-population days (first half and second half by date).
4. The result is reported with the mean outcome of all in-population trades and of the retained (non-CONTRACTION) trades. Their sign is not a gate: a filter can improve a losing bot without making it profitable, and the report says which.

## 8. Power and false-pass probability (simulated now)

Assumptions, from the stored data (counts and the overall spread only, never the outcome by flag): per-trade standard deviation 1.15 R (113 NIFTY50 trades since 2026-09-04), about 3.6 covered trades on each trading day that has any, the flag persistent within a day (only 11 of 25 days with trades showed both states), day-level spread 0.4 R. 95% interval, day-clustered bootstrap:

| True gap (non-CONTRACTION minus CONTRACTION) | About 66 days with trades (about 240 trades) | About 100 days (about 360 trades) |
|---|---|---|
| 0 R (no effect) | 3% pass | 3% pass |
| 0.3 R | 43% | 66% |
| 0.5 R | 86% | 98% |
| 0.75 R | 100% | 100% |

The four-part rule is stricter than the interval alone, so real pass chances are a little lower. Read this as: a gap under about 0.3 R will usually be missed; a failure means "not shown", not "absent".

## 9. Descriptive only, never a basis for a verdict

EXPANSION against the rest; the three classes separately; the stored `confidence`; each bot; entry hour (the flag and time of day are related, see limits); the 5m production champion's flag (the one the live risk control reads); the settled accuracy of the stored predictions against the trivial majority; coverage (share of trades with an applicable prediction). Sessions or bots that change behaviour: the date of any material change to a bot's entry rules or version is recorded and reported; trades are never dropped by hand.

## 10. What each outcome does

- **Pass:** recorded as "the flag separated entries in the predicted direction on N forward trades". The next step is a **separately pre-registered shadow trial** (log what would have been skipped, change nothing). It does not turn on a live filter, and it is not an edge claim.
- **Fail or not assessable:** the idea is dropped for this predictor. No re-tuning of the class, band, horizon, timeframe, algorithm or window on these trades; a different form is a new pre-registration.

## 11. Data reserved and what has been looked at

Before this document I looked at: counts of trades and predictions, which flag would have applied to each trade since 2026-09-04 (113 trades: 45 CONTRACTION, 43 STABLE, 10 EXPANSION, 15 with no applicable prediction), the overall spread of outcomes, and the within-day flag mix. I did **not** look at any outcome split by flag. The stored predictions from 2026-08-13 and the trades since 2026-09-04 are **reserved**: not part of this test, and not looked at by flag until after the verdict, when they may be shown as a descriptive check.

## 12. The evaluator

Not yet written. Before the look it is written from the definitions above, committed with its SHA-256 recorded in a dated note, and run first in a **counts-only** mode (joins and coverage, no outcome) to check the mechanics. The look runs the committed file once.

## 13. Known limits

- The predictor is a CANDIDATE with a short live record (about 14 sessions of stored predictions); the earlier work found the 15m family at or below trivial live. Whether the flag separates anything is the open question; skill on its own labels is not shown here.
- The flag and the time of day are related (CONTRACTION is more common mid-session), and bot results may depend on time of day. The test cannot separate them; entry hour is reported.
- The flag is persistent within a day, so only part of the days have both states; most information is between days, and a few days can dominate.
- One index, two bots, one regime; paper trades, not live fills.
- The flag stream depends on the scheduler, the ML image and the 16:06 and hourly jobs staying healthy; a long gap lowers the count and moves the window, not the rules.
