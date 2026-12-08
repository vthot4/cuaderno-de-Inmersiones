import { defineConfig } from 'astro/config';
import { satteri } from '@astrojs/markdown-satteri';
import { pluginsHast } from './src/lib/markdown.mjs';

// GitHub Pages publica el sitio en https://<usuario>.github.io/<repositorio>/.
// Con dominio propio: cambia `site`, elimina `base` y añade public/CNAME.
export default defineConfig({
  site: 'https://vthot4.github.io',
  base: '/cuaderno-de-Inmersiones',
  trailingSlash: 'always',
  markdown: { processor: satteri({ hastPlugins: pluginsHast }) },
  // El destino de una redirección no recibe `base` solo: va escrito entero. El ocle se llamó antes «gelidium».
  redirects: { '/especies/gelidium': '/cuaderno-de-Inmersiones/especies/ocle/' },
});
