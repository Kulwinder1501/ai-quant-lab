import subprocess, json, pandas as pd
from zone_retest import D
T=pd.read_csv(f"{D}/kul_trades.csv"); T["o"]=pd.to_datetime(T.opened_ist,format="ISO8601")
need=sorted({(str(r.o.date()),r.und) for _,r in T.iterrows()})
out={}
for d,u in need:
    p=subprocess.run(["docker","exec","ai-quant-lab-scheduler-v2","npm","run","data:daily-levels","--","--date",d,"--underlying",u,"--dry-run"],capture_output=True,text=True)
    got=None
    for line in p.stdout.splitlines():
        if line.startswith("{") and '"sheet"' in line:
            try: got=json.loads(line)
            except Exception: pass
    out[(d,u)]=got
    print(d,u,"ok" if got else "NO SHEET", (got or {}).get("status"), (got or {}).get("zones"), (got or {}).get("unavailable"))
pd.to_pickle(out,f"{D}/kul_sheets.pkl")
