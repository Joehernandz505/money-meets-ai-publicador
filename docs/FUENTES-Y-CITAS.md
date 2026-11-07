# Corrección de fuentes y citas — 7 de noviembre de 2026

## Causa y decisión

Los fallos de evidencia no eran errores de sintaxis JSON: se pedía al modelo que
reconstruyera literalmente citas en inglés mientras redactaba en español. Los
reintentos repetían esa tarea. Además, la búsqueda de ventanas usaba `r'\\b'`
(barra literal) y palabras españolas contra fuentes inglesas. Eso no resolvía la
causa. El nuevo flujo elimina ese mecanismo en lugar de flexibilizar la comparación.

El programa divide el texto original en fragmentos con identificadores derivados de
su URL, contenido y posición. Gemini devuelve `claim` y `evidence_id`; el esquema
limita los IDs al catálogo realmente recuperado. Python asigna texto literal, URL
y posiciones. Se rechazan IDs desconocidos, fuentes modificadas y citas alteradas.
No se utiliza similitud difusa para aceptar citas.

Que una cita exista no prueba que respalde una afirmación. Una segunda llamada
revisa cada pareja afirmación/evidencia, enumera TODOS los índices y comprueba la
cobertura de los hechos de título, entradilla, ficha, tablas y cuerpo. Deben pasar
existencia literal, respaldo semántico y cobertura. Esta revisión automática sigue
siendo probabilística; no se promete exactitud absoluta ni ausencia de fallos futuros.

## Recuperación y acceso

- Feeds consultados una sola vez por ejecución, también cuando fallan.
- HTTP 403/429: se deja de solicitar artículos de ese servidor en esa ejecución.
  No se usan proxies, rotación de identidad ni técnicas para evadir bloqueos.
- Se conservan las cinco categorías y la exigencia de noticias de hasta cinco días.
- Los lotes aprobados se guardan también en producción y el workflow los conserva
  aunque falle una categoría posterior. No se insertan borradores hasta validar
  todo el lote. Las publicaciones remotas conservan sus controles de duplicados.
- La recuperación verifica versión, política, hashes, edad de las fuentes (24 h),
  antigüedad de la noticia, citas, revisión y duplicados. El HTML se vuelve a renderizar.
- Los hashes son controles de integridad accidental, no firmas contra un atacante
  con permiso de escritura en el repositorio.
- Continúan los mismos límites gratuitos. No se añadieron proveedores ni servicios
  de búsqueda de pago. La nueva revisión utiliza la API ya configurada.
- Compilación antes de los tests para detectar errores de sangría antes de generar.

## Referencias primarias investigadas

1. Google, Structured outputs: el JSON estructurado necesita validación semántica
   en la aplicación: https://ai.google.dev/gemini-api/docs/structured-output?lang=rest
2. Anthropic, Citations: división de documentos, referencias por posición y extracción
   del texto citado desde el documento, en lugar de pedir que se copie en texto libre:
   https://platform.claude.com/docs/en/build-with-claude/citations
3. Cohere, RAG citations: identificadores de documentos y vínculos entre texto y fuente:
   https://docs.cohere.com/docs/rag-citations
4. Gao et al., ALCE (EMNLP 2023): distingue corrección, calidad de citas y cobertura:
   https://arxiv.org/abs/2305.14627

Se adaptó el patrón al proveedor actual. No se contrató Anthropic ni Cohere, y las
garantías de sus APIs nativas no se atribuyen a esta implementación sobre Gemini.

## Pruebas

56 pruebas locales pasan: 31 previas adaptadas al nuevo contrato y 25 nuevas de
fragmentos Unicode, offsets, IDs inventados, cambios de fuente, citas traducidas,
esquema cerrado, revisión incompleta, rechazo semántico, feeds, HTTP 403, integridad
y caducidad, y recuperación en modo publicación sin escrituras parciales.
La validación real en Actions es independiente de las pruebas con respuestas simuladas.

## Primera validación real

Actions 42406309774: compilación, pruebas y conexiones correctas. El agente aprobó
un artículo de IA con referencias deterministas y revisión factual; quedó
preservado. Después se bloqueó Herramientas de IA por estructura incompleta y
ausencia de otra noticia reciente. La siguiente revisión del esquema exige 5–6
secciones, dos enlaces y tres claims, con una alternativa explícita de rechazo
para que el modelo no fabrique contenido para cumplir el formato. Se conservan
propuestas sin validar para diagnóstico; nunca se reutilizan como aprobadas.

La prueba posterior recuperó IA sin otra llamada y recibió un artículo de herramientas
con cinco secciones, pero detectó que repetía una publicación. Se corrigió la
comprobación de duplicados tras redirecciones ANTES de llamar al modelo.

Se verificó HTTP 200 en el RSS de Google Developers y en un artículo del 3/11/2026.
El RSS omite pubDate; su página aporta datePublished en JSON-LD. Se añadió ese
feed oficial y la extracción de fecha original, sin sustituirla por dateModified ni
por la hora de descarga. Las fechas de precisión diaria se conservan como tales y
se limitan conservadoramente a cinco fechas del calendario. Máximo tres consultas
de artículos sin fecha por feed y caché de fuentes dentro de la misma ejecución.
Fuente oficial: https://developers.googleblog.com/ y
https://developers.googleblog.com/feeds/posts/default/?alt=rss

La siguiente prueba real detectó búsquedas de imágenes sin candidatos elegibles y
URLs relacionadas inventadas. El esquema de generación limita ahora también los
enlaces a URLs existentes del catálogo. La búsqueda de Commons amplía la consulta
cuando los primeros resultados no sirven, además de cuando está vacía. Mantiene
licencias, revisión visual y un máximo de tres revisiones visuales por búsqueda;
acepta imágenes de archivo pertinentes identificadas expresamente como ilustración.
Las biografías siguen exigiendo retratos auténticos del personaje.

El catálogo largo de URLs produjo HTTP 400 en la API. Se sustituyó por IDs cortos
r0, r1, etc., resueltos por código hacia URLs existentes. Los errores de servicio
o contrato de Gemini ya no provocan un segundo intento con otro tema.

## Validación real posterior

El último intento aprobó IA, Herramientas de IA, Tecnología y Biografías con
fuentes, imágenes y revisión factual. Economía se detuvo al alcanzar el contador
interno de 32 llamadas del día. No fue un rechazo de evidencia ni HTTP 400.
Se habilitó una ampliación temporal máxima de ocho llamadas solo para el workflow
de validación, sin modificar el límite de 24 de producción ni los valores de
configuración que identifican los cuatro artículos ya aprobados. La ampliación
debe quedar desactivada después de esta prueba.

La recuperación real reutilizó los cuatro artículos sin nuevas llamadas; Economía
se detuvo por un ReadTimeout de Gemini durante la revisión visual. Se añadió un
solo reintento de conexión/timeout por solicitud al modelo, contado antes de
enviarse dentro del límite diario. No se aplica a escrituras de Blogger ni a
HTTP 400/401/403. La prueba de regresión verifica que se contabilicen ambos intentos.

La siguiente ejecución mostró la causa de las imágenes de Economía: la propuesta
pedía "banking data charts". Ahora el programa sustituye consultas de gráficos,
logos, capturas o editores por consultas fotográficas de su categoría (por ejemplo,
"bank building"), conservando licencia, revisión de pertinencia y retratos exactos
en biografías. La validación final dispone temporalmente de hasta 16 llamadas
adicionales acumuladas sobre 32 (48 como máximo del día), no 16 por ejecución.
El límite normal de producción sigue en 24. Se retirará el margen temporal al cerrar
esta comprobación.

Se verificó visualmente una fotografía distinta de la sede del BCE: Hartmut Schmidt
Heidelberg, abril de 2019, CC BY-SA 4.0. Fuente y créditos en data/images.json.
El registro institucional solo se activa si la fuente pertenece a ecb.europa.eu,
la categoría es Economía y la foto no se usó en un registro anterior. No sustituye
la revisión factual ni la licencia y no puede usarse para otras instituciones.
https://commons.wikimedia.org/wiki/File:European_Central_Bank_(EZB),_Frankfurt,_Germany.jpg

El margen temporal final es de 20 sobre 32 (52 llamadas acumuladas del día como
máximo), para terminar la revisión de Economía con la imagen ya aprobada. Se
retirará al finalizar; producción sigue en 24. La búsqueda posterior también usa
el nombre de la institución cuando está identificado, en lugar de "bank" genérico.

## Resultado observado y cierre

Actions 42409949837 terminó correctamente: las cinco categorías aprobaron fuentes,
imagen y revisión factual; se crearon cinco borradores de Blogger. La segunda
ejecución reconoció los mismos cinco, sin inserciones duplicadas ni nuevas llamadas
de redacción. El contador del día quedó en 50 intentos de Gemini, incluidos fallos.
La ampliación temporal fue retirada. Permanecen 24 de producción y 32 de validación.
La validación inicial queda disponible por workflow_dispatch; ya no se dispara
por editar su propio YAML. El cron diario de producción permanece activo.
La ejecución de producción 42402887078 terminó correctamente en modo publish.
Se comprobaron los cinco IDs en el feed público de Blogger: los cinco están LIVE
y contienen una imagen. Evidencia: evidence/live-publication-check-2026-11-07.json.
