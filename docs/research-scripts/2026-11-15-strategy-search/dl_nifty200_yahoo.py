import csv, json, time, urllib.request, pandas as pd, os
syms=[r["Symbol"] for r in csv.DictReader(open("nifty200.csv"))]
rows=[];fail=[]
for i,s in enumerate(syms):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{s.replace('&','%26')}.NS?period1=946684800&period2=1794700000&interval=1d&events=div%7Csplit"
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
            d=json.load(urllib.request.urlopen(req,timeout=30))["chart"]["result"][0]
            ts=d["timestamp"]; q=d["indicators"]["quote"][0]; adj=d["indicators"]["adjclose"][0]["adjclose"]
            df=pd.DataFrame({"date":pd.to_datetime(ts,unit="s",utc=True).tz_convert("Asia/Kolkata").tz_localize(None).normalize(),
                "close":q["close"],"adjclose":adj,"volume":q["volume"]}); df["symbol"]=s; rows.append(df); break
        except Exception as e:
            err=str(e)[:80]; time.sleep(2)
    else: fail.append((s,err))
    time.sleep(0.25)
al=pd.concat(rows); al.to_csv("prices_nifty200.csv",index=False)
print("symbols ok",al.symbol.nunique(),"failed",len(fail),fail[:5],"rows",len(al),"first",al.date.min().date(),"last",al.date.max().date())
