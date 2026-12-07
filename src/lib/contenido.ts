import { getCollection, getEntry, type CollectionEntry } from 'astro:content';

const porFecha = <T extends { data: { fecha: Date } }>(a: T, b: T) =>
  b.data.fecha.valueOf() - a.data.fecha.valueOf();

const porNombre = <T extends { data: { nombre: string } }>(a: T, b: T) =>
  a.data.nombre.localeCompare(b.data.nombre, 'es');

export const inmersionesRecientes = async () => (await getCollection('inmersiones')).sort(porFecha);
export const temasRecientes = async () => (await getCollection('temas')).sort(porFecha);
export const zonasPorNombre = async () => (await getCollection('zonas')).sort(porNombre);
export const especiesPorNombre = async () => (await getCollection('especies')).sort(porNombre);

type Inmersion = CollectionEntry<'inmersiones'>;

/** Zona de una inmersión. Falla en la compilación si el frontmatter apunta a una zona que no existe. */
export async function zonaDe(inmersion: Inmersion) {
  const zona = await getEntry(inmersion.data.zona);
  if (!zona) {
    throw new Error(`La inmersión «${inmersion.id}» apunta a una zona que no existe: «${inmersion.data.zona.id}».`);
  }
  return zona;
}

/** Especies anotadas en una inmersión, con la misma comprobación que `zonaDe`. */
export async function especiesDe(inmersion: Inmersion) {
  return Promise.all(
    inmersion.data.especies.map(async (referencia) => {
      const especie = await getEntry(referencia);
      if (!especie) {
        throw new Error(`La inmersión «${inmersion.id}» cita una especie que no existe: «${referencia.id}».`);
      }
      return especie;
    }),
  );
}

/** Especies que la zona declara como habituales, con la misma comprobación que `zonaDe`. */
export async function especiesHabituales(zona: CollectionEntry<'zonas'>) {
  return Promise.all(
    zona.data.fauna.map(async (referencia) => {
      const especie = await getEntry(referencia);
      if (!especie) {
        throw new Error(`La zona «${zona.id}» cita una especie que no existe: «${referencia.id}».`);
      }
      return especie;
    }),
  );
}

/** Zonas con más inmersiones primero; a igualdad, por nombre. */
export async function zonasDestacadas(limite: number) {
  const inmersiones = await getCollection('inmersiones');
  const hechas = new Map<string, number>();
  for (const { data } of inmersiones) hechas.set(data.zona.id, (hechas.get(data.zona.id) ?? 0) + 1);
  return (await zonasPorNombre())
    .sort((a, b) => (hechas.get(b.id) ?? 0) - (hechas.get(a.id) ?? 0))
    .slice(0, limite);
}

/**
 * Especies vistas en alguna inmersión (la vista más reciente primero), luego las que alguna zona declara
 * habituales y, al final, el resto por nombre.
 */
export async function especiesDestacadas(limite: number) {
  const [inmersiones, zonas] = await Promise.all([getCollection('inmersiones'), getCollection('zonas')]);
  const vistas = new Map<string, number>();
  for (const { data } of inmersiones) {
    for (const { id } of data.especies) vistas.set(id, Math.max(vistas.get(id) ?? 0, data.fecha.valueOf()));
  }
  const habituales = new Set(zonas.flatMap(({ data }) => data.fauna.map(({ id }) => id)));
  const rango = (id: string) => (vistas.has(id) ? 2 : habituales.has(id) ? 1 : 0);
  return (await especiesPorNombre())
    .sort((a, b) => rango(b.id) - rango(a.id) || (vistas.get(b.id) ?? 0) - (vistas.get(a.id) ?? 0))
    .slice(0, limite);
}

/** Totales del cuaderno para la portada. */
export async function cifras() {
  const [inmersiones, zonas, especies] = await Promise.all([
    getCollection('inmersiones'),
    getCollection('zonas'),
    getCollection('especies'),
  ]);
  return {
    inmersiones: inmersiones.length,
    minutos: inmersiones.reduce((total, { data }) => total + data.duracion, 0),
    cotaMaxima: Math.max(0, ...inmersiones.map(({ data }) => data.profundidadMax)),
    zonas: zonas.length,
    especies: especies.length,
  };
}
