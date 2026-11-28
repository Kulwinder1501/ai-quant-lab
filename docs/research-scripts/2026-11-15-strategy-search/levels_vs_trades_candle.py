import numpy as np, pandas as pd
from zone_retest import load, D
S=pd.read_pickle(f"{D}/kul_sheets.pkl")
T=pd.read_csv(f"{D}/kul_trades_candle.csv"); T["o"]=pd.to_datetime(T.opened_ist,format="ISO8601"); T["ue"]=T.e_close
dfs={s:load(s,"5m") for s in ("BANKNIFTY","NIFTY50")}
def zones(d,u):
    z=S[(d,u)]["sheet"]["zones"]
    return [(x["low"],x["high"],x["centre"],"+".join(x["families"]),x["confluence"]) for x in z]
def nearest(price,zs,side):
    """side 'below' = nearest zone at/below price (support); 'above' = nearest at/above (resistance). distance in bps of price; 0 if price inside the band"""
    best=None
    for lo,hi,c,fam,conf in zs:
        if lo<=price<=hi: dist=0.0
        elif side=="below" and hi<price: dist=(price-hi)/price*1e4
        elif side=="above" and lo>price: dist=(lo-price)/price*1e4
        else: continue
        if best is None or dist<best[0]: best=(dist,fam,conf,c)
    return best
rows=[]
for _,r in T.iterrows():
    d=str(r.o.date()); zs=zones(d,r.und); side="below" if r.ot=="CE" else "above"
    b=nearest(r.ue,zs,side)
    rows.append(dict(day=d,t=r.o.strftime("%H:%M"),und=r.und,ot=r.ot,pnl=round(r.pnl),dist_bps=None if b is None else round(b[0],1),dist_pts=None if b is None else round(b[0]/1e4*r.ue),family=None if b is None else b[1],conf=None if b is None else b[2]))
R=pd.DataFrame(rows); print(R.to_string(index=False))
print("\nmedian distance to the nearest level on the trade's protective side (support for CE, resistance for PE): %.1f bps (~%.0f points); within 10 bps: %d/22, within 20 bps: %d/22"%(R.dist_bps.median(),R.dist_pts.median(),(R.dist_bps<=10).sum(),(R.dist_bps<=20).sum()))
# permutation benchmark: random bar in the same session, same instrument & side
rng=np.random.default_rng(11)
print("(entry price = 1-minute candle close at the entry minute, not the stored snapshot)")
def rand_dist(d,u,side):
    g=dfs[u][dfs[u].day==pd.Timestamp(d).date()]
    ok=g[(g.mins>=570)&(g.mins<=900)]
    p=ok.close.values[rng.integers(len(ok))]
    b=nearest(p,zones(d,u),side); return np.nan if b is None else b[0]
obs=R.dist_bps.values
draws=[]
for _ in range(5000):
    vals=[rand_dist(r.day,r.und,"below" if r.ot=="CE" else "above") for _,r in R.iterrows()]
    draws.append(np.nanmedian(vals))
draws=np.array(draws)
print("random times, same days/instruments/sides: median-of-medians %.1f bps (5th pct %.1f, 95th %.1f); the user's median %.1f; share of random draws with a median at or below the user's: %.1f%%"%(np.median(draws),np.percentile(draws,5),np.percentile(draws,95),np.nanmedian(obs),(draws<=np.nanmedian(obs)).mean()*100))
# share within 10 bps
d10=[]
for _ in range(5000):
    vals=np.array([rand_dist(r.day,r.und,"below" if r.ot=="CE" else "above") for _,r in R.iterrows()])
    d10.append(np.nansum(vals<=10))
d10=np.array(d10); print("within 10 bps: user %d/22; random draws mean %.1f, share of draws with >= %d: %.1f%%"%((obs<=10).sum(),d10.mean(),(obs<=10).sum(),(d10>=(obs<=10).sum()).mean()*100))
print("\nP&L by whether entry was within 10 bps of a level on the protective side:")
R["near"]=R.dist_bps<=10; print(R.groupby("near").agg(n=("pnl","size"),total=("pnl","sum"),avg=("pnl","mean")).round(0))
print("\nfamilies at entry (nearest protective level):"); print(R.family.value_counts().to_string())
R.to_pickle(f"{D}/kul_levels_R.pkl")
