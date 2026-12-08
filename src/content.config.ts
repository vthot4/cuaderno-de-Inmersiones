import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const markdown = (carpeta: string) => glob({ pattern: '**/*.md', base: `./src/content/${carpeta}` });

const profundidad = z.object({ min: z.number().min(0), max: z.number().positive() });

const posicion = z.object({ lat: z.number().min(-90).max(90), lon: z.number().min(-180).max(180) });

/** Mapa de detalle de una zona: puntos de referencia, trazos (rutas) y círculos de zona aproximada. */
const mapaDetalle = z.object({
  titulo: z.string(),
  /** Aviso bajo el mapa: de dónde salen las posiciones y con qué precisión. */
  nota: z.string().optional(),
  puntos: z
    .array(
      posicion.extend({
        nombre: z.string(),
        tipo: z.enum(['entrada', 'ancla', 'referencia']).default('referencia'),
        nota: z.string().optional(),
      }),
    )
    .min(1),
  trazos: z
    .array(z.object({ nombre: z.string(), puntos: z.array(z.tuple([posicion.shape.lat, posicion.shape.lon])).min(2) }))
    .default([]),
  areas: z
    .array(posicion.extend({ nombre: z.string(), radio: z.number().positive(), nota: z.string().optional() }))
    .default([]),
});

const zonas = defineCollection({
  loader: markdown('zonas'),
  schema: ({ image }) =>
    z.object({
      nombre: z.string(),
      resumen: z.string(),
      comunidad: z.enum(['Galicia', 'Asturias', 'Cantabria', 'Euskadi']),
      localidad: z.string(),
      coordenadas: posicion,
      profundidad,
      acceso: z.enum(['costa', 'barco']),
      nivel: z.string().optional(),
      fauna: z.array(reference('especies')).default([]),
      mapa: mapaDetalle.optional(),
      imagen: z.object({ src: image(), alt: z.string() }).optional(),
    }),
});

const especies = defineCollection({
  loader: markdown('especies'),
  schema: ({ image }) =>
    z.object({
      nombre: z.string(),
      cientifico: z.string(),
      tipo: z.enum(['fauna', 'flora']),
      grupo: z.string(),
      resumen: z.string(),
      profundidad: profundidad.optional(),
      /** Otros nombres con los que se la conoce en la costa. */
      nombresPopulares: z.array(z.string()).default([]),
      /** Talla en una línea, por ejemplo «30–40 cm; hasta 50 cm». */
      tamano: z.string().optional(),
      /** Aviso corto si hay algo que evitar (espinas venenosas, mordedura…). Sale destacado en la ficha y la tarjeta. */
      peligro: z.string().optional(),
      /** Estado de conservación con su fuente, por ejemplo «Preocupación menor (UICN)». */
      estado: z.string().optional(),
      /** Fichas con las que se confunde o que van de la mano; salen como «Ver también». */
      relacionadas: z.array(reference('especies')).default([]),
      imagen: z.object({ src: image(), alt: z.string() }).optional(),
    }),
});

const inmersiones = defineCollection({
  loader: markdown('inmersiones'),
  schema: ({ image }) =>
    z.object({
      titulo: z.string(),
      resumen: z.string(),
      fecha: z.coerce.date(),
      zona: reference('zonas'),
      numero: z.number().int().positive().optional(),
      profundidadMax: z.number().positive(),
      duracion: z.number().positive(),
      temperatura: z.number().optional(),
      visibilidad: z.number().min(0).optional(),
      hora: z.string().regex(/^\d{1,2}:\d{2}$/, 'La hora va como HH:MM, por ejemplo "10:30"').optional(),
      companero: z.string().optional(),
      /** Perfil real del ordenador de buceo, en pares [minuto, metros] con los minutos crecientes. */
      perfil: z
        .array(z.tuple([z.number().min(0), z.number().min(0)]))
        .min(2)
        .refine((puntos) => puntos.every(([minuto], i) => i === 0 || minuto > puntos[i - 1][0]), {
          message: 'Los minutos del perfil deben ir en orden creciente',
        })
        .optional(),
      especies: z.array(reference('especies')).default([]),
      imagen: z.object({ src: image(), alt: z.string() }).optional(),
    }),
});

const temas = defineCollection({
  loader: markdown('temas'),
  schema: ({ image }) =>
    z.object({
      titulo: z.string(),
      resumen: z.string(),
      fecha: z.coerce.date(),
      etiquetas: z.array(z.string()).default([]),
      imagen: z.object({ src: image(), alt: z.string() }).optional(),
    }),
});

export const collections = { zonas, especies, inmersiones, temas };
