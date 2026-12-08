import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { etiquetasDeTemas } from '../lib/contenido';
import { NAVEGACION, fechaISO, ruta } from '../lib/sitio';

interface Entrada {
  camino: string;
  modificada?: Date;
}

export const GET: APIRoute = async ({ site }) => {
  const [inmersiones, zonas, especies, temas, etiquetas] = await Promise.all([
    getCollection('inmersiones'),
    getCollection('zonas'),
    getCollection('especies'),
    getCollection('temas'),
    etiquetasDeTemas(),
  ]);

  const entradas: Entrada[] = [
    { camino: '/' },
    ...NAVEGACION.map(({ camino }) => ({ camino })),
    ...inmersiones.map(({ id, data }) => ({ camino: `/inmersiones/${id}/`, modificada: data.fecha })),
    ...zonas.map(({ id }) => ({ camino: `/zonas/${id}/` })),
    ...especies.map(({ id }) => ({ camino: `/especies/${id}/` })),
    ...temas.map(({ id, data }) => ({ camino: `/temas/${id}/`, modificada: data.fecha })),
    ...etiquetas.map(({ slug }) => ({ camino: `/temas/etiqueta/${slug}/` })),
  ];

  const urls = entradas
    .map(({ camino, modificada }) => {
      const lastmod = modificada ? `<lastmod>${fechaISO(modificada)}</lastmod>` : '';
      return `  <url><loc>${new URL(ruta(camino), site).href}</loc>${lastmod}</url>`;
    })
    .join('\n');

  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } },
  );
};
