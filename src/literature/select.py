import re, pandas as pd
exec(open("screen.py").read().split('df.to_pickle')[0])
names={"c1":"Machine learning and statistical forecasting","c2":"Uncertainty and prediction intervals",
       "s1":"Accuracy of NASA POWER and reanalysis data","s2":"Monthly and mountain-region estimation",
       "c3":"Energy demand, access and solar in Afghanistan and region"}
boost={"c1":r"monthly|sarima|statistical|review|benchmark","c2":r"interval|conformal|quantile|probabilistic|verification",
       "s1":r"nasa.?power|merra|afghan|pakistan|uzbek|nepal|central asia|south asia","s2":r"monthly|mountain|complex terrain|data.?scarce|sparse",
       "c3":r"afghan|household|demand|consumption|pakistan|nepal|tajik"}
def themekey(r):
    if r.source=="SciSpace": return "s1" if r.theme=="Data accuracy" else "s2"
    return {"Forecasting models":"c1","Prediction intervals":"c2","Demand and energy access":"c3"}[r.theme]
df["k"]=df.apply(themekey,axis=1)
df["rank"]=df.groupby("k").cumcount()
text=(df.title+" "+df.ab).str.lower()
df["score"]=[len(set(re.findall(boost[k],t)))*25-n+min(int(c or 0),200)/20 for k,t,n,c in zip(df.k,text,df["rank"],df.citations)]
sel=df.sort_values(["k","score"],ascending=[True,False]).groupby("k").head(40).copy()
MODELS={"ARIMA/SARIMA":r"\bs?arima","Exponential smoothing":r"holt|exponential smoothing","Regression":r"linear regression|ridge|lasso",
 "Random forest":r"random forest","Boosting":r"xgboost|gradient boost|lightgbm|catboost","SVM/SVR":r"support vector|\bsvr\b|\bsvm\b",
 "Neural networks":r"neural|lstm|\bann\b|transformer","Empirical":r"ångström|angstrom|empirical model|sunshine.based"}
low=(sel.title+" "+sel.ab).str.lower()
sel["theme"]=sel.k.map(names)
sel["models_in_abstract"]=["; ".join(m for m,p in MODELS.items() if re.search(p,t)) for t in low]
flag=lambda p: ["yes" if re.search(p,t) else "not mentioned" for t in low]
sel["mentions_intervals"]=flag(r"prediction interval|probabilistic|quantile|conformal|interval forecast|uncertainty")
sel["mentions_monthly"]=flag(r"monthly")
sel["mentions_afghanistan"]=flag(r"afghan")
sel["full_text_read"]="no"
sel.insert(0,"no",range(1,len(sel)+1))
cols=["no","theme","title","authors","year","venue","citations","models_in_abstract","mentions_intervals","mentions_monthly","mentions_afghanistan","full_text_read","source","url"]
