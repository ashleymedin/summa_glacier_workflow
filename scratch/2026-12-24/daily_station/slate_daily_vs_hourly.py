# Slate: air offsets from daily station temperature against hourly; argument: a folder with hourly/326, daily/326 and daily2/193 station folders
# offsets only (no files written): daily by day-shift, daily by regression on wet share, hourly truth; one and two stations
import sys,glob,numpy as np; sys.path.insert(0,"."); import correct_forcing_to_station as C
from netCDF4 import Dataset
from concurrent.futures import ThreadPoolExecutor
T=sys.argv[1]; S="data/domain_SlateCreek"
H=[];A=[];P=[]
for f in sorted(glob.glob(S+"/forcing/SUMMA_input/wet_days_bettles/*.nc")):
    with Dataset(f) as d:
        if "airtemp" not in d.variables: continue
        H.append(np.array(d["time"][:]).astype(int)); A.append(np.array(d["airtemp"][:],float)); P.append(np.array(d["pptrate"][:],float)); ids=np.array(d["hruId"][:]).astype(int)
H=np.concatenate(H);A=np.concatenate(A);P=np.concatenate(P)
with Dataset(S+"/settings/SUMMA/attributes.nc") as d: e=dict(zip(np.array(d["hruId"][:]).astype(int),np.array(d["elevation"][:],float)))
z=np.array([e[i] for i in ids]); mon=np.array([(C.EPOCH+C.timedelta(hours=int(h))).month for h in H]); wet=P*3600>.1; day=(H-9)//24; _,di=np.unique(day,return_inverse=True)
def ser(folder,elev):
    s=C.read_station(folder)
    t=C.add_daily_cycle(s["T"],H,C.along_elevation(z,A,elev)) if s.get("daily") else s["T"]
    return np.array([t.get(h,np.nan) for h in H.tolist()])
def off(tm,tu,typ,reg=False):
    lapse=np.full(13,np.nan); out=np.zeros((2,12,len(z)))
    if tu is None: th=tm[:,None]+273.15+A-C.along_elevation(z,A,326)[:,None]
    else:
        for m in range(1,13):
            ok=(mon==m)&np.isfinite(tm)&np.isfinite(tu); lapse[m]=np.mean(tu[ok]-tm[ok])/(193-326)
        th=tm[:,None]+lapse[mon][:,None]*(z-326)+273.15
    for m in range(1,13):
        s=(mon==m)&np.isfinite(tm)
        for j in range(len(z)):
            d=th[:,j]-A[:,j]
            if reg:
                n=np.bincount(di[s],minlength=di.max()+1); w=np.bincount(di[s],wet[s,j],minlength=len(n)); q=np.bincount(di[s],d[s],minlength=len(n)); k=n==24
                w=w[k]/24; q=q[k]/24; X=np.c_[1-w,w]; out[:,m-1,j]=np.linalg.lstsq(X,q,rcond=None)[0]
            else:
                for k in (0,1): o=s&(wet[:,j]==bool(k)); out[k,m-1,j]=d[o].mean()
    return out,lapse[1:]*1000
np.set_printoptions(precision=2,suppress=True,linewidth=170)
hc,dc=ser(T+"/hourly/326",326),ser(T+"/daily/326",326); hb,db=ser(S+"/observations/stations/193",193),ser(T+"/daily2/193",193)
print("days: coldfoot h/d",np.isfinite(hc).sum()/24,np.isfinite(dc).sum()/24,"bettles",np.isfinite(hb).sum()/24,np.isfinite(db).sum()/24)
print("wet share",np.array([wet[mon==m].mean() for m in range(1,13)]))
both=np.isfinite(hb)&np.isfinite(db)&np.isfinite(hc)&np.isfinite(dc)
for name,us in (("one station",False),("two stations",True),("two stations, common hours",None)):
    f=(lambda x:np.where(both,x,np.nan)) if us is None else (lambda x:x); u=us is not False
    a,la=off(f(hc),f(hb) if u else None,0); b,lb=off(f(dc),f(db) if u else None,0); r,_=off(f(dc),f(db) if u else None,0,True)
    print("==",name); 
    if u: print("lapse h",la); print("lapse d",lb)
    for k,t in enumerate(("dry","wet")): print(t,"hourly ",a[k].mean(1)); print(t,"d shift",(b-a)[k].mean(1)); print(t,"d regr ",(r-a)[k].mean(1))
    pm=np.array([[wet[mon==m][:,j].mean() for j in range(len(z))] for m in range(1,13)]); al=lambda x:(x[0]*(1-pm)+x[1]*pm).mean(1); print("all hours daily-hourly",al(b)-al(a))
