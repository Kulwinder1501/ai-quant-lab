# OI-wall reaction test (pre-registration, frozen 2026-11-27 before any outcome was computed)

Status: written before the test was run. Every parameter below is fixed now and is not tuned afterwards. A different definition would be a new protocol.

## 1. Question

Do the strikes with the largest open interest (the "OI walls") act as stronger walls than arbitrary lines: when price first reaches one during a session, does it bounce more often than it does at placebo lines?

Why this and not something larger: the earlier levels study (`docs/2026-11-02-daily-levels-reaction-study-results.md`, 945 sessions per index) found that no price-based family bounced more than placebo lines, and confluence 2+ bounced *less* than confluence 1 on BANKNIFTY (-3.5 points, interval -6.8 to -0.1). It could not include OI walls, because stored option-chain open interest starts 2026-08-04. This test is the OI-wall row that study left out.

Not tested here: "intraday OI change as a directional signal" (idea B in the pasted proposal). That needs its own protocol and cannot be validated on about 76 sessions.

## 2. Data

- **Bars:** 15-minute bars of NIFTY50 and BANKNIFTY, regular session 09:15-15:30 IST, from 2026-08-05 to the last complete session before the run (stated in the result). A session with fewer than 20 of 25 bars is skipped and counted.
- **OI, point in time:** for each session date, the last stored option-chain observation before 08:50 IST on that date, no older than 5 days, for the nearest listed expiry on or after the session date. This is exactly how the daily levels sheet picks its OI (`oiBeforeOpen`). A session with no such observation is skipped and counted. Nothing observed on or after the session date is used.
- **Reference price:** the last completed daily close before the session date.

## 3. Lines

- **Real lines (OI walls), at most two per instrument per session:** the strike with the highest call open interest above the reference price (resistance wall) and the strike with the highest put open interest below it (support wall). Ties go to the strike nearer the reference price. A side with no open interest gives no wall. (Same rule as `oiWallLevels`.)
- **Placebo lines:** for every wall, four lines at offsets of -0.50%, -0.35%, +0.35% and +0.50% of the wall price. A placebo line is dropped if it falls within 0.15% of any OI wall of that session. (This differs from the earlier study, where the exclusion was against every level family on the sheet; here only walls are in the real set, so the exclusion is against walls.)

## 4. Touch and outcome (identical to the earlier protocol)

- **Touch:** the first bar of the session whose low-high range comes within 0.05% of the line. A line is touched at most once per session.
- **Side:** set by the previous bar's close (the first bar uses the previous session's last close): below the line is a resistance test, above it a support test.
- **Outcome**, from the bars after the touch bar, first passage: BOUNCE if price moves 0.25% away from the line on the rejection side before it moves 0.25% through it; BREAK the other way; UNRESOLVED if neither happens within 8 bars or by the session end, or both happen inside one bar.

## 5. Statistic and decision (frozen)

- **Primary statistic:** BOUNCE share among resolved touches, OI-wall lines against the pooled placebo lines, both instruments pooled. The difference (real minus placebo) gets a session-clustered bootstrap 95% interval (resample sessions with replacement, 5,000 draws, seed 20261127).
- **Read as "OI walls bounce more than placebo" only if all three hold:** the interval's lower bound is above zero; the point estimate is at least +15 points; and there are at least 30 resolved real touches.
- **If the interval contains zero:** the result is "no demonstrated difference". Because of section 6 it also does not rule out an effect smaller than about 18 points.
- **If the interval excludes zero on the negative side:** reported as a descriptive finding in the opposite direction; it changes nothing.
- **Descriptive only, not part of the decision:** each instrument separately; call walls against put walls; walls that coincide (within 0.10%) with a round-number line against walls that do not.

## 6. Power, stated before any outcome (counts of touches only)

From stored data, counting which lines are touched and not what happens after: 147 instrument-sessions with a usable OI snapshot (NIFTY50 70, BANKNIFTY 77); 294 walls; 63 real walls touched (NIFTY50 24, BANKNIFTY 39) and about 254 placebo touches. If about 60% of touches resolve, that is about 37 resolved real touches against about 152 placebo, which gives a 95% interval about 18 points wide on either side. So this test can show only a large effect (roughly 20 points or more above placebo). A null result is "underpowered", not "no effect".

## 7. What the result does

Nothing in trading. A pass at the section 5 threshold would justify only a pre-registered *forward* test on new sessions, not a strategy. A null closes the OI-wall bounce idea for now; it is revisited only if the forward OI history grows enough to double the touches.

## 8. Known limits

- 15-minute bars: a touch and a reversal inside one bar are not seen. The 0.05% band and 0.25% move are not optimised.
- The wall is the highest absolute open interest, not OI change, and open interest does not say who is long or short.
- NIFTY50 uses the nearest weekly expiry, so on expiry days the walls come from contracts that expire that day.
- One regime only (August to November 2026). OI walls usually sit on round strikes, so they overlap the round-number family, whose earlier result was +0.5 points (-7.6 to +8.7).
- The script is written to this document, and is committed with the result.

## Result (run once, 2026-11-27, script `docs/research-scripts/2026-11-27-oi-wall-reaction.py`)

Window 2026-08-05 to 2026-11-26: 147 instrument-sessions used (NIFTY50 70, BANKNIFTY 77, 77 calendar dates), 2 short sessions skipped, none without OI. Real wall touches 63 (53 resolved: 29 bounce, 24 break, 10 unresolved); placebo touches 254 (204 resolved).

**Primary: NO DEMONSTRATED DIFFERENCE.** OI walls bounced 54.7% (n 53) against 54.9% for placebo lines (n 204): difference -0.2 points, 95% interval [-15.5, +14.9]. The frozen rule (lower bound above 0, at least +15 points, at least 30 resolved real touches) was not met. Consistent with section 6, the interval is about 15 points either side, so this does not rule out an effect smaller than that.

Descriptive, not part of the decision (bootstrap unit: calendar date):
- NIFTY50 50.0% (n 18) against 52.9%: -2.9 [-30.0, +25.5]; BANKNIFTY 57.1% (n 35) against 55.9%: +1.3 [-18.5, +19.9].
- Call walls (resistance above) 76.9% (n 26) against placebo 44.6%: +32.4 [+14.4, +49.6]; put walls (support below) 33.3% (n 27) against 63.4%: -30.1 [-49.5, -10.4]. Two intervals exclude zero, with mirror-image signs that cancel in the pooled result. Resistance walls held and support walls broke, on 26 and 27 touches in one three-month regime: this is the pattern a market drifting one way produces, it was one of four non-primary comparisons, and it is not read as a finding.
- The round-strike split is empty: every wall coincided with a round-number level (A n 53, B n 0). OI walls here are round strikes, so they add no separate information beyond the round-number family, whose earlier result was +0.5 points (-7.6 to +8.7) over 945 sessions.

Reading: no evidence that OI walls bounce more than arbitrary lines. The OI-wall bounce idea is closed for now; per section 7 it is revisited only if the forward OI history roughly doubles the touches. Intraday OI change as a direction signal (idea B) was not tested.
