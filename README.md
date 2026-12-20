# Money Meets AI — agente editorial

Publicador de [Money Meets AI](https://moneymeets-ai.blogspot.com/). Estado actual: [docs/ESTADO.md](docs/ESTADO.md).

**Publicación automática activada: cinco categorías diarias, con ejecuciones/reintentos a las 08:17 y 14:17 de Managua.**

El propietario autorizó cinco categorías diarias: IA, Herramientas de IA, Tecnología, Biografías y Economía. El horario prepara o reintenta el lote del día sin duplicar artículos ya publicados. Sin redes sociales.

Las cuatro plantillas existentes se conservan. Herramientas de IA utiliza exactamente el HTML de IA. El tema de Blogger mantiene cabecera, firma, fecha, navegación y modos claro/oscuro. Las cinco vistas previas se revisaron con el tema real, con muestras de escritorio/móvil y claro/oscuro.

## Controles

- RSS oficiales y fuentes originales con fecha verificada. Se priorizan noticias de los últimos cinco días; si no hay ninguna disponible, se permite una fuente anterior no utilizada y se presenta explícitamente como contexto histórico, con la fecha original y sin afirmar vigencia actual sin evidencia. Las biografías usan fechas históricas.
- Mínimo obligatorio de 586 palabras editoriales (el doble del mínimo de 293 medido en el archivo de 65 artículos). Se excluyen título, afirmaciones internas, fuentes y enlaces relacionados. Los textos deben aportar explicación y análisis propios sustentados, no resúmenes lineales ni paráfrasis; se rechaza el relleno.
- Se buscan hasta dos fuentes adicionales coincidentes en titulares de feeds oficiales y de editores distintos. La información social puede servir como pista, no como respaldo único; sin evidencia comprobable, se bloquea el tema.
- Exclusión de títulos, personajes y fuentes ya usados, consultando también borradores y entradas programadas en Blogger.
- Cada categoría se valida de forma independiente: se preparan y publican las que pasan, aunque otra quede pendiente. Si al menos una entrada se publicó, el workflow queda exitoso y reporta las pendientes en el resumen; solo falla si no se completó ninguna. Recuperación por marcadores de categoría/fecha, sin republicar entradas LIVE; los errores por artículo se reportan y no detienen los demás.
- Evidencia literal, revisión factual automática, fotografía con licencia y atribución. Sin generación de imágenes ni servicios de pago; ante HTTP 429/503 de Gemini puede usarse el respaldo gratuito de Groq, únicamente con su nivel gratuito confirmado. Si Groq también falla, el error HTTP se registra y se detienen los reintentos de esa categoría; no se omiten controles editoriales.
- Presupuesto compartido de hasta 50 intentos de producción por día del Pacífico: la ejecución de las 08:17 de Managua se limita a 40 y la de las 14:17 puede usar hasta 50 en total, reservando margen para el reintento. Validación conserva 32. El tope local no amplía la cuota del proveedor ni garantiza cinco publicaciones.
- Commons amplía la búsqueda a más candidatos y añade alternativas genéricas por categoría, sin ampliar el número máximo de revisiones visuales. Todas las imágenes siguen sujetas a licencia, atribución, revisión visual y reglas de no repetición.
- Si una ejecución de publicación termina con cero artículos, Actions deja una anotación de error y un resumen con las categorías bloqueadas; un lote parcial con al menos una publicación no genera esa alerta.
- Acta inicial de cinco IDs distintos y doble interruptor: approved y ENABLE_PUBLISH. La aprobación histórica de cuatro artículos no habilita cinco.

## Verificación

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m editorial.readiness
python -m editorial.preflight
```

Readiness y preflight necesitan los secretos existentes de Blogger; readiness consulta también el catálogo Gemini. No crean ni publican artículos. Preflight solo verifica temas y acceso a fuentes, no valida cinco artículos redactados.

El workflow draft-validation consulta la variable real FREE_TIER_CONFIRMED antes de generar y repite el lote para comprobar recuperación. Los borradores de validación del 5 de noviembre se conservan como pruebas; el horario prepara el lote de su propia fecha, sin republicar artículos antiguos. Las 30 pruebas pasan localmente y en GitHub. El lote real de cinco borradores y su recuperación sin duplicados se comprobaron en Actions; los cinco artículos se revisaron contra fuentes y con el tema real de Blogger. La primera ejecución por horario todavía no se ha observado.

Consultar [activación](docs/ACTIVACION.md), [cuotas históricas](docs/CUOTAS.md) y [plantillas originales](docs/PLANTILLAS.md). Los artículos declaran el apoyo sustancial de IA y que no tienen revisión humana independiente. Las comprobaciones automáticas reducen errores, pero no garantizan veracidad ni permiten predecir el resultado de detectores de IA.
