"""Paper-only tracker: gold Asia-session momentum (frozen rule, see
docs/2026-11-15-gold-asia-momentum-paper-preregistration.md).

Reads stored XAU_USD 15m candles, rebuilds the ledger from --start (default 2026-11-16) and writes it.
Idempotent: re-running just recomputes. Places NO orders, writes only the ledger CSV.

  python gold_asia_paper_tracker.py [--start 2026-11-16] [--out ledger.csv]
"""
import argparse, io, subprocess
import numpy as np, pandas as pd

RULE = dict(signal_bars=(0, 28), entry_bar=28, exit_bar=63, thr=1.0, vol_window=60, vol_min=30, cost=0.0002)

def fetch(since):
    sql = ("\\copy (select c.open_time, c.open, c.high, c.low, c.close from candles c "
           "join instruments i on i.id=c.instrument_id where i.symbol='XAU_USD' and c.timeframe='15m' "
           f"and c.is_complete and c.open_time >= '{since}' order by c.open_time) to stdout with csv header")
    out = subprocess.run(["docker", "exec", "-i", "ai-quant-lab-db-v2", "psql", "-U", "ai_quant_lab",
                          "-d", "ai_quant_lab", "-c", sql], capture_output=True, text=True, check=True).stdout
    df = pd.read_csv(io.StringIO(out))
    t = pd.to_datetime(df.open_time, utc=True)
    df["day"] = t.dt.date
    df["slot"] = t.dt.hour * 4 + t.dt.minute // 15
    return df

def build(df):
    rows = []
    for day, g in df.groupby("day"):
        g = g.set_index("slot")
        if len(g) < 80:          # holiday / thin session, same rule as the study
            if not (27 in g.index and 63 in g.index):
                continue
        settled = 63 in g.index   # 16:00 UTC bar really present; otherwise the day is still pending
        g = g.reindex(range(96)).ffill().bfill()
        rows.append(dict(day=pd.Timestamp(day), asia=g.close[27] / g.open[0] - 1,
                         entry=g.open[28], exit=g.close[63] if settled else np.nan))
    return pd.DataFrame(rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-11-16")
    ap.add_argument("--out", default="docs/2026-11-15-gold-asia-momentum-paper-ledger.csv")
    a = ap.parse_args()
    start = pd.Timestamp(a.start)
    d = build(fetch((start - pd.Timedelta(days=130)).date()))
    d["vol"] = d.asia.abs().rolling(RULE["vol_window"], min_periods=RULE["vol_min"]).mean().shift(1)
    d["direction"] = np.where(d.asia.abs() > RULE["thr"] * d.vol, np.sign(d.asia), 0).astype(int)
    d["gross"] = (d.exit / d.entry - 1) * d.direction   # NaN while the day is pending
    d["net"] = d.gross - RULE["cost"] * (d.direction != 0)
    # a day is settled only when the 16:00 UTC bar exists
    d = d[d.day >= start].copy()
    d["asia_bps"] = (d.asia * 1e4).round(1)
    d["gross_bps"] = (d.gross * 1e4).round(2)
    d["net_bps"] = (d.net * 1e4).round(2)
    out = d[["day", "asia_bps", "direction", "entry", "exit", "gross_bps", "net_bps"]]
    out.to_csv(a.out, index=False, date_format="%Y-%m-%d")
    tr = d[(d.direction != 0) & d.net.notna()]
    print(f"ledger {a.out}: {len(d)} days, {len(tr)} trades, net mean {tr.net_bps.mean() if len(tr) else 0:.2f} bps, "
          f"cum {d.net_bps.sum():.1f} bps")

if __name__ == "__main__":
    main()
