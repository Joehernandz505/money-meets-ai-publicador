# Estado verificado — 1 de noviembre de 2026, Managua

**Cuatro borradores revisados y coste cero comprobado. App Google en Producción. Activación pendiente únicamente de renovar y guardar el permiso antiguo de Blogger, que conserva su caducidad corta.**

Noticias con máximo de cinco días exactos, priorizando las más recientes. El control vuelve a ejecutarse antes de publicar y bloquea borradores de validación sin fecha original registrada. Sin redes sociales; Herramientas de IA apagada.

La revisión detallada está en [REVISION-INICIAL.md](REVISION-INICIAL.md); los límites y evidencia de cuentas en [CUOTAS.md](CUOTAS.md). El horario sigue comentado y approved=false; no se publicó ningún artículo. Blogger mantiene 31 entradas publicadas y 9 borradores.

Repositorio: [Joehernandz505/money-meets-ai-publicador](https://github.com/Joehernandz505/money-meets-ai-publicador).

## Borradores completos actuales

| Categoría | Artículo | Estado |
|---|---|---|
| IA | [El marco de sueño: una nueva técnica para que los modelos de lenguaje conserven conocimientos](https://www.blogger.com/blog/post/edit/2588723661486266159/8985266787281874156) | DRAFT |
| Economía | [La adopción de la inteligencia artificial en Europa: tendencias y financiación](https://www.blogger.com/blog/post/edit/2588723661486266159/6180997457599458260) | DRAFT |
| Tecnología | [NIST publica su guía para adoptar estándares de criptografía poscuántica](https://www.blogger.com/blog/post/edit/2588723661486266159/7063370396731715399) | DRAFT |
| Biografías | [Katherine Johnson: las matemáticas detrás de los vuelos espaciales](https://www.blogger.com/blog/post/edit/2588723661486266159/748258695615951630) | DRAFT |

## Comprobaciones completadas

- Gemini: clave válida, generación real y Free Tier sin cuenta de facturación.
- GitHub: plan Free; 0 USD facturables, cuota incluida disponible y gasto adicional de Actions bloqueado a 0 USD.
- Cuatro borradores completos y corregidos revisados con el tema real; fotos, créditos, fuentes y enlaces comprobados.
- Repetición del lote: mismos cuatro IDs, sin duplicados ni nuevas generaciones.
- 20 pruebas correctas localmente; comprobaciones de seguridad y conexión también correctas en GitHub.
- App OAuth money-meets-ai pasada a Producción con autorización explícita del propietario. No se amplió el alcance Blogger ni se activó facturación.

## Paso que falta

Google devolvió todavía refresh_token_expires_in para el permiso emitido en Prueba, incluso después de cambiar a Producción. Se debe obtener un token nuevo y guardarlo como GOOGLE_REFRESH_TOKEN en GitHub. No compartirlo en chats. El auxiliar de renovación de esta carpeta permite hacerlo con el JSON original del cliente de escritorio, sin escribir tokens en archivos ni publicar contenido.

Después: ejecutar readiness, comprobar que ya no existe caducidad corta, cerrar la validación y activar cuatro artículos al día a las 08:17 de Managua. La autorización del propietario para activar ya fue recibida; no necesita solicitarse de nuevo si se mantiene el alcance acordado.
