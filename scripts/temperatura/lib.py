"""Lectura de los datos descargados. Todas las rutas salen de la carpeta de este archivo."""
import glob
from pathlib import Path

import h5netcdf
import numpy as np
import pandas as pd

DATOS = Path(__file__).parent / 'datos'
MES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
AB = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']


def satelite(punto):
    """Serie diaria de temperatura del agua (°C) de una celda CoralTemp, indexada por fecha."""
    ficheros = sorted(glob.glob(str(DATOS / 'satelite' / punto / '*.csv')))
    d = pd.concat(pd.read_csv(f, skiprows=[1]) for f in ficheros)
    d['t'] = pd.to_datetime(d['time']).dt.tz_localize(None).dt.normalize()
    s = d.set_index('t')['analysed_sst'].sort_index()
    return s[~s.index.duplicated()]


def _tiempo(f):
    return pd.to_datetime(np.array(f['TIME'][:]), unit='D', origin='1950-01-01')


def ctd():
    """Perfiles CTD de SATS: (fechas, profundidades en m, temperatura [perfil, profundidad]) con control de calidad."""
    f = h5netcdf.File(DATOS / 'sats' / 'ctd.nc', 'r')
    t = _tiempo(f)
    z = np.array(f['DEPTH'][:])
    T = np.array(f['TEMP'][:], dtype=float)
    q = np.array(f['TEMP_QC'][:])
    T[(q != 1) & (q != 2)] = np.nan
    T[T > 40] = np.nan
    return t, z, T


def boya():
    """Media diaria de la temperatura de la boya AGL a 3 m (°C), solo datos con calidad 1."""
    f = h5netcdf.File(DATOS / 'sats' / 'boya.nc', 'r')
    t = _tiempo(f).round('min')
    T = np.array(f['TEMP'][0, :], dtype=float)
    q = np.array(f['TEMP_QC'][0, :])
    s = pd.Series(T, index=t)
    s[q != 1] = np.nan
    s[(s < 5) | (s > 30)] = np.nan
    return s.resample('D').mean()
