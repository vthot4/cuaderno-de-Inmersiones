"""Análisis de la serie de satélite de Castro Urdiales (y de las celdas de Santander y Llanes).

Imprime las cifras que usa el artículo «La temperatura del Cantábrico, 20 años de registro»:
climatología mensual, medias anuales, décadas, tendencias, extremos, olas de calor marinas, 2026 y gradiente
oeste–este. Uso: python analisis.py
"""
import warnings

warnings.filterwarnings('ignore')
from scipy import stats

from lib import *

print('\n######## 1. CLIMATOLOGÍA, DÉCADAS, TENDENCIAS Y EXTREMOS ########')
MES = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
def ols(x,y):
    r=stats.linregress(x,y); return r.slope*10, r.stderr*10, r.pvalue
S={n:satelite(n) for n in ['castro','santander','llanes']}
c=S['castro']; print('castro',c.index.min(),c.index.max(),len(c))
c20=c['2006':'2025']
yr=c20.index.year; mo=c20.index.month
M=c20.groupby([yr,mo]).mean().unstack()   # año x mes
print('\n== CLIMATOLOGÍA MENSUAL Castro 2006-2025')
cl=pd.DataFrame({'media':M.mean(),'sd':M.std(),'min':M.min(),'añomin':M.idxmin(),'max':M.max(),'añomax':M.idxmax()})
cl.index=MES; print(cl.round(2))
# diaria: min y max medios por mes
dmin=c20.groupby([yr,mo]).min().unstack().mean(); dmax=c20.groupby([yr,mo]).max().unstack().mean()
print('min diario medio por mes',dmin.round(1).tolist()); print('max diario medio por mes',dmax.round(1).tolist())
print('anual media',M.mean().mean().round(2))
A=c20.groupby(yr).mean(); print('\n== MEDIA ANUAL'); print(A.round(2).to_dict())
print('tendencia anual', [round(v,3) for v in ols(A.index.values,A.values)])
print('\n== DÉCADAS'); a=M.loc[2006:2015].mean(); b=M.loc[2016:2025].mean()
print(pd.DataFrame({'2006-15':a,'2016-25':b,'dif':b-a},index=range(1,13)).round(2).T)
print('anual', A.loc[2006:2015].mean().round(2), A.loc[2016:2025].mean().round(2))
print('\n== TENDENCIA POR MES (°C/década, ±SE, p)')
for m in range(1,13):
    s,se,p=ols(M.index.values,M[m].values); print(MES[m-1], round(s,2), round(se,2), round(p,3))
# estaciones
sea={'invierno(dic-feb)':[12,1,2],'primavera(mar-may)':[3,4,5],'verano(jun-ago)':[6,7,8],'otoño(sep-nov)':[9,10,11]}
for k,v in sea.items():
    ser=M[v].mean(axis=1); s,se,p=ols(ser.index.values,ser.values); print(k, round(ser.mean(),2), round(s,2), round(se,2), round(p,3))
print('\n== EXTREMOS por año')
dd=pd.DataFrame({'max':c20.groupby(yr).max(),'fmax':c20.groupby(yr).idxmax().dt.strftime('%m-%d'),'min':c20.groupby(yr).min(),'fmin':c20.groupby(yr).idxmin().dt.strftime('%m-%d'),
 'd>=20':(c20>=20).groupby(yr).sum(),'d>=22':(c20>=22).groupby(yr).sum(),'d>=18':(c20>=18).groupby(yr).sum(),'d<=12':(c20<=12).groupby(yr).sum(),'d<=11':(c20<=11).groupby(yr).sum()})
print(dd)
for col in ['d>=18','d>=20','d>=22','d<=12','max','min']:
    s,se,p=ols(dd.index.values,dd[col].values.astype(float)); print(col,'tend/década',round(s,2),round(se,2),round(p,3),'media 06-15',dd[col].loc[2006:2015].mean().round(1),'16-25',dd[col].loc[2016:2025].mean().round(1))
print('max absoluto',c20.max(),c20.idxmax(),'min absoluto',c20.min(),c20.idxmin())
# 2026
c26=c['2026']; M26=c26.groupby(c26.index.month).mean()
print('\n== 2026 vs clima 2006-2025'); print(pd.DataFrame({'2026':M26,'clima':M.mean().values[:len(M26)] if False else M.mean().reindex(M26.index),'anom':M26-M.mean().reindex(M26.index)}).round(2).T)
print(c['2026-11-25':])
print('rango de fechas dive 2026-10-03', c['2026-10-01':'2026-10-05'].round(2).tolist(), 'dive 2026-12-08', c['2026-12-04':].round(2).tolist())
# gradiente
print('\n== CLIMATOLOGÍA POR PUNTO (media 2006-2025)')
rows={}
for n,s in S.items():
    s=s['2006':'2025']; mm=s.groupby([s.index.year,s.index.month]).mean().unstack()
    rows[n]=mm.mean().round(2).tolist()+[round(mm.mean().mean(),2), round(s.groupby(s.index.year).mean().pipe(lambda z: ols(z.index.values,z.values)[0]),2)]
print(pd.DataFrame(rows,index=MES+['anual','tend']).T)

print('\n######## 2. 2026, OLAS DE CALOR MARINAS Y GRADIENTE ########')
MES = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
c=satelite('castro'); c20=c['2006':'2025']
M=c20.groupby([c20.index.year,c20.index.month]).mean().unstack()
# 2026 completo
c26=c['2026']; M26=c26.groupby(c26.index.month).mean()
print(pd.DataFrame({'2026':M26.round(2),'clima':M.mean().round(2).values[:12],'anom':(M26-M.mean().values[:12]).round(2)}).T.to_string())
# ranking mensual de 2026 entre 21 años
allM=c.groupby([c.index.year,c.index.month]).mean().unstack()
for m in range(1,12):
    col=allM[m].dropna(); r=(col.rank(ascending=False)[2026]); print(MES[m-1],'2026 puesto',int(r),'de',len(col), end=' | ')
print()
# MHW Hobday: clima diaria con ventana 11 d, p90, suavizado 31 d, base 2006-2025
d=c['2006':'2025'].copy(); idx=d.index
doy=idx.dayofyear.where(~((idx.month==12)&(idx.day==31)&idx.is_leap_year) ,365)
# tratar 29-feb: dejarlo
doy=np.minimum(idx.dayofyear,366)
df=pd.DataFrame({'t':d.values,'doy':doy},index=idx)
clim=np.zeros(367); thr=np.zeros(367)
for k in range(1,367):
    win=[((k-1+j)%366)+1 for j in range(-5,6)]
    v=df.t[df.doy.isin(win)]
    clim[k]=v.mean(); thr[k]=np.percentile(v,90)
def smooth(a):
    x=a[1:]; n=len(x); ext=np.concatenate([x[-15:],x,x[:15]]); s=np.convolve(ext,np.ones(31)/31,mode='valid'); return np.concatenate([[np.nan],s])
clim=smooth(clim); thr=smooth(thr)
def mhw(series):
    doy=np.minimum(series.index.dayofyear,366)
    hot=(series.values>thr[doy])
    s=pd.Series(hot,index=series.index)
    # eventos >=5 días, unir huecos <=2
    ev=[];i=0;n=len(s);h=s.values
    start=None
    runs=[]
    while i<n:
        if h[i]:
            j=i
            while j+1<n and h[j+1]: j+=1
            runs.append([i,j]); i=j+1
        else: i+=1
    runs=[r for r in runs if r[1]-r[0]+1>=5]
    merged=[]
    for r in runs:
        if merged and r[0]-merged[-1][1]-1<=2: merged[-1][1]=r[1]
        else: merged.append(r)
    out=[]
    for a,b in merged:
        seg=series.iloc[a:b+1]; an=seg.values-clim[np.minimum(seg.index.dayofyear,366)]
        out.append((seg.index[0],seg.index[-1],b-a+1,an.max(),an.mean()))
    return pd.DataFrame(out,columns=['ini','fin','dur','imax','imedia'])
e=mhw(d)
e['y']=e.ini.dt.year
print(e.round(2).to_string())
per=e.groupby('y').agg(n=('dur','size'),dias=('dur','sum'))
per=per.reindex(range(2006,2026),fill_value=0); print(per.T.to_string())
print('dias MHW 06-15',per.dias.loc[2006:2015].sum(),'16-25',per.dias.loc[2016:2025].sum(), 'eventos', per.n.loc[2006:2015].sum(), per.n.loc[2016:2025].sum())
# 2026 con umbral
d26=c['2026-01-01':]; e26=mhw(d26); print('2026'); print(e26.round(2).to_string()); print('dias',e26.dur.sum())
print('p90 verano',thr[200].round(2),thr[230].round(2),'clima',clim[200].round(2),clim[230].round(2))
# Amplitud y gradiente
for n in ['castro','santander','llanes']:
    s=satelite(n)['2006':'2025']; mm=s.groupby([s.index.year,s.index.month]).mean().unstack().mean()
    print(n,'amplitud ago-feb',round(mm[8]-mm[2],2),'ago',round(mm[8],2),'feb',round(mm[2],2))

print('\n######## 3. SENSIBILIDAD DE LA TENDENCIA A LA VENTANA ########')
c20 = satelite('castro')['2006':'2025']
A = c20.groupby(c20.index.year).mean()
for a, b in [(2006, 2025), (2007, 2025), (2006, 2022), (2007, 2022), (2008, 2023), (2010, 2025)]:
    s = A.loc[a:b]
    r = stats.linregress(s.index.values, s.values)
    print(a, b, round(r.slope * 10, 2), round(r.stderr * 10, 2))
print('Theil-Sen', round(stats.theilslopes(A.values, A.index.values)[0] * 10, 2))
for n in ['llanes', 'santander', 'castro']:
    s = satelite(n)['2006':'2025']
    a = s.groupby(s.index.year).mean()
    r = stats.linregress(a.index.values, a.values)
    print(n, 'tendencia anual por década', round(r.slope * 10, 2), '±', round(r.stderr * 10, 2), 'media', round(a.mean(), 2))
