import type { APIRoute } from 'astro';
import { SITIO, ruta } from '../lib/sitio';
import { inmersionesRecientes, temasRecientes } from '../lib/contenido';

const escapar = (texto: string) =>
  texto.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** Inmersiones y temas, de lo más reciente a lo más antiguo. */
export const GET: APIRoute = async ({ site }) => {
  const [inmersiones, temas] = await Promise.all([inmersionesRecientes(), temasRecientes()]);
  const enlace = (camino: string) => new URL(ruta(camino), site).href;

  const entradas = [
    ...inmersiones.map(({ id, data }) => ({
      titulo: data.titulo,
      resumen: data.resumen,
      fecha: data.fecha,
      enlace: enlace(`/inmersiones/${id}/`),
    })),
    ...temas.map(({ id, data }) => ({
      titulo: data.titulo,
      resumen: data.resumen,
      fecha: data.fecha,
      enlace: enlace(`/temas/${id}/`),
    })),
  ].sort((a, b) => b.fecha.valueOf() - a.fecha.valueOf());

  const items = entradas
    .map(
      ({ titulo, resumen, fecha, enlace }) => `    <item>
      <title>${escapar(titulo)}</title>
      <link>${enlace}</link>
      <guid isPermaLink="true">${enlace}</guid>
      <pubDate>${fecha.toUTCString()}</pubDate>
      <description>${escapar(resumen)}</description>
    </item>`,
    )
    .join('\n');

  const propio = enlace('/rss.xml');
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapar(SITIO.titulo)}</title>
    <link>${enlace('/')}</link>
    <description>${escapar(SITIO.descripcion)}</description>
    <language>es-es</language>
    <atom:link href="${propio}" rel="self" type="application/rss+xml" />
${items}
  </channel>
</rss>
`,
    { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } },
  );
};
