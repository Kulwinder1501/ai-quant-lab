import warnings; warnings.filterwarnings("ignore")
from lab import *
df=load("XAU_USD","15m","UTC")
X=to_days(df,96,utc_slot,80)
for k in ["open","high","low","close"]: X[k]=fill(X[k])
days=X["days"]; O,C=X["open"],X["close"]
a,b,e=0,28,64
asia=C[:,b-1]/O[:,a]-1
vol=pd.Series(asia).abs().rolling(60,min_periods=30).mean().shift(1).values
sess=C[:,e-1]/O[:,b]-1   # London+NY session return, gross
cost=0.0002
yr=pd.Series(days.year)
print("always-long 07-16 session, gross mean bps by year:")
print((pd.Series(sess*1e4).groupby(yr.values).mean().round(2)).to_dict())
for thr in (1.0,0.5):
    take=np.abs(asia)>thr*vol
    d=np.sign(asia)*take
    net=sess*d-cost*(d!=0)
    s=pd.Series(net)
    print(f"\nthr {thr}: net by year (mean bps/day, n trades):")
    print({y:(round(g.mean()*1e4,2),int((g!=0).sum())) for y,g in s.groupby(yr.values)})
    L=np.where(d>0,net,0); S=np.where(d<0,net,0)
    for nm,x in (("long leg",L),("short leg",S)):
        dv,ho=split(days,x,"2024-01-01"); print(nm,"DEV",stats(dv),"HO",stats(ho))
    # cost sensitivity on full sample
    for c in (0.0002,0.0004,0.0006):
        n2=sess*d-c*(d!=0); print("cost",c*1e4,"bps full-sample",stats(n2))
    # top-10 days share of total profit
    top=np.sort(net)[::-1][:10].sum(); print("top10 days share of total:",round(top/net.sum(),2))
# neighbourhood robustness (all gross params around the winner, full sample)
print("\nneighbourhood Sharpe (dev|ho), thr=1.0:")
for (a2,b2,e2) in [(0,24,64),(0,28,64),(0,32,64),(0,28,56),(0,28,68),(0,28,72),(4,28,64),(0,36,64)]:
    r=fam_window(X,a2,b2,e2,1,1.0,cost,96); dv,ho=split(days,r,"2024-01-01")
    print((a2/4,b2/4,e2/4),stats(dv)["sharpe"],stats(ho)["sharpe"])
