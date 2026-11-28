import warnings; warnings.filterwarnings("ignore")
from lab import *
import pickle
df=load("XAU_USD","15m","UTC")
X=to_days(df,96,utc_slot,80)
for k in ["open","high","low","close"]: X[k]=fill(X[k])
print("days",len(X["days"]),X["days"][0].date(),X["days"][-1].date())
h=lambda x:int(x*4)
# session windows in UTC hours: Asia 0-7, London 7-13, NY 13-21, close 21-24
wins=[]
sig=[(0,7),(0,4),(0,8),(7,9),(7,13),(13,15),(13,17),(0,13),(7,16),(15,19)]
trd=[(7,13),(7,16),(8,16),(9,16),(13,21),(15,21),(16,22),(13,17),(17,22),(21,24)]
for a,b in sig:
    for c,e in trd:
        if c>=b and c<e: wins.append((h(a),h(c),h(e)))
wins=sorted(set(wins))
print("windows",len(wins))
# fam_window uses signal [a,b) and trades open[b]->close[e-1]; here signal end==trade start by construction
res=[]
days=X["days"]
for (a,b,e) in wins:
    for sign in (1,-1):
        for thr in (0.0,0.5,1.0):
            r=fam_window(X,a,b,e,sign,thr,0.0002,96)
            dv,ho=split(days,r,"2024-01-01")
            res.append(dict(fam="win",p=(a/4,b/4,e/4,sign,thr),dev=stats(dv),ho=stats(ho),r=r))
for rr in (8,16,28):   # opening range = first N bars from 00:00 UTC
    for e in (h(13),h(16),h(21)):
        for sm in (0.5,1.0,2.0):
            for sign in (1,-1):
                r=fam_orb(X,rr,e,sm,0.0002,96,sign)
                dv,ho=split(days,r,"2024-01-01")
                res.append(dict(fam="orb",p=(rr/4,e/4,sm,sign),dev=stats(dv),ho=stats(ho),r=r))
ok=report(res,"XAU_USD")
res_s=sorted(res,key=lambda x:-x["dev"]["sharpe"])
print("top5 dev regardless of gate:")
for x in res_s[:5]: print(" ",x["fam"],x["p"],"DEV",x["dev"],"HO",x["ho"])
print("share dev>0",round(sum(x["dev"]["sharpe"]>0 for x in res)/len(res),2),"ho>0",round(sum(x["ho"]["sharpe"]>0 for x in res)/len(res),2),"trials",len(res))
pickle.dump((days,res),open("res_gold.pkl","wb"))
