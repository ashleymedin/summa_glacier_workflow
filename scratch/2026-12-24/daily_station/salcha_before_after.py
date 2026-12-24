import glob,numpy as np,netCDF4 as n,datetime as D
from concurrent.futures import ProcessPoolExecutor
R="data/domain_SalchaValley/forcing/SUMMA_input/"
def rd(f):
    with n.Dataset(f) as d: 
        q=np.array(d["spechum"][:],float); t=np.array(d["airtemp"][:],float); p=np.array(d["pptrate"][:],float)*3600; pr=np.array(d["airpres"][:],float)
        e=q*pr/(.622+.378*q); rh=e/(611.2*np.exp(17.67*(t-273.15)/(t-29.65))); tc=t-273.15
        return tc.mean(0),p.sum(0),(p*(tc<1)).sum(0),np.maximum(tc,0).sum(0)/24,(rh>1.02).mean(),int(f[-5:-3]),np.isfinite(t).all()&np.isfinite(q).all(),tc.min(),tc.max()
if __name__=="__main__":
    np.set_printoptions(precision=1,suppress=True,linewidth=200)
    d=n.Dataset("data/domain_SalchaValley/settings/SUMMA/attributes.nc"); z=np.array(d["elevation"][:]); a=np.array(d["HRUarea"][:]); fz=sorted(glob.glob(R+"*.nc")); ids=np.array(n.Dataset(fz[0])["hruId"][:]); print("order same",(ids==np.array(d["hruId"][:])).all())
    bands=[z<500,(z>=500)&(z<850),z>=850]; out={}
    with ProcessPoolExecutor(5) as ex:
        for k,s in (("raw",""),("new","station_corrected/")):
            r=list(ex.map(rd,sorted(glob.glob(R+s+"Salcha*.nc")))); mo=np.array([x[5] for x in r]); print(k,len(r),"finite",all(x[6] for x in r),"min/max",min(x[7] for x in r),max(x[8] for x in r),"RH>1.02 share",np.mean([x[4] for x in r]))
            for i,nm in ((0,"T"),(1,"P"),(2,"snow"),(3,"PDD")): out[k,nm]=np.array([np.mean([x[i] for x,m in zip(r,mo) if m==q],0) for q in range(1,13)])
    for b,nm in zip(bands,("<500","500-850",">850")):
        w=a[b]/a[b].sum(); print(nm,"area share",a[b].sum()/a.sum())
        for k in ("raw","new"): print("  T",k,out[k,"T"][:,b]@w)
    for k in ("raw","new"):
        w=a/a.sum(); print(k,"mean T %.2f  P %.0f  snowfall %.0f mm/yr  degree-days %.0f, May %.0f"%((out[k,"T"]@w).mean(),(out[k,"P"]@w).sum(),(out[k,"snow"]@w).sum(),(out[k,"PDD"]@w).sum(),(out[k,"PDD"]@w)[4]))
        print("   slope K/km",np.array([1000*np.polyfit(z,out[k,"T"][m],1)[0] for m in range(12)]))
