"""OI-wall reaction test, written to docs/2026-11-27-oi-wall-reaction-test-preregistration.md. Run once; no parameter is tuned.

Inputs (CSV exports from the database, point in time as the daily levels sheet reads them):
  oi_walls.csv  sym,d,e,t,strike_price,option_type,oi   last option-chain observation before 08:50 IST on session date d,
                                                      no older than 5 days, nearest expiry >= d (the sheet's oiBeforeOpen)
  bars15.csv    sym,open_time,open,high,low,close      15-minute index bars
  d1.csv        sym,d,close                            daily closes
Usage: python 2026-11-27-oi-wall-reaction.py <data dir> [last session date, default 2026-11-26]

Touch, outcome and placebo logic mirror apps/api/src/modules/daily-levels/domain/reaction-study.ts (touch band 0.05%, move 0.25%,
8 bars, placebo offsets -0.50/-0.35/+0.35/+0.50%, exclusion 0.15% of the real level, first-passage outcome, both-in-one-bar is
UNRESOLVED). Bootstrap: 5,000 draws, seed 20261127, same mulberry32 and percentile indices as the TypeScript. The bootstrap unit is the
calendar date (both instruments of a day are one cluster), which is the conservative reading of "sessions".
"""
import sys
import numpy as np
import pandas as pd

D = sys.argv[1]
LAST = sys.argv[2] if len(sys.argv) > 2 else "2026-11-26"
TOUCH, MOVE, WINDOW = 0.0005, 0.0025, 8
OFFSETS = [-0.005, -0.0035, 0.0035, 0.005]
EXCL = 0.0015
DRAWS, SEED = 5000, 20261127
ROUND_STEP = {"NIFTY50": 100, "BANKNIFTY": 500}

oi = pd.read_csv(f"{D}/oi_walls.csv")
bars = pd.read_csv(f"{D}/bars15.csv")
d1 = pd.read_csv(f"{D}/d1.csv")
t = pd.to_datetime(bars.open_time, utc=True).dt.tz_convert("Asia/Kolkata")
bars["d"] = t.dt.date.astype(str)
d1["d"] = d1["d"].astype(str)


def evaluate(b, prev_close, price):
    """First touch of one line in the session and its outcome; None when never touched."""
    lo, hi, cl = b.low.values, b.high.values, b.close.values
    idx = next((i for i in range(len(b)) if lo[i] <= price * (1 + TOUCH) and hi[i] >= price * (1 - TOUCH)), None)
    if idx is None:
        return None
    before = prev_close if idx == 0 else cl[idx - 1]
    side = "RES" if before < price else "SUP"
    away = price * MOVE
    bounce = price - away if side == "RES" else price + away
    brk = price + away if side == "RES" else price - away
    out = "UNRESOLVED"
    for j in range(idx + 1, min(len(b) - 1, idx + WINDOW) + 1):
        bounced = lo[j] <= bounce if side == "RES" else hi[j] >= bounce
        broke = hi[j] >= brk if side == "RES" else lo[j] <= brk
        if bounced and broke:
            break
        if bounced:
            out = "BOUNCE"; break
        if broke:
            out = "BREAK"; break
    return out


rows = []          # one row per real wall touched or placebo touched with outcome
skipped = {"short_session": 0, "no_oi": 0, "no_prev_close": 0}
sessions_used = {}
for sym in ("NIFTY50", "BANKNIFTY"):
    dd = d1[d1.sym == sym]
    for d in sorted(oi[oi.sym == sym].d.unique()):
        if d > LAST:
            continue
        g = bars[(bars.sym == sym) & (bars.d == d)].reset_index(drop=True)
        if len(g) < 20:
            skipped["short_session"] += 1
            continue
        prev = dd[dd.d < d]
        if prev.empty:
            skipped["no_prev_close"] += 1
            continue
        ref = float(prev.close.iloc[-1])
        s = oi[(oi.sym == sym) & (oi.d == d)]
        piv = s.pivot_table(index="strike_price", columns="option_type", values="oi", aggfunc="first").fillna(0)
        walls = []
        for kind, col, cand in (("CALL", "CE", piv[piv.index > ref]), ("PUT", "PE", piv[piv.index < ref])):
            if len(cand) == 0 or cand[col].max() <= 0:
                continue
            top = cand[col].max()
            tied = cand[cand[col] == top].index
            strike = min(tied, key=lambda k: abs(k - ref))
            walls.append((kind, float(strike)))
        if not walls:
            skipped["no_oi"] += 1
            continue
        sessions_used[(sym, d)] = len(walls)
        step = ROUND_STEP[sym]
        wall_prices = [w for _, w in walls]
        for kind, w in walls:
            out = evaluate(g, ref, w)
            on_round = abs(w - round(w / step) * step) <= 0.0010 * w
            if out is not None:
                rows.append(dict(sym=sym, d=d, kind="REAL", wall=kind, outcome=out, on_round=on_round))
            for off in OFFSETS:
                price = w * (1 + off)
                if any(abs(price - o) <= o * EXCL for o in wall_prices):
                    continue
                out = evaluate(g, ref, price)
                if out is not None:
                    rows.append(dict(sym=sym, d=d, kind="PLACEBO", wall=kind, outcome=out, on_round=on_round))
R = pd.DataFrame(rows)


def mulberry32(seed):
    state = [seed & 0xFFFFFFFF]

    def nxt():
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        x = state[0]
        x = ((x ^ (x >> 15)) * (x | 1)) & 0xFFFFFFFF
        x ^= (x + (((x ^ (x >> 7)) * (x | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((x ^ (x >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt


def counts_by_day(df, a_mask, b_mask, days):
    """Per calendar date: (A bounce, A break, B bounce, B break) among resolved touches."""
    res = df[df.outcome != "UNRESOLVED"]
    out = {}
    for d in days:
        x = res[res.d == d]
        a = x[a_mask(x)]; b = x[b_mask(x)]
        out[d] = (int((a.outcome == "BOUNCE").sum()), int((a.outcome == "BREAK").sum()),
                  int((b.outcome == "BOUNCE").sum()), int((b.outcome == "BREAK").sum()))
    return out


def summarise(label, df, a_mask, b_mask, all_days):
    per = counts_by_day(df, a_mask, b_mask, all_days)
    arr = np.array([per[d] for d in all_days], dtype=float)

    def diff(m):
        s = m.sum(axis=0)
        a = s[0] / (s[0] + s[1]) if s[0] + s[1] > 0 else None
        b = s[2] / (s[2] + s[3]) if s[2] + s[3] > 0 else None
        return a, b, (None if a is None or b is None else a - b)
    a, b, dif = diff(arr)
    lo = hi = None
    if dif is not None and len(all_days) > 1:
        rnd = mulberry32(SEED); draws = []
        for _ in range(DRAWS):
            pick = [int(rnd() * len(all_days)) for _ in all_days]
            r = diff(arr[pick])[2]
            if r is not None:
                draws.append(r)
        draws.sort()
        lo = draws[int(np.floor(0.025 * (len(draws) - 1)))]
        hi = draws[int(np.ceil(0.975 * (len(draws) - 1)))]
    n_a = int(arr[:, 0].sum() + arr[:, 1].sum()); n_b = int(arr[:, 2].sum() + arr[:, 3].sum())
    f = lambda v: "n/a" if v is None else f"{v * 100:+.1f}"
    g = lambda v: "n/a" if v is None else f"{v * 100:.1f}%"
    print(f"{label:46s} A {g(a)} (n {n_a:3d})  B {g(b)} (n {n_b:3d})  diff {f(dif)} pts  95% [{f(lo)}, {f(hi)}]")
    return dict(a=a, b=b, diff=dif, lo=lo, hi=hi, n_a=n_a, n_b=n_b)


all_days = sorted({d for (_, d) in sessions_used})
print(f"Window 2026-08-05..{LAST}; instrument-sessions used {len(sessions_used)} "
      f"(NIFTY50 {sum(1 for k in sessions_used if k[0]=='NIFTY50')}, BANKNIFTY {sum(1 for k in sessions_used if k[0]=='BANKNIFTY')}); "
      f"calendar dates {len(all_days)}; skipped {skipped}")
real = R[R.kind == "REAL"]; plc = R[R.kind == "PLACEBO"]
print(f"Real wall touches {len(real)} (resolved {int((real.outcome!='UNRESOLVED').sum())}); placebo touches {len(plc)} "
      f"(resolved {int((plc.outcome!='UNRESOLVED').sum())}); outcomes real: {real.outcome.value_counts().to_dict()}")
print("\nPRIMARY: OI walls (A) vs pooled placebo (B), both instruments")
prim = summarise("OI_WALL real vs placebo, pooled", R, lambda x: x.kind == "REAL", lambda x: x.kind == "PLACEBO", all_days)
ok = prim["lo"] is not None and prim["lo"] > 0 and prim["diff"] >= 0.15 and prim["n_a"] >= 30
print("\nDECISION (frozen rule: lower bound > 0 AND diff >= +15 pts AND >= 30 resolved real touches):",
      "OI WALLS BOUNCE MORE THAN PLACEBO" if ok else
      ("NEGATIVE interval (descriptive only)" if prim["hi"] is not None and prim["hi"] < 0 else "NO DEMONSTRATED DIFFERENCE (underpowered, see section 6)"))
print("\nDESCRIPTIVE (not part of the decision)")
for sym in ("NIFTY50", "BANKNIFTY"):
    summarise(f"{sym}: real vs placebo", R[R.sym == sym], lambda x: x.kind == "REAL", lambda x: x.kind == "PLACEBO", all_days)
for kind in ("CALL", "PUT"):
    summarise(f"{kind} walls: real vs placebo", R[R.wall == kind], lambda x: x.kind == "REAL", lambda x: x.kind == "PLACEBO", all_days)
summarise("on a round strike (A) vs not (B), real only", R[R.kind == "REAL"], lambda x: x.on_round, lambda x: ~x.on_round, all_days)
