"""India daily search. Fixed before running: entries at next open, 1-day return = open[t]->open[t+1];
NIFTY rules: cost 2 bps per side on every position change; dev 2017-2022, holdout 2023+; gate n>=100, Sharpe>=0.8, t>=2.5.
Cross-section (25 large caps, 20 used): long top5 / short bottom5 by past return, dollar neutral, cost 20 bps per rebalance; dev 2023-2024, holdout 2025+."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from lab import stats, D
A=pd.read_csv(f"{D}/daily_all.csv",parse_dates=["d"])
def px(sym):
    x=A[A.symbol==sym].set_index("d")[["open","high","low","close"]]; return x
N=px("NIFTY50"); V=px("INDIAVIX")
idx=N.index
oo=N.open.shift(-1)/N.open-1           # open t -> open t+1
oo=oo.dropna()
dates=oo.index
close=N.close.reindex(dates); ret1=close.pct_change(); sd=ret1.rolling(20).std().shift(1)
vix=V.close.reindex(dates).ffill()
def pnl(p, cost=0.0002):
    """p decided at close t-1 (so computed on index t-1) earns oo[t]"""
    p=p.reindex(dates).fillna(0).shift(1).fillna(0)
    return (p*oo - cost*p.diff().abs().fillna(0)).values
def hold(e,h):  # e: -1/0/1 events at close t; hold h days
    s=pd.Series(0.0,index=dates)
    for k in range(h): s=s.where(s!=0, e.shift(k).fillna(0))
    return s
res=[]
def add(name,net):
    m=dates>=pd.Timestamp("2023-01-01")
    res.append(dict(name=name,dev=stats(net[~m]),ho=stats(net[m]),net=net))
for L in (20,50,100,200):
    sma=close.rolling(L).mean()
    add(f"trend{L} long/flat",pnl((close>sma).astype(float)))
    add(f"trend{L} long/short",pnl(np.sign(close-sma)))
for n in (1,2,3,5):
    rn=close.pct_change(n)
    for k in (1.0,1.5):
        dn=(rn< -k*sd*np.sqrt(n)).astype(float); up=(rn> k*sd*np.sqrt(n)).astype(float)
        for h in (1,3,5):
            add(f"down{n}d>{k}sd -> long {h}d",pnl(hold(dn,h)))
            add(f"down{n}d>{k}sd -> short {h}d",pnl(-hold(dn,h)))
            add(f"up{n}d>{k}sd -> short {h}d",pnl(-hold(up,h)))
            add(f"up{n}d>{k}sd -> long {h}d",pnl(hold(up,h)))
vz=(vix-vix.rolling(60).mean())/vix.rolling(60).std()
for z in (1.0,1.5,2.0):
    for h in (1,3,5): add(f"vixZ>{z} long {h}d",pnl(hold((vz>z).astype(float),h)))
for z in (-1.0,-1.5):
    for h in (1,3,5): add(f"vixZ<{z} long {h}d",pnl(hold((vz<z).astype(float),h)))
vch=vix.pct_change()
for c in (0.10,0.15):
    for h in (1,3): add(f"vix +{int(c*100)}% day long {h}d",pnl(hold((vch>c).astype(float),h)))
dow=pd.Series(dates.dayofweek,index=dates)
for d in range(5):
    for sgn in (1,-1):
        # position decided at close t-1 for day t: day t has weekday d
        p=pd.Series(np.where(dow.shift(-1)==d,sgn,0),index=dates).astype(float)
        add(f"weekday{d} {'long' if sgn>0 else 'short'}",pnl(p))
print("NIFTY daily trials",len(res))
ok=[x for x in res if x["dev"]["n"]>=100 and x["dev"]["sharpe"]>=0.8 and x["dev"]["t"]>=2.5]
print("passed dev gate",len(ok))
for x in sorted(ok,key=lambda x:-x["dev"]["sharpe"])[:8]: print(" ",x["name"],"DEV",x["dev"],"HO",x["ho"])
top=sorted(res,key=lambda x:-x["dev"]["sharpe"])[:5]
print("top5 by dev regardless:")
for x in top: print(" ",x["name"],"DEV",x["dev"]["sharpe"],x["dev"]["t"],"| HO",x["ho"]["sharpe"],x["ho"]["t"])
print("share dev>0",round(np.mean([x["dev"]["sharpe"]>0 for x in res]),2),"ho>0",round(np.mean([x["ho"]["sharpe"]>0 for x in res]),2))
# buy&hold reference
m=dates>=pd.Timestamp("2023-01-01"); bh=oo.values
print("buy&hold open-open: DEV sharpe",stats(bh[~m])["sharpe"],"HO",stats(bh[m])["sharpe"])
pd.to_pickle(res,"res_india_nifty.pkl")

# ---- cross-section of large caps
S=A[~A.symbol.isin(["NIFTY50","BANKNIFTY","INDIAVIX"])]
O=S.pivot(index="d",columns="symbol",values="open"); C=S.pivot(index="d",columns="symbol",values="close")
O=O.dropna(); C=C.reindex(O.index)
print("\nstocks",O.shape[1],"days",len(O))
oo_s=O.shift(-1)/O-1
cres=[]
for n in (1,3,5,10,20,60,120):
    rank=C.pct_change(n)
    for sgn in (1,-1):
        for h in (1,5,10):
            rets=[]; idxs=[]
            for i in range(130,len(O)-h-1,h):
                r=rank.iloc[i-0].dropna()
                if len(r)<10: continue
                top=r.nlargest(5).index; bot=r.nsmallest(5).index
                # enter open i+1, exit open i+1+h
                en=O.iloc[i+1]; ex=O.iloc[i+1+h]
                g=((ex[top]/en[top]-1).mean()-(ex[bot]/en[bot]-1).mean())*sgn
                rets.append(g-0.0020); idxs.append(O.index[i+1])
            s=pd.Series(rets,index=idxs)
            m=s.index>=pd.Timestamp("2025-01-01")
            ann=252/h
            def st(x):
                if len(x)<5 or x.std()==0: return dict(n=len(x),sharpe=0,t=0,mean_bps=0)
                return dict(n=len(x),sharpe=round(x.mean()/x.std()*np.sqrt(ann),2),t=round(x.mean()/(x.std()/np.sqrt(len(x))),2),mean_bps=round(x.mean()*1e4,1))
            cres.append(dict(name=f"xs lookback{n} sign{sgn:+d} hold{h}",dev=st(s[~m]),ho=st(s[m])))
print("cross-section trials",len(cres))
okc=[x for x in cres if x["dev"]["n"]>=40 and x["dev"]["sharpe"]>=0.8 and x["dev"]["t"]>=2.0]
print("passed dev gate (t>=2.0 given short sample)",len(okc))
for x in sorted(okc,key=lambda x:-x["dev"]["sharpe"])[:6]: print(" ",x["name"],"DEV",x["dev"],"HO",x["ho"])
for x in sorted(cres,key=lambda x:-x["dev"]["sharpe"])[:4]: print(" top",x["name"],"DEV",x["dev"]["sharpe"],x["dev"]["t"],"| HO",x["ho"]["sharpe"],x["ho"]["t"])
print("share dev>0",round(np.mean([x["dev"]["sharpe"]>0 for x in cres]),2),"ho>0",round(np.mean([x["ho"]["sharpe"]>0 for x in cres]),2))
