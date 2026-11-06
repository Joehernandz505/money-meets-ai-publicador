# Money Meets AI — agente editorial

Publicador de [Money Meets AI](https://moneymeets-ai.blogspot.com/). Estado actual: [docs/ESTADO.md](docs/ESTADO.md).

**Publicación automática desactivada hasta completar las comprobaciones de cuotas y un lote real de cinco artículos.**

El propietario autorizó cinco categorías diarias: IA, Herramientas de IA, Tecnología, Biografías y Economía, a las 08:17 de Managua (cron UTC `17 14 * * *`). Sin redes sociales.

Las cuatro plantillas existentes se conservan. Herramientas de IA utiliza exactamente el HTML de IA. El tema de Blogger mantiene cabecera, firma, fecha, navegación y modos claro/oscuro. Falta revisar visualmente la quinta categoría con el tema real.

## Controles

- RSS oficiales, fuentes originales y noticias con máximo 120 horas; biografías con fechas históricas.
- Exclusión de títulos, personajes y fuentes ya usados, consultando también borradores y entradas programadas en Blogger.
- Cinco categorías revisadas antes de insertar; inserción siempre como borrador. Recuperación por marcadores de categoría/fecha, sin republicar entradas LIVE.
- Evidencia literal, revisión factual automática, fotografía con licencia y atribución. Sin generación de imágenes ni respaldo de pago.
- Topes persistentes de 24 llamadas de producción y 32 de validación por día del Pacífico; si falta cuota o evidencia el lote se bloquea.
- Acta inicial de cinco IDs distintos y doble interruptor: approved y ENABLE_PUBLISH. La aprobación histórica de cuatro artículos no habilita cinco.

## Verificación

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m editorial.readiness
python -m editorial.preflight
```

Readiness y preflight necesitan los secretos existentes de Blogger; readiness consulta también el catálogo Gemini. No crean ni publican artículos. Preflight solo verifica temas y acceso a fuentes, no valida cinco artículos redactados.

El workflow draft-validation consulta la variable real FREE_TIER_CONFIRMED antes de generar y repite el lote para comprobar recuperación. Las 27 pruebas locales incluyen una simulación de cinco artículos sin duplicados; no sustituyen la validación real de contenido y diseño.

Consultar [activación](docs/ACTIVACION.md), [cuotas históricas](docs/CUOTAS.md) y [plantillas originales](docs/PLANTILLAS.md). Las revisiones con IA reducen errores, pero no garantizan veracidad ni constituyen revisión humana independiente.
