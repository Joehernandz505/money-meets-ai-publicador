# Cuotas verificadas — 5 de noviembre de 2026, Managua

Se accedió por el navegador integrado a las pantallas autenticadas de GitHub y Google AI Studio; la vía anterior con Edge no permitía verificarlas.

## GitHub

Cuenta Joehernandz505: GitHub Free, 0 USD/mes. [Facturación](https://github.com/settings/billing): Actions muestra 0 USD facturables; consumo bruto mostrado de 0,31 USD, descuentos incluidos de 0,34 USD y cómputo incluido consumido de 0,34 sobre 12 USD (3 %). Son campos observados en la pantalla, que pueden actualizarse con distinto retraso; no son una tarifa universal ni una promesa de saldo futuro. Almacenamiento: 0 de 0,5 GB; reinicio indicado en 25 días.

[Presupuestos](https://github.com/settings/billing/budgets): el presupuesto de Actions para toda la cuenta es 0 USD y muestra Usage blocked para gasto adicional. No se cambió ese límite ni se añadió facturación.

## Gemini

[AI Studio, Facturación](https://aistudio.google.com/billing): No hay una cuenta de facturación. En [límites del proyecto money meets ai](https://aistudio.google.com/rate-limit?timeRange=last-28-days&project=gen-lang-client-0927036195) se observó Nivel gratuito y Gemini 3.5 Flash Lite con límites 15 RPM, 250.000 TPM de entrada y 500 RPD. La pantalla de máximos de los últimos 28 días mostraba 3 RPM, 34,28K TPM y 12 RPD; estos máximos históricos no equivalen al consumo del día actual. La cuenta contiene otros proyectos; no se confunde el Default Gemini Project con money meets ai.

La [documentación oficial](https://ai.google.dev/gemini-api/docs/rate-limits) indica que los límites activos se consultan en AI Studio. El catálogo de modelos no basta para certificar el nivel gratuito.

## Controles del repositorio

Se creó y verificó FREE_TIER_CONFIRMED=true después de las comprobaciones anteriores. Se creó y verificó ENABLE_PUBLISH=false durante las pruebas. Tras completar la revisión de cinco borradores y la recuperación sin duplicados, se guardó y verificó ENABLE_PUBLISH=true y se habilitó el cron 17 14 * * * (08:17 de Managua), con primera ejecución prevista el 6 de noviembre; aún no observada. No se cambiaron secretos ni permisos OAuth.

Se mantienen 24 intentos diarios de producción y 32 de validación, contados antes de enviar, con pausa de 13 segundos. Sin generación de imágenes, búsqueda facturable, caché de pago ni respaldo Groq habilitado. Cinco artículos pueden requerir más correcciones de las que permita el tope; se detiene en lugar de comprar capacidad o omitir revisiones.

El workflow editorial conserva un máximo de 10 minutos: hasta 310 minutos en 31 ejecuciones, más pruebas y validaciones, compartidos con el resto de usos de la cuenta. No hay subida de artifacts. La disponibilidad futura no está garantizada.

## OAuth

Readiness del 5 de noviembre: Blogger conectado al blog configurado, refresh_token_expires_in=null. El permiso nuevo ya no presenta la caducidad corta del antiguo emitido en Prueba. La app está en Producción; Google o el propietario pueden revocar el acceso. No se guardan secretos en esta documentación.
