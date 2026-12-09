# Cuaderno de inmersiones

Blog personal de buceo en el mar Cantábrico: inmersiones, zonas, fauna, flora y otros temas.
Hecho con [Astro](https://astro.build) y publicado en GitHub Pages.

## En local

```sh
npm install
npm run dev      # http://localhost:4321/cuaderno-de-Inmersiones/
npm run build    # genera el sitio en dist/
npm run check    # comprueba tipos y frontmatter
```

## Escribir

Cada entrada es un archivo Markdown en `src/content/`. El nombre del archivo es su dirección:
`src/content/zonas/playa-de-ostende.md` → `/zonas/playa-de-ostende/`.

### Inmersión — `src/content/inmersiones/`

```yaml
---
titulo: Inmersión en Ostende
resumen: Una frase para la tarjeta y la cabecera.
fecha: 2026-10-03
zona: playa-de-ostende         # nombre de archivo de una zona
profundidadMax: 10             # metros
duracion: 46                   # minutos
numero: 1                      # opcional: número de inmersión, sale en el sello
temperatura: 17                # opcional, °C
visibilidad: 8                 # opcional, metros
hora: "10:30"                   # opcional, HH:MM entre comillas
companero: Ana                  # opcional, compañero de inmersión
especies: [pulpo-comun, maragota]   # opcional: nombres de archivo de especies
perfil: [[0, 0], [2, 9], [30, 10], [43, 5], [46, 0]]   # opcional: perfil real, pares [minuto, metros]
---
```

Si no pones `perfil`, el perfil se dibuja a partir de `profundidadMax` y `duracion`: es orientativo y sale con línea
discontinua. Con `perfil` (la lista de puntos que exporta el ordenador de buceo, con los minutos crecientes) se
dibuja el real, con línea continua, en la ficha y en las tarjetas.

La ficha muestra `hora` y `companero` si los pones, y enlaza con la inmersión anterior y la siguiente. El índice
`/inmersiones/` agrupa por año y, si hay inmersiones en más de una zona, ofrece un filtro por zona.

### Logbook — `/logbook/`

Se genera solo, una línea por cada inmersión de `src/content/inmersiones/`, de la más antigua a la más
reciente: nº, día, hora, zona, tiempo, profundidad máxima, visibilidad, temperatura del agua y compañero.
Lo que falte en la inmersión sale como «—». Si no pones `numero`, el nº es el orden cronológico.

### Zona — `src/content/zonas/`

```yaml
---
nombre: Playa de Ostende
resumen: Una frase.
comunidad: Cantabria           # Galicia | Asturias | Cantabria | Euskadi
localidad: Castro Urdiales
coordenadas: { lat: 43.3891, lon: -3.2268 }   # grados decimales; oeste en negativo
profundidad: { min: 0, max: 15 }
acceso: costa                  # costa | barco
nivel: Todos los niveles       # opcional
fauna: [congrio, sepia]        # opcional: especies habituales aunque no las hayas anotado en una inmersión
---
```

La zona aparece en el mapa de `/zonas/`, y su página lista sola las inmersiones hechas allí y las especies vistas.
Las de `fauna` salen aparte, como «Fauna que se puede ver», salvo las que ya hayas visto.

Opcionalmente, una zona puede llevar un **mapa de detalle** (carta y ortofoto), por ejemplo para marcar anclas, pecios
o la ruta. Va en el frontmatter, bajo `mapa:`:

```yaml
mapa:
  titulo: Mapa de las anclas
  nota: De dónde salen las posiciones y con qué precisión.   # opcional, sale bajo el mapa
  puntos:                      # al menos uno; tipo: entrada | ancla | referencia (por defecto)
    - { nombre: Entrada, tipo: entrada, lat: 43.38912, lon: -3.22682, nota: Texto del globo }
  trazos:                      # opcional: líneas discontinuas, listas de [lat, lon]
    - { nombre: Ruta, puntos: [[43.3891, -3.2268], [43.3899, -3.2259]] }
  areas:                       # opcional: círculos de zona aproximada, radio en metros
    - { nombre: Zona, lat: 43.3905, lon: -3.2218, radio: 90 }
```

Para añadir una ancla localizada con GPS: un punto con `tipo: ancla`.

### Especie (fauna o flora) — `src/content/especies/`

```yaml
---
nombre: Pulpo común
cientifico: Octopus vulgaris
tipo: fauna                    # fauna | flora
grupo: Cefalópodos
resumen: Una frase.
profundidad: { min: 0, max: 40 }   # opcional: franja donde la encuentras
nombresPopulares: [Choco, Jibia]   # opcional
tamano: 15–30 cm; hasta 45 cm      # opcional
peligro: Espinas venenosas         # opcional: sale como aviso en la ficha y la tarjeta
estado: Preocupación menor (UICN)  # opcional: con su fuente
relacionadas: [pulpo-comun]        # opcional: salen como «Ver también»
---
```

La ficha lista sola las zonas que declaran la especie en su `fauna` y las inmersiones donde la anotaste. Con diez
fichas o más, el índice añade filtros por grupo y por «Con peligro».

### Tema — `src/content/temas/`

Para todo lo demás: equipo, técnica, historia, fotografía…

```yaml
---
titulo: Por qué el Cantábrico es verde
resumen: Una frase.
fecha: 2026-10-10
etiquetas: [luz, agua]         # opcional
---
```

Cada etiqueta enlaza a su página con los temas que la comparten, y el tema muestra su tiempo de lectura, un índice
lateral si tiene tres secciones (`##`) o más, y hasta dos temas relacionados por etiquetas en común.

### Texto largo

- Las tablas de Markdown se desplazan dentro de su caja si no caben. Para alinear una columna de cifras a la derecha,
  `---:` en la fila de guiones (`| --- | ---: |`).
- Cada `##` y `###` lleva un enlace a su sección (aparece al pasar el ratón), y una sección `## Fuentes` sale con
  letra más pequeña.
- Una fórmula en su propia línea: `<p class="formula"><var>I</var> = <var>I</var><sub>0</sub> · e<sup>−<var>a</var>·<var>z</var></sup></p>`.
- Un gráfico dentro del texto: `<figure class="grafico"><div class="lienzo"><svg viewBox="…">…</svg></div><figcaption>…</figcaption></figure>`,
  en una sola pieza sin líneas en blanco (Markdown corta el HTML en cada una). Dentro del SVG, las clases `rejilla`,
  `eje`, `banda`, `linea`, `linea-roja`, `guia`, `punto`, `punto-rojo`, `t-mar` y `t-roja` de `global.css` dan los
  colores; el gráfico mantiene un ancho mínimo y se desplaza en pantallas estrechas.

### Cifras con datos

El tema de la temperatura del Cantábrico sale de datos descargados y analizados con los scripts de
`scripts/temperatura/` (ver su `README.md`), que regeneran las tablas y los gráficos.

### Fotos

Guarda la foto junto al archivo Markdown (o en una subcarpeta) y enlázala con ruta relativa. Astro la
redimensiona y la convierte a WebP al compilar, así que puedes subir el original.

- Foto principal, en el frontmatter de cualquier tipo de entrada:

  ```yaml
  imagen: { src: ./pulpo-comun.jpg, alt: Pulpo asomado a su guarida }
  ```

- Fotos dentro del texto: `![Pulpo asomado a su guarida](./pulpo-comun.jpg)`

### Enlaces entre páginas

Dentro del texto usa rutas relativas, porque el sitio vive en una subcarpeta:
`[pulpo](../../especies/pulpo-comun/)`.

Si el frontmatter cita una zona o una especie que no existe, la compilación falla y dice cuál es.

## Publicar

1. El repositorio tiene que ser **público** (GitHub Pages en repositorios privados requiere un plan de pago).
2. En GitHub: **Settings → Pages → Source: GitHub Actions**.
3. Cada `git push` a `main` compila y publica con `.github/workflows/deploy.yml` en
   <https://vthot4.github.io/cuaderno-de-Inmersiones/>.

Con dominio propio: en `astro.config.mjs` cambia `site`, elimina `base`, y crea `public/CNAME` con el dominio. Ahí
mismo, `redirects` lleva la dirección antigua del ocle (`/especies/gelidium`) con la base escrita a mano: ajústala
también, o bórrala si ya nadie enlaza la vieja.

## Dónde tocar

| Qué | Dónde |
| --- | --- |
| Título, descripción y menú | `src/lib/sitio.ts` |
| Texto de la portada y cotas de cada tramo | `src/pages/index.astro` |
| Colores y tipografías | `src/styles/global.css` (variables de `:root`) |
| Campos de cada tipo de entrada | `src/content.config.ts` |

## Lo que se genera solo

- `/rss.xml`: inmersiones y temas, de lo más reciente a lo más antiguo.
- `/sitemap.xml` y `/robots.txt` (este último, en `public/`, con la dirección del sitio escrita a mano: cámbiala si
  cambia el dominio).
- `public/og.png`: la imagen que sale al compartir un enlace (1200 × 630).
- Una página por etiqueta de los temas (`/temas/etiqueta/<etiqueta>/`) y datos estructurados (schema.org) en los temas
  (`Article`) y en las especies (`Taxon`).
