"""Do the user's 22 entries follow a liquidity sweep more than chance? Levels from candles only (point-in-time).
Level set: previous-session high/low, and 5m swing highs/lows (2 bars each side, usable 2 bars after the pivot) from the previous and current session.
Sweep (long side): a bar's low trades below a sell-side level by >0.02% and a bar within the next 2 closes back above it. Status at bar j: a reclaim happened in bars j-12..j-1 and close[j-1] > level.
Mirror for shorts."""
import numpy as np, pandas as pd
from zone_retest import load, D
dfs={s:load(s,"5m") for s in ("BANKNIFTY","NIFTY50")}
TOL=0.0002
def status_arrays(g_prev, g):
    o,h,l,c,m=g.open.values,g.high.values,g.low.values,g.close.values,g.mins.values
    n=len(g)
    # swing pivots from previous session (all) + current session (confirmed with 2-bar lag)
    def pivots(hh,ll):
        sh=[(i,hh[i]) for i in range(2,len(hh)-2) if hh[i]>max(hh[i-2],hh[i-1],hh[i+1],hh[i+2])]
        sl=[(i,ll[i]) for i in range(2,len(ll)-2) if ll[i]<min(ll[i-2],ll[i-1],ll[i+1],ll[i+2])]
        return sh,sl
    prev_hi=prev_lo=None; sh_prev=sl_prev=[]
    if g_prev is not None:
        prev_hi,prev_lo=g_prev.high.max(),g_prev.low.min()
        sh_prev,sl_prev=[p[1] for p in pivots(g_prev.high.values,g_prev.low.values)[0]],[p[1] for p in pivots(g_prev.high.values,g_prev.low.values)[1]]
    sh_cur,sl_cur=pivots(h,l)
    long_st=np.zeros(n,bool); short_st=np.zeros(n,bool)
    long_events=[]; short_events=[]       # (reclaim_bar, level)
    for k in range(n):
        # levels usable at bar k
        lo_levels=[x for x in ([prev_lo] if prev_lo else [])+sl_prev+[p for i,p in sl_cur if i+2<=k-1]]
        hi_levels=[x for x in ([prev_hi] if prev_hi else [])+sh_prev+[p for i,p in sh_cur if i+2<=k-1]]
        for L in lo_levels:
            if l[k] < L*(1-TOL):
                for r in range(k,min(k+3,n)):
                    if c[r] > L: long_events.append((r,L)); break
        for L in hi_levels:
            if h[k] > L*(1+TOL):
                for r in range(k,min(k+3,n)):
                    if c[r] < L: short_events.append((r,L)); break
    for j in range(n):
        long_st[j]=any(j-12<=r<=j-1 and c[j-1]>L for r,L in long_events)
        short_st[j]=any(j-12<=r<=j-1 and c[j-1]<L for r,L in short_events)
    return long_st,short_st,m
cache={}
def get(sym,d):
    key=(sym,d)
    if key in cache: return cache[key]
    df=dfs[sym]; days=sorted(df.day.unique()); idx=days.index(d)
    g=df[df.day==d]; gp=df[df.day==days[idx-1]] if idx>0 else None
    cache[key]=status_arrays(gp,g)+(g,); return cache[key]
T=pd.read_csv(f"{D}/kul_trades.csv"); T["o"]=pd.to_datetime(T.opened_ist,format="ISO8601")
hits=[]
for _,r in T.iterrows():
    ls,ss,m,g=get(r.und,r.o.date()); mins=r.o.hour*60+r.o.minute; j=int(np.searchsorted(m,mins//5*5,side="right")-1)
    st=ls[j] if r.ot=="CE" else ss[j]; hits.append(st)
T["swept"]=hits
print("user's entries preceded by a sweep of the matching liquidity (past 60 min, reclaimed):",int(T.swept.sum()),"/ 22  (CE",int(T[T.ot=='CE'].swept.sum()),"/",int((T.ot=='CE').sum()),", PE",int(T[T.ot=='PE'].swept.sum()),"/",int((T.ot=='PE').sum()),")")
# base rate on the same sessions and at all 2026 sessions, by side
def base(days=None):
    tot={"L":[0,0],"S":[0,0]}
    for sym in dfs:
        for d in sorted(dfs[sym].day.unique()):
            if days is not None and d not in days: continue
            g=dfs[sym][dfs[sym].day==d]
            if len(g)<74: continue
            ls,ss,m,_=get(sym,d)
            for j in range(12,len(g)):
                if 570<=m[j]<=900: tot["L"][1]+=1; tot["S"][1]+=1; tot["L"][0]+=ls[j]; tot["S"][0]+=ss[j]
    return {k:round(100*v[0]/v[1],1) for k,v in tot.items()}
b_user=base(set(T.o.dt.date)); b_all=base()
print("base rate (% of 5m bars with such a recent sweep): on the user's trading days",b_user," | all 2026 sessions",b_all)
exp=(T.ot.eq("CE")*b_all["L"]+T.ot.eq("PE")*b_all["S"]).sum()/100
from math import comb
p=b_all["L"]/100  # approx
n=22; k=int(T.swept.sum())
pv=sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
print(f"expected by chance ~{exp:.1f} of 22; probability of {k} or more by chance ~{pv:.3f}")
print("\nP&L of entries with sweep:",int(T[T.swept].pnl.sum()) if "pnl" in T else "", "| without:",int(T[~T.swept].pnl.sum()))
print(T[["o","und","ot","pnl","swept"]].assign(o=T.o.dt.strftime("%m-%d %H:%M")).to_string(index=False))
