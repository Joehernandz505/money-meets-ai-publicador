# Estado verificado — 5 de noviembre de 2026, Managua

**Publicación automática todavía no activada. El propietario solicita ahora cinco artículos diarios: IA, Herramientas de IA, Tecnología, Biografías y Economía, a las 08:17 de Managua (cron UTC `17 14 * * *`), sin redes sociales.**

## Evidencia reciente

Readiness reejecutado el 5 de noviembre a las 19:27 de Managua con los secretos actuales:
[ejecución, intento 2](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/41371969618/attempts/2), job 127650824181.

- Blogger conectado al blog configurado; proyecto OAuth 20648587919.
- Google devuelve `refresh_token_expires_in=null`; no se observa la caducidad corta anterior. Esto no garantiza que el permiso nunca pueda revocarse.
- Gemini: catálogo HTTP 200 y modelo configurado disponible. Esta comprobación no genera texto ni certifica cuotas o facturación.
- Blogger: 49 entradas LIVE y 6 DRAFT.
- Los cuatro IDs de la revisión inicial figuran LIVE: 8985266787281874156 (IA), 6180997457599458260 (Economía), 7063370396731715399 (Tecnología), 748258695615951630 (Katherine Johnson). No fueron publicados por esta comprobación; no se debe afirmar quién los publicó sin evidencia adicional.
- Las 20 pruebas locales pasan; agent.py, tests/test_agent.py y config.json coinciden por SHA de blob con la versión remota inspeccionada.
- En el entorno de readiness, FREE_TIER_CONFIRMED y ENABLE_PUBLISH estaban vacíos: ambos controles resultan false.

## Contenido antiguo

Los artículos de IA y Tecnología usan noticias del 27 de octubre, y Economía del 30 de octubre, según la revisión inicial: ya exceden 120 horas. Sus registros no incluyen news_published_at. No reutilizar, rejuvenecer ni republicar esos artículos. La biografía de Katherine Johnson ya está publicada y debe excluirse de nuevas selecciones.

## Pendientes para cinco artículos

La autorización condicionada del propietario sigue vigente y ahora incluye expresamente Herramientas de IA. No hace falta solicitar otra aprobación del alcance.

La implementación se adaptó a cinco categorías; Herramientas de IA utiliza el mismo HTML de la plantilla IA. La aprobación exige ahora cinco IDs distintos y sus categorías. Se añadieron exclusiones de fuentes ya usadas entre categorías y en Blogger. Las 27 pruebas locales pasan, incluida una prueba con Blogger y Gemini simulados que crea y recupera cinco borradores sin duplicados ni publicación de artículos antiguos. Esta prueba NO equivale a validar un lote real. Falta generar y revisar un lote real de cinco, verificar su diseño en Blogger y reconfirmar cuotas. El workflow draft-validation ahora consulta FREE_TIER_CONFIRMED de GitHub, sin true fijado en código; incluye preflight sin generación y segunda ejecución para recuperación.

La evidencia de coste cero en CUOTAS.md es del 1 de noviembre, no una comprobación actual. Falta reconfirmar cuenta Gemini sin facturación, cuota disponible y bloqueo de gasto adicional en GitHub. No establecer FREE_TIER_CONFIRMED=true sin esa comprobación.

Solo tras superar esas condiciones: cerrar validation.json, establecer las variables y habilitar el cron. El horario permanece comentado y approved=false. El conector rechazó la consulta directa a actions/variables; se leerá su efecto mediante el entorno real de Actions. No se publica ningún contenido como parte de esta actualización de estado.

## Comprobación tras la adaptación

Commit f2b0814f2806bc86dfae4cf3be21609562309a02: [pruebas correctas en Actions](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42145464258), [readiness correcto](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42145464095). Confirma nuevamente 49 LIVE y 6 DRAFT; OAuth sin vencimiento corto y modelo Gemini disponible. FREE_TIER_CONFIRMED y ENABLE_PUBLISH siguen vacías.

[Primer preflight real](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42145464171): fuentes recientes disponibles para IA, Tecnología, Biografías y Economía; fallo de acceso a la fuente de Herramientas de IA. La ejecución no generó ni insertó artículos. Se añadió recuperación mediante el siguiente candidato oficial accesible, con prueba específica.

La consulta alternativa de variables y facturación por el conector fue rechazada por endpoints no admitidos. Readiness sí comprueba el valor efectivo de las variables, pero no certifica la facturación. Los límites activos de Gemini se consultan por proyecto en [AI Studio](https://ai.google.dev/gemini-api/docs/rate-limits); la tarifa pública no sustituye esa comprobación.

## Cuotas y variables resueltas

El navegador integrado permitió comprobar las cuentas autenticadas: GitHub Free, Actions 0 USD facturables, cuota incluida disponible y presupuesto adicional de 0 USD con Usage blocked. Gemini money meets ai: Nivel gratuito, sin cuenta de facturación; 15 RPM, 250K TPM y 500 RPD para Gemini 3.5 Flash Lite. Evidencia detallada actualizada en CUOTAS.md.

Se crearon y verificaron FREE_TIER_CONFIRMED=true y ENABLE_PUBLISH=false. No se tocaron secretos, permisos ni límites de gasto.

[Segundo preflight de cinco categorías correcto](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/42145681703). El intento posterior con gratuidad confirmada llegó a Gemini y se detuvo con HTTP 503 en la primera redacción: 1 intento persistido en data/state.json, sin nuevas inserciones. Se reintentará sin reiniciar el contador; los workflows ahora consultan main actualizado al comenzar para recuperar el presupuesto y estado más recientes.
