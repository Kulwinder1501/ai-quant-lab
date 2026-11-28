import warnings; warnings.filterwarnings("ignore")
from lab import *
out={}
for sym in ["NIFTY50","BANKNIFTY"]:
    df=load(sym,"15m","Asia/Kolkata")
    X=to_days(df,25,nse_slot,24)
    for k in ["open","high","low","close"]: X[k]=fill(X[k])
    print(sym,"days",len(X["days"]),X["days"][0].date(),X["days"][-1].date())
    wins=[(0,2,25),(0,4,25),(0,4,13),(0,8,25),(0,12,25),(0,18,25),(0,20,25),(0,21,25),(0,22,25),(4,8,25),(8,16,25),(12,20,25),(16,22,25),(0,1,25),(0,3,25)]
    res=search(X,25,0.0004,"2025-01-01",sym,wins)
    ok=report(res,sym)
    out[sym]=(X["days"],[x for x in res])
import pickle; pickle.dump({k:(v[0],[{kk:vv for kk,vv in x.items()} for x in v[1]]) for k,v in out.items()},open("res_nse.pkl","wb"))
