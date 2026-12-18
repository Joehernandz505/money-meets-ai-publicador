# Estado — 7 de noviembre de 2026, Managua

**Agente corregido y publicación real completada para las cinco categorías.**

## Ajustes de fiabilidad en esta rama

La ejecución de las 08:17 de Managua se limita a 40 intentos para reservar presupuesto a la de las 14:17, que puede alcanzar el máximo compartido de 50 por día del Pacífico. Un rechazo del respaldo Groq ahora conserva su código HTTP y detiene los reintentos de esa categoría; sus solicitudes usan el mismo campo de límite de tokens verificado por el smoke test. Herramientas de IA suma consultas genéricas de imágenes, sin saltarse licencias, revisión visual ni reglas de no repetición. Estos cambios no son evidencia de una publicación posterior y surten efecto en producción al integrarse en la rama predeterminada.

- [Validación y recuperación reales correctas](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42409949837): cinco borradores; segunda ejecución sin duplicados ni nuevas llamadas de redacción.
- [Producción completada](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42402887078): las cinco entradas pasaron a publicación. Sus cinco IDs aparecen en el feed público, todos con imagen.
- 56 pruebas y compilación correctas. Conexiones con Blogger y Gemini comprobadas.
- Fuentes por fragmentos y IDs deterministas, revisión factual por afirmación, enlaces relacionados por IDs, detección de redirecciones duplicadas y recuperación de progreso.
- Foto institucional del BCE con licencia verificada y control de institución y reutilización. Continúan las plantillas anteriores y la separación de imágenes de Blogger/redes.
- Los márgenes temporales de diagnóstico fueron retirados: el tope actual es 50 intentos de producción y 32 de validación; 50 intentos acumulados durante las pruebas de entonces. No se reinició el contador.
- La validación inicial queda manual; ya no se dispara al editar su propio YAML. El workflow contempla ejecuciones a las 08:17 y 14:17 de Managua (`17 14 * * *` y `17 20 * * *` UTC). Sin redes sociales.

Detalles: [FUENTES-Y-CITAS.md](FUENTES-Y-CITAS.md). Evidencia pública en `evidence/live-publication-check-2026-11-07.json`.

## Registro histórico del 5 de noviembre

Lo siguiente conserva el diagnóstico y la activación originales; sus conteos y estados de borradores corresponden al 5 de noviembre, no al estado actual.

# Estado — validación completada el 5 de noviembre de 2026, Managua

**Publicación automática activada para cinco categorías a las 08:17 de Managua (14:17 UTC), cron `17 14 * * *`. ENABLE_PUBLISH=true y FREE_TIER_CONFIRMED=true guardadas y verificadas en GitHub. Primera ejecución prevista: 6 de noviembre de 2026; todavía no observada.**

Categorías: IA, Herramientas de IA, Tecnología, Biografías y Economía. Sin redes sociales. No se añadió una sexta categoría.

## Evidencia

- [Lote real y recuperación correctos](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42148430219): cinco nuevos borradores; segunda ejecución con los mismos cinco IDs, sin generación ni inserciones adicionales. 17 intentos de validación persistidos; no se reinició el contador.
- [30 pruebas correctas](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42148430169).
- OAuth: Blogger conectado; Google ya no devuelve refresh_token_expires_in. Modelo Gemini disponible y generación real comprobada.
- Cuotas y cuentas verificadas en el navegador integrado: GitHub Free, Actions 0 USD facturables, cuota incluida disponible y presupuesto adicional 0 USD con Usage blocked. Gemini money meets ai en Nivel gratuito, sin cuenta de facturación; 15 RPM, 250K TPM, 500 RPD. Véase [CUOTAS.md](CUOTAS.md).
- FREE_TIER_CONFIRMED=true y ENABLE_PUBLISH=true guardadas y verificadas en la tabla de variables de GitHub. ENABLE_PUBLISH permaneció false durante la validación y se cambió al terminar, después de que el propietario completara la confirmación de acceso exigida por GitHub.
- Autorización condicionada del propietario y revisión editorial delegada registradas en validation.json; no se presenta como revisión humana independiente.

## Cinco borradores revisados

| Categoría | ID | Tema |
|---|---|---|
| IA | 6121527285150980065 | Google Research: detección de signos de hipertensión con sensores de muñeca |
| Herramientas de IA | 4244223295925490648 | Gemini Omni 1.2 Flash: vídeo y precio del anuncio |
| Tecnología | 3536074074322543130 | Resultados de rendimiento de NVIDIA Vera, atribuidos al fabricante |
| Biografías | 5660537925392084358 | Margaret Hamilton: trayectoria histórica, con actualización de MIT |
| Economía | 6842645210787126583 | Aviso de la Reserva Federal sobre terminación de un acuerdo específico |

Las cuatro noticias tienen fecha original del 5 de noviembre; la biografía conserva su contexto histórico. Se añadieron el tamaño y alcance de la muestra clínica, la distinción entre resultados y lanzamiento de Vera, el comunicado reciente de MIT sobre Hamilton y la separación entre anuncio y terminación jurídica del acuerdo de la Fed. Se eliminaron inferencias no documentadas y un enlace relacionado inexistente.

Las cinco vistas previas se abrieron con el tema real de Blogger. Muestras revisadas: Herramientas escritorio y móvil, claro y oscuro; IA escritorio oscuro con foto y tabla; Tecnología escritorio oscuro con foto; Biografías móvil claro/oscuro con retrato, créditos y ficha; Economía escritorio claro con foto y créditos. Las cuatro plantillas originales se conservaron; Herramientas es una copia idéntica de IA. El tema exterior no se rediseñó.

## No republicar artículos antiguos

Los IDs históricos 8985266787281874156, 6180997457599458260, 7063370396731715399 y 748258695615951630 ya estaban LIVE antes de esta tarea. No se publicaron ni modificaron aquí. Las noticias de octubre ya exceden 120 horas y no tienen fecha original registrada en sus registros antiguos.

El lote nuevo de validación permanece DRAFT. El horario genera el lote de su fecha de Managua y consulta todas las entradas remotas; no promociona los borradores de otro día. Cada categoría tiene marcador por día, y se excluyen títulos, personajes y fuentes ya usados. No se cambia la fecha de una fuente para rejuvenecerla.

## Límites

24 intentos diarios en producción y 32 en validación; pausa de 13 segundos, sin respaldo de pago, búsqueda facturable ni generación de imágenes. Si faltan fuentes, fotografías, cuota o revisión, el lote se detiene. Actions puede retrasar el horario; la primera ejecución programada todavía no se ha observado. ENABLE_PUBLISH=false permite detener publicaciones y comentar schedule detiene nuevas ejecuciones por horario.

## Confirmación final de activación

[Readiness posterior a la activación, intento 2](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42149081027/attempts/2), job 127669029426: FREE_TIER_CONFIRMED=true, ENABLE_PUBLISH=true, initial_validation=true, Blogger conectado, refresh_token_expires_in=null y modelo Gemini disponible. Blogger conserva 49 LIVE y 11 DRAFT; los cinco IDs nuevos siguen DRAFT.

Se comprobó en GitHub que Money Meets AI editorial está habilitado (opción Run workflow disponible) y que el archivo remoto contiene schedule con cron 17 14 * * *. El workflow editorial aún muestra cero ejecuciones; la primera programada está prevista para el 6 de noviembre a las 08:17 de Managua. Activado no significa que esa ejecución futura ya se haya completado.

