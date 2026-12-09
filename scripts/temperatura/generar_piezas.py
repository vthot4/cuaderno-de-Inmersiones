"""Genera las tablas (T1–T6) y los gráficos SVG (S1, S2) del artículo en datos/piezas/*.md.
Uso: python generar_piezas.py
"""
import warnings; warnings.filterwarnings('ignore')
import json
from lib import *
from lib import satelite as load
from scipy import stats
MES=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
AB=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
def f1(x): return f'{x:.1f}'.replace('.',',')
def f2(x): return f'{x:.2f}'.replace('.',',')
def sg(x,n=2): return ('+' if x>=0 else '−')+f'{abs(x):.{n}f}'.replace('.',',')
c=load('castro'); c20=c['2006':'2025']
M=c20.groupby([c20.index.year,c20.index.month]).mean().unstack()
A=c20.groupby(c20.index.year).mean()
out={}
# T1 climatología mensual
rows=['| Mes | Media 2006–2025 | Más frío (año) | Más cálido (año) |','| --- | ---: | ---: | ---: |']
for m in range(1,13):
    col=M[m]; rows.append(f'| {MES[m-1]} | {f1(col.mean())} °C | {f1(col.min())} °C ({col.idxmin()}) | {f1(col.max())} °C ({col.idxmax()}) |')
out['T1']='\n'.join(rows)
# T2 registro
rows=['| Año | '+' | '.join(AB)+' | Año |','| --- '+'| ---: '*13+'|']
for y in range(2006,2026):
    rows.append(f'| {y} | '+' | '.join(f1(M.loc[y,m]) for m in range(1,13))+f' | {f1(A[y])} |')
rows.append('| Media | '+' | '.join(f1(M[m].mean()) for m in range(1,13))+f' | {f1(A.mean())} |')
c26=c['2026']; M26=c26.groupby(c26.index.month).mean()
rows.append('| 2026 | '+' | '.join(f1(M26[m]) for m in range(1,12))+f' | {f1(M26[12])}* | — |')
out['T2']='\n'.join(rows)
# T3 décadas
def ols(x,y):
    r=stats.linregress(x,y); return r.slope*10, r.stderr*10, r.pvalue
a=M.loc[2006:2015].mean(); b=M.loc[2016:2025].mean()
rows=['| Mes | 2006–2015 | 2016–2025 | Diferencia | Tendencia por década |','| --- | ---: | ---: | ---: | ---: |']
for m in range(1,13):
    s,se,p=ols(M.index.values,M[m].values)
    rows.append(f'| {MES[m-1]} | {f1(a[m])} °C | {f1(b[m])} °C | {sg(b[m]-a[m],1)} °C | {sg(s,2)} ± {f2(se)} °C |')
s,se,p=ols(A.index.values,A.values)
rows.append(f'| **Año** | **{f1(A.loc[2006:2015].mean())} °C** | **{f1(A.loc[2016:2025].mean())} °C** | **{sg(A.loc[2016:2025].mean()-A.loc[2006:2015].mean(),1)} °C** | **{sg(s,2)} ± {f2(se)} °C** |')
out['T3']='\n'.join(rows); out['trend_year']=(s,se,p)
# T4 extremos
yr=c20.index.year
dd=pd.DataFrame({'max':c20.groupby(yr).max(),'min':c20.groupby(yr).min(),'d22':(c20>=22).groupby(yr).sum(),'d20':(c20>=20).groupby(yr).sum(),'d18':(c20>=18).groupby(yr).sum(),'d12':(c20<=12).groupby(yr).sum()})
d26=dict(max=c26.max(),min=c26.min(),d22=(c26>=22).sum(),d20=(c26>=20).sum(),d18=(c26>=18).sum(),d12=(c26<=12).sum())
def r(col,fmt=f1): return fmt(dd[col].loc[2006:2015].mean()), fmt(dd[col].loc[2016:2025].mean())
rows=['| Por año, en media | 2006–2015 | 2016–2025 | 2026 (hasta el 7 de dic.) |','| --- | ---: | ---: | ---: |']
for lab,col,fm in [('Días a 22 °C o más','d22',f1),('Días a 20 °C o más','d20',f1),('Días a 18 °C o más','d18',f1),('Días a 12 °C o menos','d12',f1)]:
    x,y=r(col); rows.append(f'| {lab} | {x} | {y} | {int(d26[col])} |')
x,y=r('max'); rows.append(f'| Máxima diaria del año | {x} °C | {y} °C | {f1(d26["max"])} °C |')
x,y=r('min'); rows.append(f'| Mínima diaria del año | {x} °C | {y} °C | {f1(d26["min"])} °C |')
out['T4']='\n'.join(rows)
# gradiente
rows=['| Punto | Febrero | Agosto | Diferencia | Media anual |','| --- | ---: | ---: | ---: | ---: |']
for lab,n in [('Frente a Llanes','llanes'),('Frente a Santander','santander'),('Frente a Castro Urdiales','castro')]:
    s=load(n)['2006':'2025']; mm=s.groupby([s.index.year,s.index.month]).mean().unstack().mean()
    rows.append(f'| {lab} | {f1(mm[2])} °C | {f1(mm[8])} °C | {f1(mm[8]-mm[2])} °C | {f1(mm.mean())} °C |')
out['T6']='\n'.join(rows)
# T5 profundidad SATS
t,z,T=ctd()
res={}
for d in [5,10,20,30,50]:
    i=np.argmin(abs(z-d)); res[d]=pd.Series(T[:,i]).groupby(t.month).mean()
rows=['| Mes | 5 m | 10 m | 20 m | 30 m | 50 m |','| --- | ---: | ---: | ---: | ---: | ---: |']
for m in range(1,13):
    rows.append(f'| {MES[m-1]} | '+' | '.join(f1(res[d][m]) for d in [5,10,20,30,50])+' |')
out['T5']='\n'.join(rows)
# SVG 1: ciclo anual
W,H=640,340; L,R,Tp,B=46,16,18,34
def X(i): return L+(W-L-R)*(i+0.5)/12
y0,y1=11,25
def Y(v): return Tp+(H-Tp-B)*(1-(v-y0)/(y1-y0))
g=[]
for v in range(12,25,2):
    g.append(f'<line class="rejilla" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end">{v}</text>')
mx=[M[m].max() for m in range(1,13)]; mn=[M[m].min() for m in range(1,13)]; me=[M[m].mean() for m in range(1,13)]
poly=' '.join(f'{X(i):.1f},{Y(mx[i]):.1f}' for i in range(12))+' '+' '.join(f'{X(i):.1f},{Y(mn[i]):.1f}' for i in range(11,-1,-1))
g.append(f'<polygon class="banda" points="{poly}"/>')
g.append('<polyline class="linea" points="'+' '.join(f'{X(i):.1f},{Y(me[i]):.1f}' for i in range(12))+'"/>')
for i in range(12): g.append(f'<circle class="punto" cx="{X(i):.1f}" cy="{Y(me[i]):.1f}" r="3.2"/>')
p26=[M26[m] for m in range(1,12)]
g.append('<polyline class="linea-roja" points="'+' '.join(f'{X(i):.1f},{Y(p26[i]):.1f}' for i in range(11))+'"/>')
for i in range(11): g.append(f'<circle class="punto-rojo" cx="{X(i):.1f}" cy="{Y(p26[i]):.1f}" r="3"/>')
for i,m in enumerate(AB): g.append(f'<text x="{X(i):.1f}" y="{H-12}" text-anchor="middle">{m}</text>')
g.append(f'<line class="eje" x1="{L}" x2="{W-R}" y1="{Y(y0):.1f}" y2="{Y(y0):.1f}"/>')
g.append(f'<text x="{L-34}" y="{Tp-4}" text-anchor="start">°C</text>')
lx=L+14; ly=Tp+14
g.append(f'<line class="linea" x1="{lx}" x2="{lx+26}" y1="{ly}" y2="{ly}"/><text x="{lx+34}" y="{ly+4}">media 2006–2025</text>')
g.append(f'<rect class="banda" x="{lx}" y="{ly+14}" width="26" height="10"/><text x="{lx+34}" y="{ly+23}">del año más frío al más cálido</text>')
g.append(f'<line class="linea-roja" x1="{lx}" x2="{lx+26}" y1="{ly+42}" y2="{ly+42}"/><text x="{lx+34}" y="{ly+46}">2026, hasta noviembre</text>')
out['S1']=(f'<figure class="grafico"><div class="lienzo"><svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="g1t g1d"><title id="g1t">Temperatura media mensual del mar frente a Castro Urdiales</title><desc id="g1d">Media mensual 2006–2025 con la banda entre el mes más frío y el más cálido de cada mes, y la serie de 2026. El mínimo está en febrero y marzo, con 12,5 °C, y el máximo en agosto, con 21,8 °C; en 2026 el verano queda por encima de la banda.</desc>'
 +''.join(g)+'</svg></div><figcaption>Temperatura media mensual del agua superficial frente a Castro Urdiales, 2006–2025, y 2026 hasta noviembre.</figcaption></figure>')
# SVG 2: media anual
W2,H2=640,320; L2,R2,T2,B2=46,16,18,34
ya0,ya1=15.6,17.7
yrs=list(range(2006,2026))
def X2(y): return L2+(W2-L2-R2)*(y-2006+0.5)/20
def Y2(v): return T2+(H2-T2-B2)*(1-(v-ya0)/(ya1-ya0))
g=[]
for v in [16.0,16.5,17.0,17.5]:
    g.append(f'<line class="rejilla" x1="{L2}" x2="{W2-R2}" y1="{Y2(v):.1f}" y2="{Y2(v):.1f}"/><text x="{L2-8}" y="{Y2(v)+4:.1f}" text-anchor="end">{f1(v)}</text>')
g.append('<polyline class="linea" points="'+' '.join(f'{X2(y):.1f},{Y2(A[y]):.1f}' for y in yrs)+'"/>')
for y in yrs: g.append(f'<circle class="punto" cx="{X2(y):.1f}" cy="{Y2(A[y]):.1f}" r="3.4"/>')
s_,se_,p_=ols(A.index.values,A.values); r_=stats.linregress(A.index.values,A.values)
g.append(f'<line class="guia" x1="{X2(2006):.1f}" x2="{X2(2025):.1f}" y1="{Y2(r_.intercept+r_.slope*2006):.1f}" y2="{Y2(r_.intercept+r_.slope*2025):.1f}"/>')
for y in [2006,2010,2015,2020,2025]: g.append(f'<text x="{X2(y):.1f}" y="{H2-12}" text-anchor="middle">{y}</text>')
g.append(f'<line class="eje" x1="{L2}" x2="{W2-R2}" y1="{Y2(ya0):.1f}" y2="{Y2(ya0):.1f}"/>')
g.append(f'<text x="{L2-34}" y="{T2-4}" text-anchor="start">°C</text>')
g.append(f'<text class="t-mar" x="{X2(2023):.1f}" y="{Y2(A[2023])-9:.1f}" text-anchor="middle">{f2(A[2023])}</text>')
g.append(f'<text class="t-mar" x="{X2(2006)+8:.1f}" y="{Y2(A[2006])-6:.1f}" text-anchor="start">{f2(A[2006])}</text>')
g.append(f'<text class="t-mar" x="{X2(2007):.1f}" y="{Y2(A[2007])+20:.1f}" text-anchor="middle">{f2(A[2007])}</text>')
out['S2']=(f'<figure class="grafico"><div class="lienzo"><svg viewBox="0 0 {W2} {H2}" role="img" aria-labelledby="g2t g2d"><title id="g2t">Temperatura media anual del mar frente a Castro Urdiales, 2006–2025</title><desc id="g2d">Media anual del agua superficial de 2006 a 2025, con una recta de tendencia de {sg(s_,2)} grados por década. El año más cálido es 2023, con {f2(A[2023])} grados, y el más frío 2007, con {f2(A[2007])}.</desc>'
 +''.join(g)+f'</svg></div><figcaption>Media anual de la temperatura del agua superficial frente a Castro Urdiales. Línea discontinua: recta de ajuste, {sg(s_,2)} ± {f2(se_)} °C por década.</figcaption></figure>')
import sys
sal=DATOS/'piezas'; sal.mkdir(exist_ok=True)
for k in ['T1','T2','T3','T4','T5','T6','S1','S2']:
    (sal/f'{k}.md').write_text(out[k]+'\n')
print('Piezas escritas en',sal)
