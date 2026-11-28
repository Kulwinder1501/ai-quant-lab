# Amendment 1 to the forward test of reversed-sign GEX on NIFTY50: pre-registered (DRAFT until committed)

Status: written 2026-11-02. It binds when committed. It amends `docs/2026-10-25-gex-forward-preregistration.md` (commit `508b5bf7`) and **replaces the "sOI-GEX Quantitative Research Charter v4.8" as the governing document for this hypothesis**; that charter is not adopted (section 9).

Nothing in the signal has been computed on any trading day from 2026-10-26 onward. Between 2026-10-25 and today only data-quality counts were looked at (section 6).

## 1. What this amendment does and does not change

**Unchanged, still frozen:** the hypothesis (NIFTY50, 60 minutes, the previous hour's move continues when GEX is positive and reverses when it is negative), the GEX definition and its calls-positive convention, the snapshot and price rules, the cost (1.9 index points round trip), the four-part pass rule, the single look at the first 100 usable trading days from 2026-10-26, and the script.

**Added by this amendment:** frozen-artefact hashes (2), a one-hypothesis statement (3), power and false-pass numbers (4), a check of the pass rule's false-pass rate that is able to pass (5), exact monitoring and look procedures (6, 7), what a pass leads to (8), and the reasons the charter was rejected (9).

If anything here seems to conflict with the 10-25 document, the 10-25 document wins.

## 2. Frozen artefacts

Hash the **committed (line-feed) content**, not a Windows working copy: the working copies here carry CRLF line endings and hash differently.

| File | Commit | git blob | SHA-256 of the committed content |
|---|---|---|---|
| `docs/2026-10-25-gex-forward-preregistration.md` | `508b5bf7` | `fcc1f19387b2e8817bf918e53af74fc66418e6b9` | `988ab311f0754d43c68960adfeabcc3e8f31ed590fcc8370122756596babb0d9` |
| `docs/research-scripts/2026-10-25-gex-forward-rerun.py` | `508b5bf7` | `1a2e7cf8de65cc11ded8e6bb968f9a9061e1bf05` | `f5d1bdc0c5c4c78bd05305e5426b647e164d5e55eb27ee44459c7e9757faaa8b` |

Reproduce with `git show 508b5bf7:<path> | sha256sum`. The look is run from the committed script, never an edited copy; a differing hash voids the look.

## 3. One hypothesis, no family

This programme tests **one** hypothesis, so the four-part rule is evaluated at its stated levels with no splitting for other tests. Everything else (BANKNIFTY, the textbook sign, other horizons, open-interest imbalance, expiry-day pinning, 30-minute drift by regime, barrier or touch studies, volatility or range outcomes) is **not tested here**. It may be reported descriptively next to the verdict and carries no verdict. Testing any of it needs its own pre-registration with a stated mechanism and a power figure, written before its data are looked at.

## 4. Power and false-pass probability (stated now)

The in-sample standard error was about 1.1 bp on 49 days, which implies a day-level standard deviation of about 8 bp. A simulation of the four conditions at 100 days (day-level normal draws, 40,000 runs per row; the bootstrap and placebo are replaced by their normal-theory stand-ins, so real chances are a little lower) gives:

| True mean signal return | Chance all four conditions pass |
|---|---|
| 0 bp (no effect) | about 2% |
| 0.8 bp (equal to cost) | about 16% |
| 1.6 bp (half the in-sample value) | about 49% |
| 2.2 bp | about 78% |
| 3.1 bp (the in-sample value) | about 97% |

So: a pass is unlikely to be a false alarm (about 2% under no effect). A failure is only "not confirmed" unless the true effect is large, and an effect near 1.6 bp or less is more likely missed than found. The in-sample figure is the best of 12 looks and is expected to shrink.

## 5. Check that the rule's false-pass rate is small (able to pass, unlike the charter's)

Purpose: the day-clustered bootstrap and the shifted-signal placebo were not checked against the strong overlap of 60-minute windows and the 12 to 18 minute snapshot spacing. Before the look, check by simulation that the **whole four-part rule** rarely passes when there is no signal.

- **Null runs:** 1,000. Each builds 100 days by resampling the 49 in-sample days with replacement, then breaks any link between the GEX sign and the price path by giving each day the GEX-sign series of a randomly chosen other day (swapping whole days, never rows), and runs the frozen script's four conditions unchanged.
- **Criterion:** the one-sided 95% Wilson upper bound on the false-pass rate is **at most 5%**, which means **38 or fewer passes of 1,000**. Chance this is met if the true false-pass rate is 2%: about 100%; at 3%: 94%; at 5%: 4%. It separates a safe rule from an unsafe one, and it can be passed.
- **Timing and use:** run by 2026-12-31, on in-sample data only. If it fails, the only permitted repair is to **tighten** the rule (for example a lower placebo p or more shifts), recorded as Amendment 2 before the look, from the null-run output alone and never from the forward signal. Loosening is not permitted. If the check is not run, the result is labelled "false-pass rate not checked".

## 6. Monitoring until the look (counts only)

Allowed: number of usable days, snapshots per day, collector gaps, export integrity. Not allowed: any mean, sign, correlation, plot or interim p-value of the signal on days from 2026-10-26.

A **usable day** is a NIFTY50 trading day on which the frozen script, with its own filters, produces at least one signal observation. Days are never dropped by hand, for outages or for any other reason; only the script's filters apply. Counts so far (snapshot runs between 09:35 and 14:45 IST): 10-26: 20, 10-27: 21, 10-28: 21, 10-29: 21, 10-30: 15 (a 10-30 Docker VM stall), 11-02: partial. That is 5 complete days of the 100 needed (85 minimum), so the look is expected around mid-March 2027. It is triggered by the usable-day count, never by the calendar.

## 7. The look

1. At the 100th usable day, export with the two SQL statements in the 10-25 document, ending at that day's close (later days excluded).
2. Record the SHA-256 of both CSV files and of the frozen script before running anything.
3. Run `python -I -W ignore <script> chain.csv m1.csv` once. Commit the raw output as a results document **before** any interpretation or extra analysis.
4. If fewer than 85 usable days exist by 2027-06-30, close the test as "not assessable".

## 8. What each outcome does

- **Pass (all four):** recorded as confirmed on 100 forward days for NIFTY50 at 60 minutes, and only that. It is a statistical regularity of the index, not a strategy. The next step is a **separately pre-registered replay on stored option quotes** (bid, ask, spread and the cost of a one-volatility-point error at the money), which must show a net edge after realistic option costs. A trade, a paper bot or a live order needs that replay and human review.
- **Fail or not assessable:** the signal is dropped. No re-tuning of sign, horizon, window or convention on these days; a different form is a new pre-registration.

## 9. Why the charter v4.8 was not adopted (checked 2026-11-02 against the database and repo)

- Its "sealed holdout" of 155 sessions (Jan 1 to Aug 17, 2026) does not exist for option chains: `option_chain_snapshots` starts on 2026-08-04, and no day before 08-18 has a snapshot in its 09:23 window. The only untouched data is future data, which is what the forward test uses.
- Its acceptance rule (the 90% Wilson interval of a test's false-rejection rate inside 4% to 6%) cannot be met at 1,000 or 500 simulations: no rejection count from 0 to 1,000 passes. Its "0 of 12 cells pass" results were therefore certain whatever the tests were worth.
- Its SQL names columns and a table that do not exist (`implied_volatility`, `delta`, `gamma`, `candles_1m`; the real ones are `vendor_*` and `candles`), never says where volatility, the rate or the forward come from, and never defines its "Peak" and "Reflected Control" strikes.
- Its 22 tests need an effect of 0.6 to 0.9 standard deviations for 80% power, and some have almost no sample (about 10 NIFTY and 2 BANKNIFTY expiry-day sessions).
- It describes the same August to October chains as untouched, although they were used for the in-sample test behind this hypothesis, and it contains no trading rule.

Its simulation counts and its NSE circular citation are not reproducible from this repository and are not relied on. Its confirmed facts (lot sizes 65 and 30, stored open interest in share units, 35 and 38 qualifying mornings) are already recorded in the project notes.

## 10. Known limits (in addition to those in the 10-25 document)

- Chain history begins on 2026-08-04, so no historical holdout exists for any chain-based hypothesis; every such test waits on forward days.
- Each snapshot stores one expiry (weekly on some days, monthly on others), so the signal mixes expiries with different days to expiry. A split by expiry kind is reported descriptively and is not a gate.
- One broker's chain, one underlying, one regime. The Fyers login and collector must be healthy; any long gap lowers the usable-day count.
- This is a test of a market regularity, not a trading recommendation.
