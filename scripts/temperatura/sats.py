"""Datos in situ de la estación SATS (IEO): perfiles CTD por profundidad y boya AGL.

Imprime la temperatura media por mes y profundidad, la profundidad y el gradiente de la termoclina, la
validación de la celda de satélite contra la boya y la comparación costa–mar adentro.
Uso: python sats.py
"""
import warnings

warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
from scipy import stats

from lib import boya, ctd, satelite

print('######## PERFILES CTD (estación 7, 2007–2022) ########')
t, z, T = ctd()
print('perfiles por año', pd.Series(t.year).value_counts().sort_index().to_dict())
print('\nmedia por mes y profundidad (°C)')
res = {}
for d in [2, 5, 10, 15, 20, 25, 30, 40, 50, 75, 100]:
    res[d] = pd.Series(T[:, np.argmin(abs(z - d))]).groupby(t.month).mean()
print(pd.DataFrame(res).round(1))

filas = []
for k in range(len(t)):
    p, zz = T[k, :300], z[:300]
    ok = ~np.isnan(p)
    if ok.sum() < 100:
        continue
    g = np.convolve(np.gradient(p[ok], zz[ok]), np.ones(5) / 5, mode='same')
    i = np.argmin(g)
    filas.append((t[k].month, zz[ok][i], -g[i]))
tc = pd.DataFrame(filas, columns=['mes', 'z_termoclina', 'gradiente'])
print('\ntermoclina: profundidad del mayor gradiente y gradiente (°C/m), mediana por mes')
print(tc.groupby('mes').agg(z=('z_termoclina', 'median'), gradiente=('gradiente', 'median'), n=('mes', 'size')).round(2))

print('\n######## VALIDACIÓN: celda de satélite (43,875° N 3,775° O) contra la boya AGL a 3 m ########')
b = boya()
a = satelite('agl')
j = pd.concat([b.rename('boya'), a.rename('sat')], axis=1, sort=True).dropna()['2007-07-01':'2021-09-01']
d = j.sat - j.boya
print('días comparados', len(j), '| sesgo', round(d.mean(), 2), '| error típico', round(np.sqrt((d ** 2).mean()), 2),
      '| correlación', round(j.corr().iloc[0, 1], 3))
ma = j.groupby([j.index.year, j.index.month]).mean()
an = ma - ma.groupby(level=1).transform('mean')
print('correlación de anomalías mensuales', round(an.corr().iloc[0, 1], 3))
print('sesgo hasta 2016', round((j[:'2016'].sat - j[:'2016'].boya).mean(), 2), '| desde 2017', round((j['2017':].sat - j['2017':].boya).mean(), 2))
print('sesgo por mes', d.groupby(d.index.month).mean().round(2).to_dict())
jj = j['2008-01-01':'2020-12-31']
ya = jj.groupby(jj.index.year).mean()
for col in ['boya', 'sat']:
    r = stats.linregress(ya.index.values, ya[col].values)
    print('tendencia 2008–2020', col, round(r.slope * 10, 2), '±', round(r.stderr * 10, 2))

print('\n######## COSTA (Santander) FRENTE A MAR ADENTRO (boya AGL), 2007–2021, media mensual ########')
ag = a['2007':'2021']
sa = satelite('santander')['2007':'2021']
m1, m2 = ag.groupby(ag.index.month).mean(), sa.groupby(sa.index.month).mean()
print(pd.DataFrame({'mar_adentro': m1, 'costa': m2, 'diferencia': m1 - m2}).round(2).T.to_string())
