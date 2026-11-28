"""Mechanical version of the user's FVG + order-block retest method.
Rules: docs/2026-11-16-user-zone-retest-preregistration.md (frozen before this ran)."""
import sys, numpy as np, pandas as pd
D = r"C:\Users\KULWIN~1\AppData\Local\Temp\claude\2ff6a452752c6472\c594cf46-b6af-45fb-bb19-9855fd1148cf\scratchpad\data"
COST_BPS = 4.0

def load(sym, tf):
    df = pd.read_csv(f"{D}/zr_{sym}_{tf}.csv")
    t = pd.to_datetime(df.open_time, utc=True).dt.tz_convert("Asia/Kolkata")
    df["day"] = t.dt.date.values
    df["mins"] = (t.dt.hour * 60 + t.dt.minute).values
    df.index = t
    return df

def run(df, tfm, supp=True, tp_pct=0.00145, fall_bars=None):
    fall = fall_bars if fall_bars is not None else 60 // tfm
    retest_win = 180 // tfm
    trades = []
    days = sorted(df.day.unique())
    prev_lo = prev_hi = None
    for d in days:
        g = df[df.day == d]
        if len(g) < (370 // tfm):
            continue
        o, h, l, c, m = g.open.values, g.high.values, g.low.values, g.close.values, g.mins.values
        n = len(g)
        cummin = np.minimum.accumulate(l); cummax = np.maximum.accumulate(h)
        busy = -1
        i = 2
        while i < n:
            end_i = m[i] + tfm                       # close time of bar i (minutes)
            if not (9 * 60 + 30 <= end_i <= 14 * 60 + 30):
                i += 1; continue
            setups = []
            if i - 2 - fall >= 0:
                # LONG
                if c[i-2] < o[i-2] and l[i] > h[i-2] and (l[i] - h[i-2]) >= 0.0002 * c[i] and c[i-2] < c[i-2-fall]:
                    near_day = (l[i-2] - cummin[i-2]) / c[i] <= 0.0015
                    near_prev = prev_lo is not None and abs(l[i-2] - prev_lo) / c[i] <= 0.0015
                    if (not supp) or near_day or near_prev:
                        setups.append(("L", l[i], l[i-2]))         # gap top, OB low
                # SHORT
                if c[i-2] > o[i-2] and h[i] < l[i-2] and (l[i-2] - h[i]) >= 0.0002 * c[i] and c[i-2] > c[i-2-fall]:
                    near_day = (cummax[i-2] - h[i-2]) / c[i] <= 0.0015
                    near_prev = prev_hi is not None and abs(h[i-2] - prev_hi) / c[i] <= 0.0015
                    if (not supp) or near_day or near_prev:
                        setups.append(("S", h[i], h[i-2]))         # gap bottom, OB high
            for side, gap_edge, ob_edge in setups:
                # find first retest within window
                j_hit = None
                for j in range(i + 1, min(i + 1 + retest_win, n)):
                    if m[j] > 15 * 60:               # no entries after 15:00 (bar start)
                        break
                    if side == "L":
                        if c[j-1] < ob_edge and j-1 > i: break
                        if l[j] <= gap_edge: j_hit = j; break
                    else:
                        if c[j-1] > ob_edge and j-1 > i: break
                        if h[j] >= gap_edge: j_hit = j; break
                if j_hit is None or j_hit <= busy:
                    continue
                j = j_hit
                if side == "L":
                    entry = gap_edge if o[j] > gap_edge else o[j]
                    stop = ob_edge * (1 - 0.0002); tp = entry * (1 + tp_pct)
                else:
                    entry = gap_edge if o[j] < gap_edge else o[j]
                    stop = ob_edge * (1 + 0.0002); tp = entry * (1 - tp_pct)
                exit_px = None; exit_k = None; why = None
                for k in range(j, n):
                    last = (m[k] + tfm >= 15 * 60 + 15)
                    if side == "L":
                        if k > j and o[k] <= stop: exit_px, why = o[k], "STOP_GAP"
                        elif l[k] <= stop: exit_px, why = stop, "STOP"
                        elif k > j and o[k] >= tp: exit_px, why = o[k], "TP_GAP"
                        elif k > j and h[k] >= tp: exit_px, why = tp, "TP"
                    else:
                        if k > j and o[k] >= stop: exit_px, why = o[k], "STOP_GAP"
                        elif h[k] >= stop: exit_px, why = stop, "STOP"
                        elif k > j and o[k] <= tp: exit_px, why = o[k], "TP_GAP"
                        elif k > j and l[k] <= tp: exit_px, why = tp, "TP"
                    if exit_px is not None:
                        exit_k = k; break
                    if last:
                        exit_px, why, exit_k = c[k], "TIME", k; break
                if exit_px is None:
                    exit_px, why, exit_k = c[n-1], "TIME", n-1
                gross = ((exit_px - entry) if side == "L" else (entry - exit_px)) / entry * 1e4
                trades.append(dict(day=d, side=side, entry_t=g.index[j], gross_bps=gross, net_bps=gross - COST_BPS,
                                   risk_bps=abs(entry - stop) / entry * 1e4, why=why, bars_held=exit_k - j))
                busy = exit_k
            i += 1
        prev_lo, prev_hi = l.min(), h.max()
    return pd.DataFrame(trades)

def clustered(x, days):
    x = np.asarray(x, float); n = len(x)
    if n < 3: return float("nan"), float("nan")
    m = x.mean()
    s = pd.Series(x - m).groupby(np.asarray(days)).sum()
    se = np.sqrt((s ** 2).sum()) / n
    return m, (m / se if se > 0 else float("nan"))

def summ(t, label):
    if t.empty:
        print(f"  {label:34s} n 0"); return
    m, tt = clustered(t.net_bps, t.day)
    wr = (t.net_bps > 0).mean() * 100
    print(f"  {label:34s} n{len(t):4d} sessions{t.day.nunique():4d} win{wr:5.1f}% gross{t.gross_bps.mean():7.2f} net{m:7.2f} bps (t {tt:5.2f}) avg risk {t.risk_bps.mean():5.1f} bps")

if __name__ == "__main__":
    tf = sys.argv[1]
    tfm = 5 if tf == "5m" else 15
    cut = pd.Timestamp("2026-07-01").date()
    allres = {}
    for variant, kw in (("P1", dict(supp=True)), ("V2 no-support", dict(supp=False)), ("V3 full 0.18% target", dict(supp=True, tp_pct=0.0018))):
        print(f"\n===== {tf}  {variant}")
        for sym in ("BANKNIFTY", "NIFTY50"):
            t = run(load(sym, tf), tfm, **kw); t["sym"] = sym; allres[(variant, sym)] = t
            if tf == "5m":
                summ(t[t.day < cut], f"{sym} dev (<=2026-06-30)")
                summ(t[t.day >= cut], f"{sym} holdout (>=2026-07-01)")
            else:
                for y in (2023, 2024, 2025, 2026):
                    summ(t[[d.year == y for d in t.day]], f"{sym} {y}")
            summ(t[t.side == "L"], f"{sym} longs (all)"); summ(t[t.side == "S"], f"{sym} shorts (all)")
        pooled = pd.concat([allres[(variant, s)] for s in ("BANKNIFTY", "NIFTY50")])
        if tf == "5m":
            summ(pooled[pooled.day < cut], "POOLED dev"); summ(pooled[pooled.day >= cut], "POOLED holdout")
        else:
            summ(pooled, "POOLED all years")
        print("  exit mix:", pooled.why.value_counts().to_dict() if not pooled.empty else {})
    pd.to_pickle(allres, rf"{D}\zr_res_{tf}.pkl")
