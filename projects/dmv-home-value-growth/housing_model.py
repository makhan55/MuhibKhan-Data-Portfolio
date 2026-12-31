"""Portfolio adaptation of Team 2B's CDS 492 final model.

Based on the original algorithm Updated.py; Muhib Khan and Ahmed Hassan.
This version includes post-capstone validation variants.
No archived raw data are redistributed in the project directory.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FIPS = {"11001","24021","24031","24033","51013","51059","51107","51153","51510","51600"}
ID_COLUMNS = ["RegionID","SizeRank","RegionName","RegionType","StateName","State",
              "Metro","StateCodeFIPS","MunicipalCodeFIPS"]
ECON = ["Mortgage_Rate","Unemployment_Rate","CPI"]
FEATURES = ECON + ["Previous_Month_ZHVI","Previous_Growth"]
TARGET = "ZHVI_YoY_Growth_Pct"


def prepare(zillow, fred, scope, economic_lag=0):
    """Replicate original monthly aggregation, with optional FIPS filter and lag."""
    z = zillow.copy()
    if not set(ID_COLUMNS).issubset(z.columns):
        raise ValueError("Unexpected Zillow metadata columns")
    if scope not in ("archived","ten"):
        raise ValueError("Unknown geographic scope")
    z["FIPS"] = (pd.to_numeric(z.StateCodeFIPS)*1000+
                 pd.to_numeric(z.MunicipalCodeFIPS)).astype(int).astype(str).str.zfill(5)
    if z.FIPS.duplicated().any():
        raise ValueError("Duplicate county FIPS")
    if scope == "ten":
        z = z[z.FIPS.isin(FIPS)]
        if set(z.FIPS) != FIPS:
            raise ValueError("Ten-jurisdiction input does not include all required FIPS")
    count = len(z)
    dates = [c for c in z.columns if c not in ID_COLUMNS+["FIPS"]]
    long = z.melt(id_vars=["FIPS"],value_vars=dates,var_name="DATE",value_name="ZHVI")
    long.DATE = pd.to_datetime(long.DATE,errors="coerce")
    long.ZHVI = pd.to_numeric(long.ZHVI,errors="coerce")
    long = long.dropna(subset=["DATE","ZHVI"])
    monthly = long.groupby("DATE",as_index=False).ZHVI.mean().sort_values("DATE").rename(columns={"ZHVI":"Metro_Mean_ZHVI"})
    monthly["MONTH"] = monthly.DATE.dt.to_period("M")
    if monthly.MONTH.duplicated().any() or len(monthly) != len(pd.period_range(monthly.MONTH.min(),monthly.MONTH.max(),freq="M")):
        raise ValueError("Zillow monthly calendar is incomplete or duplicated")
    monthly[TARGET] = monthly.Metro_Mean_ZHVI.pct_change(12,fill_method=None)*100
    monthly["Previous_Month_ZHVI"] = monthly.Metro_Mean_ZHVI.shift(1)
    monthly["Previous_Growth"] = monthly[TARGET].shift(1)
    f=fred.copy()
    f["MONTH"]=pd.to_datetime(f.DATE).dt.to_period("M")+economic_lag
    if f.MONTH.duplicated().any():
        raise ValueError("FRED must have one row per monthly observation")
    data=monthly.merge(f[["MONTH"]+ECON],on="MONTH",how="inner")
    data=data.dropna(subset=FEATURES+[TARGET]).sort_values("MONTH").reset_index(drop=True)
    data["DATE"]=data.MONTH.dt.to_timestamp()
    return data,count


def evaluate(data):
    split=int(len(data)*.8)
    if split<10 or len(data)-split<2:
        raise ValueError("Insufficient observations for evaluation")
    x_train,x_test=data[FEATURES].iloc[:split],data[FEATURES].iloc[split:]
    y_train,y_test=data[TARGET].iloc[:split],data[TARGET].iloc[split:]
    scaler=StandardScaler().fit(x_train)
    lr=LinearRegression().fit(scaler.transform(x_train),y_train)
    rf=RandomForestRegressor(n_estimators=100,max_depth=3,min_samples_leaf=5,random_state=42).fit(x_train,y_train)
    pred={"Linear Regression":lr.predict(scaler.transform(x_test)),
          "Random Forest":rf.predict(x_test),
          "Persistence baseline":x_test.Previous_Growth.to_numpy()}
    records=[dict(model=name,mae=mean_absolute_error(y_test,p),
                  rmse=np.sqrt(mean_squared_error(y_test,p)),r2=r2_score(y_test,p))
             for name,p in pred.items()]
    test=data[["DATE",TARGET]].iloc[split:].copy()
    for name,p in pred.items():
        test[name]=p
    return pd.DataFrame(records),test,split


def synthetic_inputs():
    """Artificial data for smoke testing; not estimates of DMV home values."""
    rng=np.random.default_rng(492)
    dates=pd.date_range("2010-01-31",periods=196,freq="ME")
    t=np.arange(len(dates))
    z=[]
    for i,fips in enumerate(sorted(FIPS)):
        row=dict(zip(ID_COLUMNS,[i,i,"Synthetic "+fips,"county","Demo","XX",
                                  "Synthetic Region",int(fips[:2]),int(fips[2:])]))
        vals=200000*(1+i*.05)*np.exp(.003*t+.05*np.sin(t/12)+rng.normal(0,.002,len(t)))
        row.update({d.strftime("%Y-%m-%d"):float(v) for d,v in zip(dates,vals)})
        z.append(row)
    f=pd.DataFrame({"DATE":dates,"Mortgage_Rate":4+np.sin(t/20),
                    "Unemployment_Rate":5+np.cos(t/20),"CPI":200+.6*t})
    return pd.DataFrame(z),f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--demo",action="store_true")
    p.add_argument("--zillow",type=Path)
    p.add_argument("--fred",type=Path)
    p.add_argument("--scope",choices=["archived","ten"],default="ten")
    p.add_argument("--economic-lag",choices=[0,1],type=int,default=1)
    p.add_argument("--out",type=Path,default=Path(__file__).resolve().parent/"outputs")
    args=p.parse_args()
    if args.demo:
        z,f=synthetic_inputs()
    elif args.zillow and args.fred:
        z,f=pd.read_csv(args.zillow),pd.read_csv(args.fred)
    else:
        p.error("Provide --demo or both --zillow and --fred")
    prepared,count=prepare(z,f,args.scope,args.economic_lag)
    scores,test,split=evaluate(prepared)
    scores.insert(0,"mode","synthetic" if args.demo else "provided_snapshot")
    scores.insert(1,"scope",args.scope)
    scores.insert(2,"jurisdictions",count)
    scores.insert(3,"economic_lag_months",args.economic_lag)
    scores["train_rows"]=split
    scores["test_rows"]=len(test)
    scores["train_start"]=prepared.DATE.iloc[0].strftime("%Y-%m")
    scores["train_end"]=prepared.DATE.iloc[split-1].strftime("%Y-%m")
    scores["test_start"]=test.DATE.iloc[0].strftime("%Y-%m")
    scores["test_end"]=test.DATE.iloc[-1].strftime("%Y-%m")
    args.out.mkdir(parents=True,exist_ok=True)
    scores.to_csv(args.out/"metrics.csv",index=False)
    test.to_csv(args.out/"predictions.csv",index=False)
    print(scores.to_string(index=False))


if __name__=="__main__":
    main()
