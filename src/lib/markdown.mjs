import Slugger from 'github-slugger';

/** Las tablas anchas se desplazan dentro de su caja en vez de ensanchar la página. */
const envolverTablas = {
  name: 'tablas-con-desplazamiento',
  element: {
    filter: ['table'],
    visit(node, ctx) {
      ctx.wrapNode(node, {
        type: 'element',
        tagName: 'div',
        properties: { className: ['tabla'], tabIndex: 0 },
        children: [],
      });
    },
  },
};

/**
 * Enlace a cada h2 y h3, vacío para que su texto no entre en el índice de encabezados; la almohadilla se dibuja
 * con CSS. Los ids se calculan aquí porque el plugin de ids de Astro corre después de los del usuario y respeta
 * los que ya existen.
 */
const enlazarEncabezados = () => {
  const slugger = new Slugger();
  return {
    name: 'enlaces-en-encabezados',
    element: {
      filter: ['h2', 'h3'],
      visit(node, ctx) {
        const existente = node.properties?.id;
        const id = typeof existente === 'string' ? existente : slugger.slug(ctx.textContent(node));
        ctx.setProperty(node, 'id', id);
        ctx.appendChild(node, {
          type: 'element',
          tagName: 'a',
          properties: { className: ['ancla'], href: `#${id}`, ariaLabel: 'Enlace a esta sección' },
          children: [],
        });
      },
    },
  };
};

export const pluginsHast = [envolverTablas, enlazarEncabezados];
