# Cuotas y coste cero: comprobación del 1 de noviembre de 2026

## Actualización de la prueba con clave conectada

GitHub detectó `GEMINI_API_KEY`, el catálogo respondió HTTP 200 y Blogger mantuvo su autorización. La primera generación con `gemini-2.5-flash-lite` respondió HTTP 404 pese a aparecer en el catálogo; no se trata como una prueba exitosa del modelo. Se migró a `gemini-3.5-flash-lite`, identificador confirmado en el catálogo con `generateContent` y en la [documentación oficial del modelo](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite). La [tarifa oficial](https://ai.google.dev/gemini-api/docs/pricing) muestra entrada y salida gratuitas en Free Tier; en la inspección de esta cuenta figuraban 15 RPM, 250.000 TPM y 500 RPD para este modelo.

La configuración de producción, todavía desactivada, tiene un techo local de 24 llamadas diarias: hasta seis por artículo si se necesitan revisión de imagen, corrección de evidencia y segunda revisión. Durante las pruebas **exclusivamente en borrador** se permite un máximo de 32 intentos diarios, dentro de la cuota gratuita observada de 500. El lote validado consumió 13 intentos en total, incluidos los fallidos del desarrollo; repetirlo con sus cuatro IDs no consumió nuevas generaciones. No hay cambio automático a planes de pago. El flujo de prueba fuerza `ENABLE_PUBLISH=false`, no configura respaldo y no activa horario alguno.

Las propuestas sin validar y los contenidos que aprueban quedan guardados en el repositorio privado. Así se pueden examinar los fallos y retomar contenidos con fuentes sin cambios; una propuesta no equivale a aprobación y siempre pasa los controles antes de insertarse en Blogger. Los artículos con observaciones tienen como máximo una corrección automática, seguida de otra comprobación factual completa.

## Comprobación directa de la cuenta

Después de la investigación pública se abrió la sesión existente de AI Studio. Tanto `Proyecto de Gemini` como `Default Gemini Project` aparecen con **Nivel gratuito** y la opción «Configurar la facturación». En el segundo proyecto, `gen-lang-client-0525279619`, la tabla de cuotas mostró:

| Modelo | RPM | TPM de entrada | RPD |
|---|---:|---:|---:|
| Gemini 2.5 Flash Lite, configurado | 10 | 250.000 | 20 |
| Gemini 3.1 Flash Lite | 15 | 250.000 | 500 |
| Gemini 3.5 Flash Lite | 15 | 250.000 | 500 |
| Modelos Nano Banana revisados | 0 | 0 | 0 |

La cuota del modelo configurado admite el diseño de hasta doce llamadas por lote y conserva ocho solicitudes de margen, siempre que no las consuman otras aplicaciones. La tabla es de esta cuenta y fecha; no es una garantía futura. Los nombres de los modelos nuevos sí aparecieron en esta inspección, pero sus identificadores API y acceso no se han probado con una clave. Por eso no se cambia automáticamente al modelo más nuevo.

La clave aún no está guardada en GitHub y no se leyó su valor en esta inspección. Vincular una clave de otro proyecto requiere comprobar de nuevo sus cuotas. Se mantiene `FREE_TIER_CONFIRMED` sin configurar hasta asociar la clave correcta.

GitHub Actions confirmó que OAuth de Blogger funciona y creó cuatro borradores de maquetación. La página de facturación de GitHub pidió iniciar sesión: no se ha podido comprobar el saldo mensual de minutos ni el bloqueo del gasto adicional desde esta sesión. El coste cero sostenido sigue pendiente de esa comprobación.

## Evidencia oficial y condiciones

| Servicio | Comprobado públicamente | Pendiente en la cuenta |
|---|---|---|
| Gemini Developer API | [Precio oficial](https://ai.google.dev/gemini-api/docs/pricing): Gemini 2.5 Flash-Lite Standard ofrece entrada/salida gratuitas en Free Tier. El contenido gratuito puede usarse para mejorar productos. | Clave, disponibilidad del modelo, proyecto sin facturación y cuotas vigentes en AI Studio. |
| Límites Gemini | [Documentación](https://ai.google.dev/gemini-api/docs/rate-limits): por proyecto, con límites RPM, TPM y RPD; reinicio diario en horario del Pacífico. | No se adoptan las cifras de las capturas del chat anterior, ni se dan por existentes modelos mencionados allí. |
| GitHub Actions | [Facturación oficial](https://docs.github.com/en/actions/concepts/billing-and-usage): runners estándar gratis en repositorios públicos; [GitHub Free](https://github.com/pricing): 2.000 minutos mensuales para privados. | El repositorio elegido es privado. Verificar plan, minutos restantes compartidos y bloqueo del gasto adicional. No convertirlo en público para ahorrar. |
| Blogger | [Inserción oficial](https://developers.google.com/blogger/docs/3.0/reference/posts/insert): OAuth y parámetro `isDraft`. | Cuotas efectivas y autorización vigente en el proyecto de Google Cloud. No se inventa un número universal de solicitudes diarias. |
| Groq opcional | [Límites oficiales](https://console.groq.com/docs/rate-limits): dependen del modelo/cuenta. | Desactivado: modelo vacío, sin aprobación Free Tier ni clave exigida. No se presupone una cuota ilimitada. |
| Imágenes generadas | [Tarifas Gemini](https://ai.google.dev/gemini-api/docs/pricing): los modelos de imágenes revisados, incluido 3.1 Flash Lite Image, indican Free Tier no disponible. | No habilitar ni suponer que la gratuidad de la interfaz de AI Studio equivale a API gratuita. |
| Commons | Consulta pública de metadatos y licencias, con atribución. [Reutilización](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia). | Cada archivo tiene condiciones propias; acceso público no basta. |

## Presupuesto de la implementación

Redacción y revisión: dos llamadas de texto por artículo, ocho por lote sin correcciones. La búsqueda visual en Commons añade hasta una revisión de imagen por artículo: doce llamadas en la ruta normal. El techo de 24 reserva espacio para correcciones acotadas, sin retirar controles; un respaldo consume el mismo techo. Intervalo mínimo 13 segundos entre llamadas al modelo, sin reintentos automáticos ilimitados. No se utiliza búsqueda de Google facturable dentro del modelo, almacenamiento de contexto ni API de imágenes generadas.

El contador se guarda por día del Pacífico en `data/state.json`, antes de enviar cada intento, y se conserva en GitHub aun si falla la ejecución. Otras aplicaciones del mismo proyecto también consumen cuota; este contador no las ve. Una cancelación o fallo de guardado puede hacer incompleto el contador local, por lo que el límite gratuito del proveedor sigue siendo el control principal. Si falla el guardado del estado, revisar antes de reanudar.

GitHub limita el trabajo editorial a diez minutos diarios: hasta 310 minutos en 31 días, más instalación/pruebas y comprobaciones manuales. Es una cota por ejecución, no una medición de consumo real ni una reserva de la cuota de toda la cuenta. Las pruebas de conexión/maquetación tienen límite de tres minutos. No se suben artifacts, evitando cargos por almacenamiento de esos archivos.

Coste cero solo puede confirmarse con el proyecto Gemini en Free Tier sin facturación habilitada, el respaldo igualmente gratuito o apagado y minutos gratuitos suficientes en GitHub con gasto adicional bloqueado. Un presupuesto de alertas de Google Cloud no es un límite duro. `FREE_TIER_CONFIRMED=true` es una declaración del propietario, no una detección automática del sistema de pagos.

No se garantiza que cuatro artículos diarios puedan sostenerse todos los días con las cuotas disponibles. Si una cuota o una fuente falla, el agente detiene el lote; no compra capacidad ni cambia a un modelo de pago.
