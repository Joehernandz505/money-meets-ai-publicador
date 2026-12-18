# Activación de cinco categorías

Estado actual: activación completada el 5 de noviembre de 2026; ver [evidencia y estado](ESTADO.md). Las instrucciones siguientes describen los controles exigidos y la recuperación.

El propietario autorizó expresamente cinco artículos diarios: IA, Herramientas de IA, Tecnología, Biografías y Economía; sin redes sociales. Horario solicitado: 08:17 America/Managua, cron UTC `17 14 * * *`. No volver a solicitar la aprobación del alcance. Activar únicamente si se superan las comprobaciones siguientes.

## Estado y diseño

La implementación admite las cinco categorías. Las cuatro plantillas anteriores se conservan; Herramientas de IA utiliza una copia idéntica de IA. El tema de Blogger sigue controlando cabecera, firma, fecha, navegación y modos claro/oscuro. La quinta categoría y las otras cuatro se verificaron visualmente en el tema real el 5 de noviembre, con muestras de escritorio/móvil y claro/oscuro.

OAuth: readiness del 5 de noviembre confirmó acceso al blog 2588723661486266159 y ausencia de refresh_token_expires_in. No es una garantía de acceso irrevocable. No solicitar ni imprimir secretos.

Los cuatro artículos históricos de validación ya están LIVE. No republicarlos. Consultar docs/ESTADO.md para IDs y evidencia. Las noticias del 27 y 30 de octubre están vencidas; no rejuvenecerlas con fecha de descarga.

## Requisitos antes de activar

1. Confirmar cuotas actuales y ausencia de facturación vinculada en el proyecto Gemini; comprobar cuota de Actions y bloqueo de gasto adicional en GitHub. La observación del 1 de noviembre es histórica. Mantener FREE_TIER_CONFIRMED sin true hasta verificarlo.
2. Ejecutar las pruebas y readiness. Un fallo de conexión, modelo o permiso con vencimiento impide la aprobación.
3. Ejecutar editorial.preflight: consulta Blogger y elige cinco temas distintos de fuentes oficiales, sin generar ni escribir. No equivale a validar cinco artículos completos.
4. Con gratuidad verificada, ejecutar draft-validation. Preparar y revisar las cinco categorías antes de la primera inserción. Repetir en el mismo día y verificar los mismos cinco IDs sin nuevas generaciones ni inserciones.
5. Revisar cinco artículos completos: fuentes, fechas originales, afirmaciones, licencias, imágenes y diseño en Blogger. Herramientas de IA exige novedad verificable; no inventar pruebas de uso, precios o gratuidad.
6. Registrar cinco IDs distintos, validated_categories en el orden de config.json, five_blogger_drafts_reviewed, duplicate_recovery_test y demás banderas verdaderas, con responsable. La aprobación histórica de cuatro no basta para cinco.
7. Solo tras esas comprobaciones: approved=true, FREE_TIER_CONFIRMED=true, ENABLE_PUBLISH=true y descomentar el cron. Verificar el estado remoto; no declarar activado basándose solo en el commit.

## Límites y recuperación

Se priorizan noticias de los últimos cinco días. Si no hay temas recientes elegibles, se permite usar una noticia anterior con fecha original comprobable, siempre que la fuente y el tema no se hayan usado antes. El artículo se redacta como contexto histórico e incluye un aviso visible con la fecha original; no presenta la información como novedad ni afirma que siga vigente sin evidencia actual. Estas reglas también se aplican al recuperar borradores. Biografías: fechas históricas, personas no repetidas. Los anuncios de herramientas se separan de investigación IA mediante términos configurados; fuentes y títulos ya utilizados quedan excluidos entre categorías y en Blogger.

El cuerpo de cada artículo debe tener al menos 586 palabras editoriales, el doble del mínimo medido (293) en el archivo local de 65 artículos. No cuentan título, claims internos, fuentes ni enlaces relacionados. Se exige una explicación y un análisis propios apoyados en la evidencia, sin paráfrasis secuencial ni relleno; si las fuentes no permiten esa profundidad, se prueba otro tema o se bloquea la categoría. La publicación identifica el apoyo sustancial de IA y no afirma revisión humana independiente.

## SEO editorial

Cada artículo debe responder a una consulta de búsqueda real sin sacrificar exactitud: título único y descriptivo (preferiblemente 50-65 caracteres cuando quepan el tema y sus entidades), concepto principal integrado naturalmente al inicio, y entradilla de 140-160 caracteres que responda por sí sola a la intención de búsqueda. El validador acepta 120-170 caracteres para tolerar diferencias de conteo; fuera de ese rango el artículo no pasa. Los H2 describen el contenido de cada sección, los dos enlaces internos son pertinentes y descriptivos, y el texto alternativo describe la imagen real. Se prohíben el relleno de palabras clave, títulos engañosos y texto SEO oculto.

El publicador envía a Blogger título, cuerpo y etiqueta de categoría; no configura un campo separado de descripción de búsqueda, canonical ni datos estructurados globales. La entradilla breve se conserva al inicio del contenido como posible fragmento de búsqueda, pero los fragmentos, la indexación y la posición dependen de Blogger y del buscador. No se garantiza posicionamiento. No insertar etiquetas `meta` ni JSON-LD dentro del cuerpo del artículo: la plantilla del blog debe gestionarlos y verificarse en el HTML publicado.

La selección intenta añadir hasta dos fuentes independientes de feeds oficiales cuando sus titulares se refieren al mismo tema y la página fuente es accesible. Las redes sociales no se tratan como confirmación suficiente: sus publicaciones sirven, como máximo, para localizar una fuente primaria verificable. No se permite rellenar el lote con afirmaciones no sustentadas.

El tope local es de 50 intentos de producción y 32 de validación por día del Pacífico. Se aumentó producción desde 24 y luego 40, hasta el máximo de 50 intentos ya observado en validaciones anteriores, manteniendo el nivel gratuito confirmado y sin activar servicios de pago. Son topes locales, no cuotas del proveedor ni garantía de completar el lote: si la revisión agota el presupuesto disponible o el proveedor limita solicitudes, se aplaza la categoría. Sin generación de imágenes ni búsqueda facturable.

Cada categoría tiene un marcador por fecha de Managua. Un reintento recupera la misma entrada; los LIVE no se vuelven a publicar. Un DRAFT sin registro, huella coincidente o fecha original queda bloqueado. La preparación y publicación se aíslan por categoría: un fallo al validar, crear o publicar un artículo se registra y no cancela los demás que sí estén completos. Si una ejecución publica al menos una entrada, GitHub Actions la marca como exitosa y muestra las categorías pendientes en el resumen; si no publica ninguna, marca el run como fallido. La promoción de varias entradas no es una transacción atómica; ante fallo de red, reconciliar por los marcadores/IDs antes de reintentar.

ENABLE_PUBLISH=false bloquea publicación; comentar schedule detiene nuevas ejecuciones programadas. No eliminar ni despublicar artículos existentes automáticamente.
