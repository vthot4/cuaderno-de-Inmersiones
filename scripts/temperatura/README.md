# Temperatura del Cantábrico: datos y cifras

Scripts que descargan los datos y calculan las cifras, las tablas y los gráficos de
`src/content/temas/temperatura-del-cantabrico.md`. No forman parte de la web: no los usa Astro.

## Preparar

```sh
cd scripts/temperatura
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
```

Los datos van a `datos/` (ignorada por git): unos 16 MB.

## Descargar

```sh
./descargar_satelite.sh            # las 4 celdas; unos 10 min, el servidor es lento
./descargar_satelite.sh castro     # solo una
./descargar_sats.sh                # perfiles CTD y boya AGL del IEO (SEANOE)
```

`descargar_satelite.sh` guarda trozos semestrales en `datos/satelite/<celda>/` y salta los ya descargados. Variables:
`INICIO` (año, por defecto 2006), `FIN` (fecha, por defecto 2026-12-07) y `DESTINO`. Para actualizar la serie, sube
`FIN` y vuelve a ejecutarlo: el último trozo, que quedó incompleto, hay que borrarlo antes (`rm datos/satelite/*/2026-2.csv`).

| Celda | Latitud N | Longitud O | Para qué |
| --- | ---: | ---: | --- |
| `castro` | 43,425° | 3,225° | Serie principal, 4 km al norte de Playa de Ostende |
| `santander` | 43,525° | 3,775° | Comparación de oeste a este y de costa a mar adentro |
| `llanes` | 43,475° | 4,725° | Comparación de oeste a este |
| `agl` | 43,875° | 3,775° | Validación contra la boya AGL |

Fuente: NOAA Coral Reef Watch, *CoralTemp* v3.1, servido por el ERDDAP de NOAA PIFSC (`CRW_sst_v3_1`). Es una
temperatura nocturna del agua superficial, en celdas de 5 km. Las longitudes del script van en grados este de 0 a 360.

## Calcular

```sh
.venv/bin/python analisis.py          # climatología, décadas, tendencias, extremos, olas de calor, 2026, gradiente
.venv/bin/python sats.py              # perfiles por profundidad, termoclina, validación contra la boya
.venv/bin/python generar_piezas.py    # tablas y gráficos del artículo en datos/piezas/
```

`analisis.py` y `sats.py` imprimen por pantalla las cifras que cita el texto. `generar_piezas.py` escribe las
tablas (`T1`–`T6`) y los gráficos SVG (`S1`, `S2`) en `datos/piezas/*.md`, listas para pegar en el artículo:

| Pieza | Contenido |
| --- | --- |
| `T1` | Media mensual 2006–2025 y mes más frío y más cálido |
| `T2` | Registro año por mes, con la fila de 2026 |
| `T3` | Décadas 2006–2015 y 2016–2025, y tendencia por mes |
| `T4` | Días a 22, 20, 18 y 12 °C, y máxima y mínima del año |
| `T5` | Temperatura por mes y profundidad (perfiles CTD) |
| `T6` | Febrero, agosto y media anual en las tres celdas |
| `S1` | Gráfico del ciclo anual con 2026 |
| `S2` | Gráfico de la media anual con la recta de tendencia |

Con los datos descargados el 9 de diciembre de 2026, las piezas salen idénticas a las del artículo.

## Notas

- Las olas de calor marinas siguen a Hobday et al. (2016) (al menos 5 días sobre el percentil 90, con huecos de hasta
  2 días), con la climatología de 2006–2025 como referencia: son 20 años, no los 30 habituales.
- Cada ejecución de `analisis.py` toma los años 2006–2025 como «los 20 años» y 2026 aparte. Si cambia el año de cierre,
  hay que tocar esos rangos en los tres scripts.
- Los datos de SATS son de uso libre (CC BY 4.0): citar Somavilla et al. (2025), doi 10.17882/107137.
