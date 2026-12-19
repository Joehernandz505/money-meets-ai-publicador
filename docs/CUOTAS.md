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

El límite local de producción se aumentó de 24 a 40 y luego a 50 intentos diarios el 14 de diciembre de 2026; validación conserva 32. Se cuentan antes de enviar, con pausa de 13 segundos. El workflow reserva 10 intentos para su segunda ejecución: la de las 08:17 de Managua se limita a 40 y la de las 14:17 puede usar hasta 50 acumulados. El máximo de 50 ya se había observado en una validación anterior; el máximo histórico de 500 RPD mostrado por AI Studio para el modelo en la revisión del 5 de noviembre también es histórico, no una confirmación de los límites activos de hoy. El cliente puede usar el respaldo Groq solo con su nivel gratuito confirmado; ante su rechazo se registra el HTTP y se corta el reintento de esa categoría, sin ocultar el fallo. No se activa ningún proveedor de pago, generación de imágenes ni búsqueda facturable. El límite local no aumenta la cuota del proveedor: si este responde con límite, o las revisiones necesitan más intentos, se aplazan categorías en vez de omitir controles.

El workflow editorial tiene un máximo de 25 minutos por ejecución; no hay subida de artifacts. La disponibilidad futura no está garantizada.

## OAuth

Readiness del 5 de noviembre: Blogger conectado al blog configurado, refresh_token_expires_in=null. El permiso nuevo ya no presenta la caducidad corta del antiguo emitido en Prueba. La app está en Producción; Google o el propietario pueden revocar el acceso. No se guardan secretos en esta documentación.
