import numpy as np, pandas as pd
from zone_retest import load, D
FALL=12; WIN=36
def setups_at(o,h,l,c,m,j,side,cummin,cummax):
    """active setups (formed in the previous WIN bars, not invalidated) of this side that bar j taps. Returns list of dicts."""
    out=[]
    for i in range(max(14,j-WIN), j):
        end_i=m[i]+5
        if not (570<=end_i<=870): continue          # formed 09:30-14:30 (bar close)
        if side=="L":
            if not (c[i-2]<o[i-2] and l[i]>h[i-2] and (l[i]-h[i-2])>=0.0002*c[i] and c[i-2]<c[i-2-FALL]): continue
            gap_top, ob=l[i], l[i-2]
            if np.any(c[i+1:j]<ob): continue                     # invalidated before bar j
            tap = (l[j] <= gap_top*1.0005) and (l[j] >= ob*0.9998) and j>i
            supp = (l[i-2]-cummin[i-2])/c[i] <= 0.0015
        else:
            if not (c[i-2]>o[i-2] and h[i]<l[i-2] and (l[i-2]-h[i])>=0.0002*c[i] and c[i-2]>c[i-2-FALL]): continue
            gap_bot, ob=h[i], h[i-2]
            if np.any(c[i+1:j]>ob): continue
            tap = (h[j] >= gap_bot*0.9995) and (h[j] <= ob*1.0002) and j>i
            supp = (cummax[i-2]-h[i-2])/c[i] <= 0.0015
        if tap: out.append(dict(i=i,supp=supp))
    return out
dfs={s:load(s,"5m") for s in ("BANKNIFTY","NIFTY50")}
# ---- user's trades
T=pd.read_csv(f"{D}/kul_trades.csv")
T["opened_ist"]=pd.to_datetime(T.opened_ist, format="ISO8601"); T["closed_ist"]=pd.to_datetime(T.closed_ist, format="ISO8601")
print("== each of the user's 22 entries: did a 5m OB+FVG of the right side exist and get tapped on the entry bar?")
rows=[]
for _,r in T.iterrows():
    df=dfs[r.und]; d=r.opened_ist.date(); g=df[df.day==d]
    o,h,l,c,m=g.open.values,g.high.values,g.low.values,g.close.values,g.mins.values
    mins=r.opened_ist.hour*60+r.opened_ist.minute; j=int(np.searchsorted(m,mins//5*5,side="right")-1)
    side="L" if r.ot=="CE" else "S"
    sc=setups_at(o,h,l,c,m,j,side,np.minimum.accumulate(l),np.maximum.accumulate(h))
    sign=1 if side=="L" else -1
    pts=(r.ux-r.ue)*sign
    rows.append(dict(day=d,t=r.opened_ist.strftime("%H:%M"),und=r.und,ot=r.ot,pnl=round(r.pnl),und_pts=round(pts),setup=len(sc)>0,support=any(x["supp"] for x in sc),hold_min=round((r.closed_ist-r.opened_ist).total_seconds()/60)))
R=pd.DataFrame(rows); print(R.to_string(index=False))
print(f"\nentries with a tapped OB+FVG (any):    {R.setup.sum()}/22   with support too: {R.support.sum()}/22")
print("P&L (INR) when setup present:", int(R[R.setup].pnl.sum()), "n",int(R.setup.sum()), "| when absent:", int(R[~R.setup].pnl.sum()), "n",int((~R.setup).sum()))
# ---- base rate: share of 5m bars 09:30-15:00 (same sessions as the trades, and all 2026) at which a tapped setup exists, by side
def base(days=None):
    res={"L":[0,0],"S":[0,0]}
    for s,df in dfs.items():
        for d,g in df.groupby("day"):
            if days is not None and d not in days: continue
            if len(g)<74: continue
            o,h,l,c,m=g.open.values,g.high.values,g.low.values,g.close.values,g.mins.values
            cmn,cmx=np.minimum.accumulate(l),np.maximum.accumulate(h)
            for j in range(16,len(g)):
                if not (570<=m[j]<=900): continue
                for side in ("L","S"):
                    res[side][1]+=1
                    if setups_at(o,h,l,c,m,j,side,cmn,cmx): res[side][0]+=1
    return {k:(v[0],v[1],round(100*v[0]/v[1],1)) for k,v in res.items()}
tdays=set(R.day)
print("\nbase rate (bars with a tapped setup / bars) on the user's trading days:",base(tdays))
print("base rate over all 2026 sessions:",base())
print("user's entries with setup: CE",int(R[R.ot=='CE'].setup.sum()),"/",int((R.ot=='CE').sum()),"| PE",int(R[R.ot=='PE'].setup.sum()),"/",int((R.ot=='PE').sum()))
R.to_pickle(f"{D}/kul_audit.pkl")
