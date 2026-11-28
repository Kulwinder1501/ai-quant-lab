import warnings; warnings.filterwarnings("ignore")
from lab import *
CUT="2024-01-01"; cost=0.0002
g=load("XAU_USD","15m","UTC"); X=to_days(g,96,utc_slot,80)
for k in ["open","high","low","close"]: X[k]=fill(X[k])
dx=load("DXY","15m","UTC"); Y=to_days(dx,96,utc_slot,60)
for k in ["open","high","low","close"]: Y[k]=fill(Y[k])
days=X["days"]
yi=pd.Series(range(len(Y["days"])),index=Y["days"])
idx=yi.reindex(days).values
ok=~np.isnan(idx); idx2=np.where(ok,idx,0).astype(int)
dxy_sig=np.where(ok,Y["close"][idx2,27]/Y["open"][idx2,0]-1,0.0)
O,C=X["open"],X["close"]
a,b,e=0,28,64
asia=C[:,b-1]/O[:,a]-1
vol=pd.Series(asia).abs().rolling(60,min_periods=30).mean().shift(1).values
sess=C[:,e-1]/O[:,b]-1
# daily trend: prior-day close vs 50-day mean of daily closes (day close = last bar)
dc=pd.Series(C[:,-1]); sma=dc.rolling(50,min_periods=30).mean()
trend=np.sign((dc-sma).shift(1).values)   # known before the day
dxv=pd.Series(np.abs(dxy_sig)).rolling(60,min_periods=30).mean().shift(1).values
def run(name,mask_fn,thr=1.0):
    take=np.abs(asia)>thr*vol
    d=np.sign(asia)*take
    d=d*mask_fn(np.sign(asia))
    net=sess*d-cost*(d!=0)
    dv,ho=split(days,net,CUT); al=stats(net)
    print(f"{name:34s} DEV {dv_s(dv)} | HO {dv_s(ho)} | ALL {dv_s(net)}")
    return net
def dv_s(r):
    s=stats(r); return f"n{s['n']:4d} sh{s['sharpe']:5.2f} t{s['t']:5.2f} bps{s['mean_bps']:6.2f}"
res={}
res["base"]=run("V0 base (thr1.0)",lambda s:1)
res["dxy"]=run("V1 DXY opposite & >0.5 usual",lambda s:((np.sign(dxy_sig)==-s)&(np.abs(dxy_sig)>0.5*dxv)).astype(float))
res["dxy_any"]=run("V1b DXY not same direction",lambda s:(np.sign(dxy_sig)!=s).astype(float))
res["trend"]=run("V2 with daily trend",lambda s:(trend==s).astype(float))
res["both"]=run("V3 DXY-not-same + trend",lambda s:((np.sign(dxy_sig)!=s)&(trend==s)).astype(float))
res["thr0.5"]=run("V0 base (thr0.5)",lambda s:1,0.5)
res["both0.5"]=run("V3 thr0.5",lambda s:((np.sign(dxy_sig)!=s)&(trend==s)).astype(float),0.5)
# NIFTY daily trend leg (long-only, 4bps per switch), 2017+ daily
nd=pd.read_csv(f"{D}/NIFTY50_1d.csv"); nd.index=pd.to_datetime(nd.open_time,utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).dt.normalize()
c=nd.close; ret=c.pct_change()
for L in (50,100,200):
    pos=(c>c.rolling(L).mean()).shift(1).astype(float)
    sw=pos.diff().abs().fillna(0)
    net=ret*pos-sw*0.0004
    dvm=net[net.index<"2023-01-01"]; hom=net[net.index>="2023-01-01"]
    bh=ret[ret.index>="2023-01-01"]
    print(f"NIFTY long-above-SMA{L}: DEV(2017-22) sh {stats(dvm.values)['sharpe']} | HO(2023+) sh {stats(hom.values)['sharpe']} ann% {hom.mean()*252*100:.1f} maxDD% {((1+hom).cumprod()/(1+hom).cumprod().cummax()-1).min()*100:.1f} | buy&hold HO sh {stats(bh.values)['sharpe']} ann% {bh.mean()*252*100:.1f} maxDD% {((1+bh).cumprod()/(1+bh).cumprod().cummax()-1).min()*100:.1f}")
pd.to_pickle((days,res),"combo.pkl")
