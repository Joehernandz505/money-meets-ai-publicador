# Coste cero: comprobación del 1 de noviembre de 2026, Managua

## Estado observado de las cuentas

GitHub Free: 0 USD/mes. Actions muestra 0 USD facturables; consumo bruto 0,23 USD compensado íntegramente por 0,23 USD de descuentos incluidos. Uso de cómputo incluido: 0,23 de 12 USD (2 %); almacenamiento 0 de 0,5 GB. El presupuesto de Actions de toda la cuenta es 0 USD y muestra «Usage blocked» para gasto adicional. No se aumentó ni eliminó ese límite. El reinicio mostrado era dentro de 29 días. Estas cifras son una observación de esta cuenta, no precios universales por minuto.

Google AI Studio, pantalla Facturación: «No hay una cuenta de facturación». Ambos proyectos inspeccionados figuraban en Nivel gratuito. Gemini 3.5 Flash Lite se probó con generación real; cuotas observadas: 15 RPM, 250.000 TPM de entrada y 500 RPD. Entrada y salida gratuitas según la [tarifa oficial](https://ai.google.dev/gemini-api/docs/pricing). El intento previo con 2.5 Flash Lite falló con 404 pese a figurar en el catálogo; no se usa ese modelo.

## Límites del agente

Techo de producción de 24 llamadas por día del Pacífico; pruebas de borrador, 32. Contador persistido antes de cada intento. El desarrollo consumió 13 intentos y la recuperación de los cuatro borradores no repitió generaciones. Pausa de 13 segundos entre llamadas, sin reintentos ilimitados. No se usa búsqueda facturable del modelo, caché de pago ni generación de imágenes. Respaldo Groq apagado y modelo vacío.

Workflow editorial limitado a 10 minutos por ejecución: hasta 310 minutos en 31 ejecuciones, además de pruebas y comprobaciones. Sin subida de artifacts. La cuota es compartida con otros usos de la cuenta; no se garantiza disponibilidad perpetua. Si se agota la cuota gratuita, se detiene, sin comprar capacidad.

Un presupuesto de alertas de Google Cloud no es un límite duro. Aquí el control de coste Gemini es no tener facturación vinculada; en GitHub se comprobó también el bloqueo del gasto adicional. [GitHub: presupuestos y bloqueo de uso](https://docs.github.com/en/billing/concepts/budgets-and-alerts).

## Autorización de Blogger

El cliente de escritorio pertenece al proyecto money-meets-ai, número 20648587919, coincidente con el cliente usado por Actions. El 1 de noviembre se observó modo Prueba y el servidor OAuth devolvió refresh_token_expires_in=92362 segundos. Con autorización explícita del propietario se completaron los enlaces existentes de página principal/privacidad y el dominio del blog, y se pasó la app a Producción. Una nueva renovación de acceso después del cambio devolvió todavía 91913 segundos: el token antiguo NO perdió su caducidad. Es necesario obtener un refresh token nuevo bajo Producción y guardarlo en GitHub antes de activar el horario.

[Google: caducidad de refresh tokens](https://developers.google.com/identity/protocols/oauth2#expiration). Producción no significa acceso irrevocable: el propietario puede revocarlo y otras condiciones de Google pueden invalidarlo.
