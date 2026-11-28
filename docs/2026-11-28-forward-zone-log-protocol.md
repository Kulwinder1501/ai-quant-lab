# Forward zone log (protocol frozen 2026-11-28, before any zone is logged)

Purpose: test the method you actually trade (zone choice and exits), which the mechanical tests could not. The mechanical FVG+order-block retest was about 0 gross (`docs/2026-11-16-user-zone-retest-preregistration.md`); your 22 trades showed about +11-13 bps of timing edge (t about 2). The open question is whether your zone *selection* carries the edge. This log collects the zones going forward, so that is measured on new data and not argued from memory.

## 1. What to log

Every zone you mark as tradeable, **whether or not you trade it**. Skipped zones matter as much as taken ones: logging only the trades you took would measure your luck after selection, not your selection.

Log it **before price has retested the zone**. The time is stamped by the clock when you tell me, not by you, so it cannot be moved. A zone you tell me about after the retest or after the move is recorded with `logged_late = yes` and is excluded from the primary result (it is kept for reading only).

One line in chat is enough:

> `BANKNIFTY SHORT 5m OB+FVG 62015-62084, stop 62150, target 61900, reason: yesterday FVG + software level 62058`

I add the row to `docs/2026-11-28-forward-zone-log.csv`. Say `taken` or `skipped` when you know. If you took the trade, give your real entry, exit and P&L at the end of the day.

## 2. Fields

You give: `instrument`, `direction`, `timeframe`, `zone_type` (OB+FVG, FVG, OB, other), `zone_low`, `zone_high`, `stop`, `target`, `reason` (free text: levels, FRVP, trend, whatever you used), `traded` (yes, no, unknown), and later `actual_entry`, `actual_exit`, `actual_pnl_points`.

I fill: `id`, `logged_at_ist`, `logged_late`, and after the session the mechanical result: `tapped_at`, `mech_entry`, `mech_exit`, `mech_exit_reason`, `mech_points`, `mech_r`.

## 3. How each zone is scored (frozen)

Data: stored 1-minute candles of the instrument. A zone is scored from the minute after `logged_at_ist` to 15:15 IST the same session; nothing carries to the next day.

- **Entry:** the first minute whose range touches the zone's near edge (zone high for a long, zone low for a short). Fill at that edge, or at the open if the minute opens beyond it. If never touched by 15:15: `NOT_TAPPED` (counted and reported, not scored).
- **Stop:** your stop price. **Target:** your target price.
- **Booking rule:** your habit is to book at 80% of the way to the target, so the exit is the first of: the stop, the 80% level, or 15:15 close. If the minute that reaches the 80% level also touches the stop, the stop is taken.
- **Costs:** 4 bps round trip of the entry price. Results are shown gross and net.
- **Entry minute:** checked for the stop but not for the target, because the order inside the minute is unknown.
- **Points and R:** points are exit minus entry in the trade's direction; R is points divided by the distance from entry to stop.
- **Details fixed while the log is still empty (2026-11-28):** the first scored minute is the first one that opens after `logged_at_ist`; a minute that *opens* beyond the stop or beyond the 80% level exits at its open; the session ends at the close of the 15:14 minute (15:15); a zone whose stop is on the wrong side of the entry, or whose target is behind it, is `INVALID` and not scored.
- **Script:** `docs/research-scripts/zone_log_score.py` (`selftest`, `score <log.csv>`, `summary <log.csv>`). `score` fills the result columns after each session closes and writes the shifted-copy results next to the log; `summary` prints "NOT YET JUDGED" until 30 tapped zones from 20 sessions exist.

## 4. The control (frozen)

Each zone is also scored with the same rule on four **placebo zones**: the same zone, stop and target shifted by -200, -100, +100 and +200 points, logged at the same time. This answers "does your choice of *where* beat an arbitrary nearby place", with the same market, time and exit rule.

## 5. When it is judged, and how

Judged once, when there are at least **30 tapped zones from at least 20 sessions**, for BANKNIFTY and NIFTY50 pooled. Statistic: mean net R per tapped zone, your zones minus the pooled placebo zones, with a bootstrap 95% interval that resamples whole dates (5,000 draws, seed 20261128).

- **Reads as "the zone choice adds something"** only if the interval's lower bound is above 0 and there are at least 30 tapped zones.
- **Otherwise:** "no demonstrated difference". With 30 zones the interval will be wide, so a null means "cannot tell yet" and the log keeps running to 60.
- Reported alongside, not part of the decision: NOT_TAPPED share, results by zone type, taken against skipped zones, and your actual P&L against the mechanical P&L for the same zone (which isolates your discretionary exits and entries).

## 6. What it does not cover

- **No option prices:** points are measured on the index, so spread, theta and option fills are not in it.
- **Your live judgement during the trade:** your own re-entries, trailing, and adding are outside the frozen booking rule. They show up only in the `actual_*` columns.
- **Slow collection:** the log needs about 1-2 zones a day, so 30 tapped zones takes roughly 6-10 weeks.
- **Regime:** it records the market of those weeks, and a result in one regime is not read as permanent.
