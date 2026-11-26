import argparse,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from app.models.geo import haversine_km,bearing_deg
def find_col(df,candidates):
    lookup={c.strip().upper():c for c in df.columns}
    for n in candidates:
        if n.upper() in lookup:return lookup[n.upper()]
    raise ValueError(f"Missing expected columns: {candidates}")
def build_examples(path):
    df=pd.read_csv(path,low_memory=False,skiprows=[1])
    sid,time,latc,lonc=find_col(df,["SID"]),find_col(df,["ISO_TIME"]),find_col(df,["LAT"]),find_col(df,["LON"])
    windc=find_col(df,["USA_WIND","WMO_WIND","TOKYO_WIND"]); presc=find_col(df,["USA_PRES","WMO_PRES","TOKYO_PRES"])
    df[time]=pd.to_datetime(df[time],errors="coerce",utc=True)
    for c in [latc,lonc,windc,presc]:df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=[sid,time,latc,lonc]).sort_values([sid,time]); rows=[]
    for storm_id,g in df.groupby(sid,sort=False):
        g=g.reset_index(drop=True)
        for i in range(1,len(g)-1):
            cur,prev,nxt=g.iloc[i],g.iloc[i-1],g.iloc[i+1]
            vals=pd.to_numeric(pd.Series([cur[latc],cur[lonc],cur[windc],cur[presc],prev[latc],prev[lonc]]),errors="coerce")
            if not np.isfinite(vals).all():continue
            delta=(cur[time]-prev[time]).total_seconds()/3600
            if not 1<=delta<=24:continue
            speed=haversine_km(prev[latc],prev[lonc],cur[latc],cur[lonc])/delta
            rows.append({"sid":str(storm_id),"lat":cur[latc],"lon":cur[lonc],"wind_kt":cur[windc],"pressure_mb":cur[presc],"prev_lat":prev[latc],"prev_lon":prev[lonc],"motion_speed_kmh":speed,"motion_bearing":bearing_deg(prev[latc],prev[lonc],cur[latc],cur[lonc]),"month":cur[time].month,"target_lat":nxt[latc],"target_lon":nxt[lonc],"target_wind":nxt[windc]})
    return pd.DataFrame(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("--csv",default="data/raw/ibtracs.csv");p.add_argument("--outdir",default="artifacts");p.add_argument("--trees",type=int,default=150);a=p.parse_args()
    d=build_examples(a.csv).dropna(subset=["target_lat","target_lon","target_wind"])
    if len(d)<100:raise SystemExit(f"Only {len(d)} usable examples; need at least 100.")
    feat=["lat","lon","wind_kt","pressure_mb","prev_lat","prev_lon","motion_speed_kmh","motion_bearing","month"]
    split=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42);tr,te=next(split.split(d,groups=d.sid))
    Xtr,Xte=d.iloc[tr][feat],d.iloc[te][feat]; out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True)
    track=RandomForestRegressor(n_estimators=a.trees,min_samples_leaf=2,n_jobs=-1,random_state=42).fit(Xtr,d.iloc[tr][["target_lat","target_lon"]])
    pred=track.predict(Xte); errors=[haversine_km(y[0],y[1],q[0],q[1]) for y,q in zip(d.iloc[te][["target_lat","target_lon"]].to_numpy(),pred)]
    intensity=RandomForestRegressor(n_estimators=a.trees,min_samples_leaf=2,n_jobs=-1,random_state=42).fit(Xtr,d.iloc[tr].target_wind)
    metrics={"examples":int(len(d)),"train_examples":int(len(tr)),"test_examples":int(len(te)),"storm_group_split":True,"track_one_step_mean_error_km":float(np.mean(errors)),"wind_mae_kt":float(mean_absolute_error(d.iloc[te].target_wind,intensity.predict(Xte))),"note":"One-step historical holdout metrics; not a multi-step operational forecast."}
    joblib.dump(track,out/"track_model.joblib");joblib.dump(intensity,out/"intensity_model.joblib");(out/"metrics.json").write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
