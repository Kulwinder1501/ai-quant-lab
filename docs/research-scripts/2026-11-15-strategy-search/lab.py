"""Strategy search harness. Develop on early data, test ONCE on a locked later holdout.
Pre-committed before any run:
  costs (round trip, bps of price): NIFTY50/BANKNIFTY 4, XAU_USD 2
  dev/holdout cut: NIFTY50,BANKNIFTY 15m -> holdout from 2025-01-01 ; XAU_USD -> holdout from 2024-01-01
  selection on dev only: n_trades>=120, net Sharpe>=0.8, t>=2.5
"""
import numpy as np, pandas as pd, itertools, sys, json
D = r"C:\Users\KULWIN~1\AppData\Local\Temp\claude\2ff6a452752c6472\c594cf46-b6af-45fb-bb19-9855fd1148cf\scratchpad\data"

def load(sym, tf, tz):
    df = pd.read_csv(f"{D}/{sym}_{tf}.csv")
    t = pd.to_datetime(df.open_time, utc=True).dt.tz_convert(tz)
    df.index = t
    return df[["open", "high", "low", "close", "volume"]].astype(float)

def to_days(df, nb, slot_fn, min_bars):
    """-> dict of arrays (days, nb), index = session dates"""
    d = df.copy()
    d["day"] = d.index.date
    d["slot"] = slot_fn(d.index)
    d = d[(d.slot >= 0) & (d.slot < nb)]
    out = {}
    days = sorted(d.day.unique())
    cnt = d.groupby("day").size()
    days = [x for x in days if cnt[x] >= min_bars]
    d = d[d.day.isin(days)]
    for k in ["open", "high", "low", "close"]:
        p = d.pivot_table(index="day", columns="slot", values=k, aggfunc="last").reindex(columns=range(nb))
        out[k] = p.values
    out["days"] = pd.DatetimeIndex(p.index)
    return out

def nse_slot(ix):
    return (ix.hour * 60 + ix.minute - (9 * 60 + 15)) // 15

def utc_slot(ix):
    ix = ix.tz_convert("UTC")
    return ix.hour * 4 + ix.minute // 15

def fill(a):
    """forward-fill NaN along bars so missing bars don't break"""
    a = pd.DataFrame(a).ffill(axis=1).bfill(axis=1).values
    return a

def stats(r, ann=252):
    r = np.asarray(r)
    n_tr = int((r != 0).sum())
    if r.std() == 0 or len(r) < 5:
        return dict(n=n_tr, sharpe=0, t=0, mean_bps=0, tot=0)
    sh = r.mean() / r.std() * np.sqrt(ann)
    t = r.mean() / (r.std() / np.sqrt(len(r)))
    return dict(n=n_tr, sharpe=round(sh, 2), t=round(t, 2), mean_bps=round(r.mean() * 1e4, 2), tot=round(r.sum() * 100, 1))

# ---------- strategy families: return daily net return arrays ----------
def fam_gap(X, g, e, sign, thr, cost, nb):
    O, C = X["open"], X["close"]
    prevc = np.r_[np.nan, C[:-1, -1]]
    sig = O[:, 0] / prevc - 1
    vol = pd.Series(sig).abs().rolling(60, min_periods=30).mean().shift(1).values
    take = np.abs(sig) > thr * vol
    direction = np.sign(sig) * sign * take
    ret = (C[:, e - 1] / O[:, g] - 1) * direction - cost * (direction != 0)
    return np.nan_to_num(ret)

def fam_window(X, a, b, e, sign, thr, cost, nb):
    """signal = ret over bars [a,b), trade open[b]->close[e-1]"""
    O, C = X["open"], X["close"]
    n = len(O)
    if True:
        sig = C[:, b - 1] / O[:, a] - 1
    # trailing vol of signal (shifted) for threshold
    s = pd.Series(sig)
    vol = s.abs().rolling(60, min_periods=30).mean().shift(1).values
    take = np.abs(sig) > thr * vol
    direction = np.sign(sig) * sign * take
    ret = (C[:, e - 1] / O[:, b] - 1) * direction - cost * (direction != 0)
    return np.nan_to_num(ret)

def fam_orb(X, r, e, stop_mult, cost, nb, sign=1):
    """opening range of first r bars; first close beyond -> enter next open; exit close[e-1]; stop at opposite side*stop_mult of range width"""
    O, H, L, C = X["open"], X["high"], X["low"], X["close"]
    n = len(O)
    ret = np.zeros(n)
    for i in range(n):
        hi = np.nanmax(H[i, :r]); lo = np.nanmin(L[i, :r])
        w = hi - lo
        if not np.isfinite(w) or w <= 0:
            continue
        pos = 0; ent = 0
        for j in range(r, e):
            if pos == 0:
                if C[i, j] > hi: pos = 1 * sign
                elif C[i, j] < lo: pos = -1 * sign
                if pos != 0:
                    if j + 1 >= e: pos = 0; break
                    ent = O[i, j + 1]
                    start = j + 1
                    # stop: stop_mult*w from entry against position (sign-adjusted by direction)
                    stop = ent - pos * stop_mult * w
                    exitp = C[i, e - 1]
                    for k in range(start, e):
                        if (pos == 1 and L[i, k] <= stop) or (pos == -1 and H[i, k] >= stop):
                            exitp = stop; break
                    ret[i] = pos * (exitp / ent - 1) - cost
                    break
    return ret

def fam_vwapfade(X, z, e, cost, nb, start=4, sign=-1):
    """intraday mean reversion: at bar `start`, if close deviates from running mean of closes by > z * trailing day-range%, fade; exit close[e-1]"""
    O, H, L, C = X["open"], X["high"], X["low"], X["close"]
    n = len(O)
    typ = (H + L + C) / 3
    run = np.cumsum(typ, axis=1) / np.arange(1, nb + 1)
    dev = C[:, start] / run[:, start] - 1
    rng = pd.Series((np.nanmax(H, 1) - np.nanmin(L, 1)) / C[:, 0]).rolling(30, min_periods=15).mean().shift(1).values
    take = np.abs(dev) > z * rng
    direction = np.sign(dev) * sign * take
    ret = (C[:, e - 1] / O[:, start + 1] - 1) * direction - cost * (direction != 0)
    return np.nan_to_num(ret)

def split(days, r, cut):
    m = days >= pd.Timestamp(cut)
    return r[~m], r[m]

def search(X, nb, cost, cut, label, wins):
    days = X["days"]
    res = []
    # window family
    for (a, b, e) in wins:
        for sign in (1, -1):
            for thr in (0.0, 0.5, 1.0):
                r = fam_window(X, a, b, e, sign, thr, cost, nb)
                dv, ho = split(days, r, cut)
                res.append(dict(fam="win", p=(a, b, e, sign, thr), dev=stats(dv), ho=stats(ho), r=r))
    # gap family: overnight gap known at the open; enter at open of bar g (g>=1 so the gap bar is observed), exit close[e-1]
    for g in (1, 2, 4):
        for e in (nb // 2, nb):
            for sign in (1, -1):
                for thr in (0.5, 1.0, 1.5):
                    r = fam_gap(X, g, e, sign, thr, cost, nb)
                    dv, ho = split(days, r, cut)
                    res.append(dict(fam="gap", p=(g, e, sign, thr), dev=stats(dv), ho=stats(ho), r=r))
    # ORB
    for rr in (2, 4, 6):
        for e in (nb // 2 + 4, nb):
            for sm in (0.5, 1.0, 2.0):
                for sign in (1, -1):
                    r = fam_orb(X, rr, e, sm, cost, nb, sign)
                    dv, ho = split(days, r, cut)
                    res.append(dict(fam="orb", p=(rr, e, sm, sign), dev=stats(dv), ho=stats(ho), r=r))
    # vwap fade
    for z in (0.2, 0.35, 0.5):
        for st in (3, 6, 10):
            for e in (nb - 1, nb):
                for sign in (-1, 1):
                    r = fam_vwapfade(X, z, e, cost, nb, st, sign)
                    dv, ho = split(days, r, cut)
                    res.append(dict(fam="vwap", p=(z, st, e, sign), dev=stats(dv), ho=stats(ho), r=r))
    return res

def report(res, label, K=8):
    ok = [x for x in res if x["dev"]["n"] >= 120 and x["dev"]["sharpe"] >= 0.8 and x["dev"]["t"] >= 2.5]
    print(f"== {label}: trials {len(res)}, passed dev gate {len(ok)}")
    ok.sort(key=lambda x: -x["dev"]["sharpe"])
    for x in ok[:K]:
        print(x["fam"], x["p"], "DEV", x["dev"], "HOLDOUT", x["ho"])
    return ok

if __name__ == "__main__":
    pass
