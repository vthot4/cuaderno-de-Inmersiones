#!/bin/bash
# Descarga la temperatura diaria del mar (NOAA Coral Reef Watch, CoralTemp v3.1, 5 km) de una celda,
# en trozos semestrales, a datos/satelite/<punto>/<año>-<1|2>.csv. Los trozos ya descargados se saltan.
#
# Uso: ./descargar_satelite.sh [punto...]      (sin argumentos, todos)
# Variables: INICIO (año, 2006), FIN (fecha, 2026-12-07), DESTINO (datos/satelite)
#
# El servidor a veces tarda o devuelve error: cada trozo se reintenta hasta 8 veces.
# Las longitudes van en grados este, de 0 a 360 (356,775 = 3,225° O).
cd "$(dirname "$0")" || exit 1
INICIO=${INICIO:-2006}
FIN=${FIN:-2026-12-07}
DESTINO=${DESTINO:-datos/satelite}

declare -A LAT=([castro]=43.425 [santander]=43.525 [llanes]=43.475 [agl]=43.875)
declare -A LON=([castro]=356.775 [santander]=356.225 [llanes]=355.275 [agl]=356.225)
PUNTOS=("$@"); [ ${#PUNTOS[@]} -eq 0 ] && PUNTOS=(castro santander llanes agl)

for n in "${PUNTOS[@]}"; do
  lat=${LAT[$n]}; lon=${LON[$n]}
  [ -z "$lat" ] && { echo "punto desconocido: $n" >&2; exit 1; }
  mkdir -p "$DESTINO/$n"
  for y in $(seq "$INICIO" "${FIN:0:4}"); do
    for h in 1 2; do
      f=$DESTINO/$n/$y-$h.csv
      [ -s "$f" ] && continue
      if [ $h = 1 ]; then a=$y-01-01; b=$y-06-30; else a=$y-07-01; b=$y-12-31; fi
      [[ "$a" > "$FIN" ]] && continue
      [[ "$b" > "$FIN" ]] && b=$FIN
      for try in $(seq 1 8); do
        curl -g -sS -m 25 -o "$f.tmp" "https://oceanwatch.pifsc.noaa.gov/erddap/griddap/CRW_sst_v3_1.csv?analysed_sst%5B(${a}T12:00:00Z):1:(${b}T12:00:00Z)%5D%5B($lat)%5D%5B($lon)%5D" 2>/dev/null \
          && head -c 5 "$f.tmp" | grep -q time && mv "$f.tmp" "$f" && break
        sleep 2
      done
      [ -s "$f" ] || { echo "FALLÓ $n $y-$h" >&2; rm -f "$f.tmp"; continue; }
      echo "$n $y-$h $(wc -l < "$f") líneas"
    done
  done
done
