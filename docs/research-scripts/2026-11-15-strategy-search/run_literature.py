"""Literature-driven tests, rules fixed before running.
T1 Gao-Han-Li-Zhou intraday momentum on NIFTY50/BANKNIFTY 15m: signals known at 15:00, trade last half-hour
   (open of bar 23 -> close of bar 24). S1 = prev close -> 09:45 close; S2 = 14:30-15:00 return (bars 21,22); S3 = sign(S1)==sign(S2) agreement.
   Regress last-half-hour return on S1,S2 (t, R2, dev 2023-24 vs holdout 2025+), strategy long/short net 4 bps round trip.
T2 overnight vs intraday NIFTY50 daily 2017-2026 (close->open vs open->close), dev 2017-22, holdout 2023+."""
import warnings; warnings.filterwarnings("ignore")
from lab import *
def ols(y,x):
    X=np.c_[np.ones(len(y)),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b
    XtXi=np.linalg.inv(X.T@X); V=XtXi@(X.T*(e**2))@X@XtXi*len(y)/(len(y)-X.shape[1])
    r2=1-e.var()/y.var(); return b,b/np.sqrt(np.diag(V)),r2
for sym in ["NIFTY50","BANKNIFTY"]:
    df=load(sym,"15m","Asia/Kolkata"); X=to_days(df,25,nse_slot,24)
    for k in ["open","high","low","close"]: X[k]=fill(X[k])
    O,C=X["open"],X["close"]; days=X["days"]
    prev=np.r_[np.nan,C[:-1,-1]]
    s1=C[:,1]/prev-1; s2=C[:,22]/O[:,21]-1; last=C[:,24]/O[:,23]-1
    ok=np.isfinite(s1)&np.isfinite(s2)&np.isfinite(last)
    m_ho=days>=pd.Timestamp("2025-01-01")
    print(f"\n{sym}: days {ok.sum()} mean|last30| {np.nanmean(np.abs(last))*1e4:.1f} bps")
    for nm,mask in (("dev 2023-24",ok&~m_ho),("holdout 2025+",ok&m_ho),("all",ok)):
        b,t,r2=ols(last[mask],np.c_[s1[mask],s2[mask]])
        print(f" {nm:14s} n{mask.sum():4d} R2 {r2:.3f} beta_S1 {b[1]:.3f} (t {t[1]:.2f}) beta_S2 {b[2]:.3f} (t {t[2]:.2f})")
    for nm,sig in (("S1",np.sign(s1)),("S2",np.sign(s2)),("S3 agree",np.where(np.sign(s1)==np.sign(s2),np.sign(s1),0))):
        for mode in ("long/short","long only"):
            d=sig.copy(); 
            if mode=="long only": d=np.where(d>0,d,0)
            d=np.nan_to_num(d)
            net=last*d-0.0004*(d!=0); net=np.where(ok,net,0)
            print(f"  {nm:9s} {mode:10s} DEV {stats(net[~m_ho])} HO {stats(net[m_ho])}")
# T2
nd=pd.read_csv(f"{D}/NIFTY50_1d.csv"); 
A=pd.read_csv(f"{D}/daily_all.csv",parse_dates=["d"]); N=A[A.symbol=="NIFTY50"].set_index("d")
on=(N.open/N.close.shift(1)-1).dropna(); intr=(N.close/N.open-1).loc[on.index]
m=on.index>=pd.Timestamp("2023-01-01")
print("\nNIFTY50 daily: mean bps/day overnight (close->open) vs intraday (open->close)")
for nm,s in (("overnight",on),("intraday",intr)):
    print(f" {nm:9s} DEV(2017-22) {s[~m].mean()*1e4:6.2f} (t {s[~m].mean()/(s[~m].std()/np.sqrt((~m).sum())):.2f})  HO(2023+) {s[m].mean()*1e4:6.2f} (t {s[m].mean()/(s[m].std()/np.sqrt(m.sum())):.2f})")
