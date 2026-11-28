"""Momentum test on current Nifty 200 members, Yahoo adjusted closes 2000-2026. Rules fixed before running:
monthly rebalance at month-end close t; signals MOM12_1, MOM6_1, MOM3_1 (adjclose[t-21]/adjclose[t-k]-1), HIGH52 (adjclose/252d max);
eligible = >=273 days history, traded (volume>0) in last 20 days; top/bottom quintile equal weight; entry close t+1, exit close of next rebalance +1;
benchmark = equal-weight eligible set same timing; cost 30 bps round trip x fraction of long book replaced;
dev formation 2003-01..2014-12, holdout 2015-01..2026-10. PRIMARY: MOM12_1 long-only top quintile minus benchmark, holdout net t>=1.65 and dev>0.
Known bias: current constituents only (survivorship + membership look-ahead)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sys
MODE=sys.argv[1]; COST=float(sys.argv[2]) if len(sys.argv)>2 else 0.0030
P=r"C:\Users\KULWIN~1\AppData\Local\Temp\claude\2ff6a452752c6472\c594cf46-b6af-45fb-bb19-9855fd1148cf\scratchpad\mom_data\prices_nifty200.csv"
a=pd.read_csv(P,parse_dates=["date"]).dropna(subset=["adjclose"])
a=a[a.adjclose>0]
px=a.pivot_table(index="date",columns="symbol",values="adjclose",aggfunc="last").sort_index()
vol=a.pivot_table(index="date",columns="symbol",values="volume",aggfunc="last").reindex(px.index)
# data sanity: absurd daily moves (unadjusted splits)
r1=px.pct_change(); print("stocks",px.shape[1],"days",len(px),"daily |ret|>50%:",int((r1.abs()>0.5).sum().sum()))
bad=(r1.abs()>0.5)
# neutralise absurd single-day jumps (likely bad adjustments): set return 0 by rebuilding prices from capped returns
r1c=r1.where(~bad,0.0); pxc=(1+r1c.fillna(0)).cumprod().where(px.notna())
hist=px.notna().cumsum(); traded=(vol.fillna(0)>0).rolling(20).sum()>=15
elig=(hist>=273)&traded
if MODE in ("liq100","liq100nojump"):
    tv=(px*vol).rolling(60,min_periods=40).mean()
    rk=tv.rank(axis=1,ascending=False); elig=elig&(rk<=100)
if MODE in ("nojump","liq100nojump"):
    badst=bad.sum()>0; elig=elig&(~badst.reindex(px.columns).fillna(False).values[None,:])
print("MODE",MODE,"cost",COST)
idx=px.index
me=pd.Series(idx,index=idx).groupby([idx.year,idx.month]).last().values  # month-end trading days
pos={d:i for i,d in enumerate(idx)}
def sig(name,i):
    p=pxc.iloc[i]
    if name=="HIGH52": return p/pxc.iloc[i-251:i+1].max()
    k={"MOM12_1":252,"MOM6_1":126,"MOM3_1":63}[name]
    return pxc.iloc[i-21]/pxc.iloc[i-k]-1
rows={n:[] for n in ["MOM12_1","MOM6_1","MOM3_1","HIGH52"]}
reb=[pos[d] for d in me if pos[d]>=273]
prev_top={n:set() for n in rows}
for j in range(len(reb)-1):
    i,i2=reb[j],reb[j+1]
    en,ex=i+1,i2+1
    if ex>=len(idx): break
    ok=elig.iloc[i]&pxc.iloc[en].notna()&pxc.iloc[ex].notna()
    syms=ok[ok].index
    if len(syms)<(40 if MODE.startswith('liq') else 50): continue
    fwd=(pxc.iloc[ex][syms]/pxc.iloc[en][syms]-1)
    bench=fwd.mean()
    for n in rows:
        s=sig(n,i)[syms].dropna(); q=max(int(len(s)*0.2),5)
        top=set(s.nlargest(q).index); bot=set(s.nsmallest(q).index)
        rt=fwd[list(top)].mean(); rb=fwd[list(bot)].mean()
        turn=len(top-prev_top[n])/len(top) if prev_top[n] else 1.0
        prev_top[n]=top
        rows[n].append(dict(date=idx[i],n=len(syms),top=rt,bot=rb,bench=bench,turn=turn,cost=COST*turn))
def tstat(x): x=np.asarray(x); return x.mean()/(x.std(ddof=1)/np.sqrt(len(x))) if len(x)>2 and x.std()>0 else 0
def ann(x): return (1+np.mean(x))**12-1
out={}
for n,r in rows.items():
    d=pd.DataFrame(r).set_index("date"); out[n]=d
    d["excess_net"]=d.top-d.cost-d.bench; d["spread"]=d.top-d.bot
    dv=d[(d.index>="2003-01-01")&(d.index<"2015-01-01")]; ho=d[d.index>="2015-01-01"]
    print(f"\n{n}  months dev {len(dv)} ho {len(ho)}  avg universe {int(d.n.mean())}  avg turnover {d.turn.mean():.2f}")
    for nm,x in (("DEV 2003-14",dv),("HOLDOUT 2015-26",ho)):
        print(f"  {nm:16s} top-quintile net-of-cost excess vs EW: {x.excess_net.mean()*1e4:6.1f} bps/mo (t {tstat(x.excess_net):5.2f}) | gross top-bottom: {x.spread.mean()*1e4:6.1f} bps/mo (t {tstat(x.spread):5.2f}) | top net ann {ann(x.top-x.cost)*100:5.1f}% vs EW ann {ann(x.bench)*100:5.1f}%")
d=out["MOM12_1"]; ho=d[d.index>="2015-01-01"]
print("\nMOM12_1 holdout by year: top-net minus EW (bps/mo):",{y:round(g.excess_net.mean()*1e4,0) for y,g in ho.groupby(ho.index.year)})
for k in ("top","bench"):
    c=(1+(d[k]-(d.cost if k=='top' else 0))).cumprod(); print(k,"max drawdown %",round(((c/c.cummax())-1).min()*100,1))

