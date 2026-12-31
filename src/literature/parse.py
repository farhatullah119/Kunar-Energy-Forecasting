import re, json, pandas as pd
rows=[]
for f,theme in [("c1","Forecasting models"),("c2","Prediction intervals"),("c3","Demand and energy access")]:
    t=open(f"lit/{f}.txt").read().split("IMPORTANT INSTRUCTIONS")[0]
    for m in re.finditer(r"^\[\d+\] \[(.*?)\]\((https://consensus[^)]*)\) \(([^\n]*)\)\n  id: (\S+)\n(.*?)(?=^\[\d+\] \[|\Z)",t,re.M|re.S):
        title,url,meta,_,ab=m.groups()
        g=re.match(r"(.*?), (\d{4}), (\d+) citations?(?:, (.*))?$",meta)
        a,y,c,j=g.groups() if g else (meta,"","","")
        rows.append(dict(theme=theme,title=title,authors=a,year=y,venue=j or "",citations=c,url=url,source="Consensus",ab=ab))
for f,theme in [("s1","Data accuracy"),("s2","Forecasting models")]:
    for r in json.load(open(f"lit/{f}.json"))["results"]:
        head=r["text"].split("\n")[0].split(" · ")
        y=head[0] if head[0].isdigit() else ""
        c=next((h.split()[0] for h in head if h.endswith("citations")),"")
        v=next((h for h in head[2:] if not h.endswith(("citations","Article"))),"")
        rows.append(dict(theme=theme,title=r["title"],authors=head[1] if len(head)>1 else "",year=y,venue=v,citations=c,url=r["url"].split("?")[0],source="SciSpace",ab=r["text"]))
df=pd.DataFrame(rows)
df["key"]=df.title.str.lower().str.replace(r"[^a-z0-9]","",regex=True).str[:90]
print("raw",len(df))
df=df.drop_duplicates("key")
print("unique",len(df))
