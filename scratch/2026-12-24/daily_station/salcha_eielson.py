import glob,numpy as np,netCDF4 as n,pandas as pd
x=pd.read_csv("data/domain_SalchaValley/observations/stations/iem_asos_daily_PAEI.csv",parse_dates=["day"]).set_index("day")
o=(pd.to_numeric(x.max_temp_f,errors="coerce")+pd.to_numeric(x.min_temp_f,errors="coerce"))/2; o=(o-32)/1.8
R="data/domain_SalchaValley/forcing/SUMMA_input/"
def m(s):
    T=[];H=[]
    for f in sorted(glob.glob(R+s+"Salcha*.nc")):
        with n.Dataset(f) as d: k=list(np.array(d["hruId"][:]).astype(int)).index(27); H.append(np.array(d["time"][:]).astype(int)); T.append(np.array(d["airtemp"][:,k],float)-273.15)
    t=pd.Series(np.concatenate(T),index=pd.Timestamp("1900-01-01")+pd.to_timedelta(np.concatenate(H)-9,unit="h")).resample("D"); return (t.max()+t.min())/2
r=pd.DataFrame({"obs":o,"raw":m(""),"new":m("station_corrected/")}).dropna(); print(len(r)); g=r.groupby(r.index.month).mean(); g["raw-obs"]=g.raw-g.obs; g["new-obs"]=g.new-g.obs; print(g.round(1).T.to_string()); print("daily MAE",(r.raw-r.obs).abs().mean(),(r.new-r.obs).abs().mean())
