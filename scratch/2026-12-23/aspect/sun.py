"""Sunlight per domain, WY2016: flat, as SUMMA uses aspect now (all sun dropped when the slope's cosine is 0), and direct beam scaled by hri."""
import netCDF4 as nc,numpy as np,glob,re,os,sys
r=np.radians
def clr(doy,hour,dt,slope,azi,lat):
    T=(hour-12)*np.pi/12; D1=dt*np.pi/12; s,a,l=r(slope),r(azi),r(lat); out=0
    LP=np.arcsin(np.sin(s)*np.cos(a)*np.cos(l)+np.cos(s)*np.sin(l))
    DDT=np.arctan(np.sin(a)*np.sin(s)/(np.cos(s)*np.cos(l)-np.cos(a)*np.sin(s)*np.sin(l)))
    def part(D,t,first):
        TD=np.arccos(np.clip(-np.tan(l)*np.tan(D),-1,1)); TP=np.arccos(np.clip(-np.tan(LP)*np.tan(D),-1,1))
        t1=np.maximum(np.maximum(t,-TP-DDT),-TD) if first else np.maximum(-TP-DDT,-TD)
        t2=np.minimum(np.minimum(t+D1,TD),TP-DDT)
        h=(np.sin(D)*np.sin(LP)*(t2-t1)+np.cos(D)*np.cos(LP)*(np.sin(t2+DDT)-np.sin(t1+DDT)))/(np.cos(s)*D1)
        return np.where(t2>t1,h,0)
    dec=lambda d:r(23.5)*np.sin((d-82)*2*np.pi/365)
    h=part(dec(doy),T,True); h=h+np.where(T+D1>np.pi,part(dec(doy+1),T-2*np.pi,False),0)
    return h,h*np.cos(s)
P={1:'land',2:'ice',3:'ice',4:'debris'}
for case in sys.argv[1:]:
    S=f'runs/{case}/summa_inputs/'; fp=open(f'runs/{case}/forcing_path.txt').read().strip() if os.path.exists(f'runs/{case}/forcing_path.txt') else None
    names=[l.strip().strip("'") for l in open(S+'forcingFileList.txt') if l.strip()]
    names=[n for n in names if re.search(r'_(2015-?1[0-2]|2016-?0[1-9])\.nc$',n)]
    at=nc.Dataset(S+'attributes.nc'); ids=at['hruId'][:]; lat=at['latitude'][:]; lon=at['longitude'][:]
    f=S+'coldState_cold.nc' if os.path.exists(S+'coldState_cold.nc') else S+'coldState.nc'
    c=nc.Dataset(f); g=lambda k:np.ma.filled(c[k][0],-9999.)
    ty,ar,sl,az=g('domType'),g('DOMarea'),g('DOMtan_slope'),g('DOMaspect')
    sw=[];tm=[]
    for n in names:
        d=nc.Dataset(os.path.join(fp,n)); t=d['time']; tm+=list(nc.num2date(t[:],t.units,only_use_cftime_datetimes=False)); sw.append(np.ma.filled(d['SWRadAtm'][:],np.nan)); fid=d['hruId'][:]
    sw=np.vstack(sw); tm=np.array(tm,'M8[s]'); dt=float((tm[1]-tm[0])/np.timedelta64(1,'h'))
    print('##',case,os.path.basename(f),len(names),'files dt',dt)
    for i,h in enumerate(ids):
        x=sw[:,list(fid).index(h)]
        lt=tm+np.timedelta64(int(lon[i]/360*86400),'s'); doy=(lt-lt.astype('M8[Y]')).astype('m8[D]').astype(int)+1
        hr=(lt-lt.astype('M8[D]'))/np.timedelta64(1,'h')-dt
        _,cz=clr(doy,hr,dt,0.,0.,lat[i]); F=.7*cz/(cz+.09)
        jja=np.isin(tm.astype('M8[M]').astype(int)%12,(5,6,7)); 
        for k in range(ty.shape[1]):
            if ty[i,k] not in P or ar[i,k]<=0 or az[i,k]<0: continue
            hs,cs=clr(doy,hr,dt,np.degrees(np.arctan(sl[i,k])),az[i,k],lat[i])
            flat=x*(cz>0); now=x*(cs>0); D=flat*F; full=flat-D+np.minimum(D*np.where(cz>0,hs/np.maximum(cz,1e-6),0),1367*hs)
            q=lambda y,m:100*(y[m].sum()/flat[m].sum()-1)
            al=np.ones(len(x),bool); mam=np.isin(tm.astype('M8[M]').astype(int)%12,(2,3,4))
            print(f'{h!s:>10} {P[ty[i,k]]:6} {ar[i,k]/1e6:7.2f}km2 az {az[i,k]:4.0f} slp {np.degrees(np.arctan(sl[i,k])):3.0f}  now% yr {q(now,al):6.1f} MAM {q(now,mam):6.1f} JJA {q(now,jja):6.1f} | hri% yr {q(full,al):6.1f} MAM {q(full,mam):6.1f} JJA {q(full,jja):6.1f}')
