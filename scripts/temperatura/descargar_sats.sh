#!/bin/bash
# Descarga los datos de la estación SATS del IEO (SEANOE, doi 10.17882/107137, CC BY 4.0):
# perfiles CTD de la estación 7 (2007–2022) y boya AGL cada hora (2007–2021).
cd "$(dirname "$0")" || exit 1
mkdir -p datos/sats
curl -sSL -m 300 -o datos/sats/ctd.nc  https://www.seanoe.org/data/00960/107137/data/120324.nc
curl -sSL -m 300 -o datos/sats/boya.nc https://www.seanoe.org/data/00960/107137/data/120325.nc
