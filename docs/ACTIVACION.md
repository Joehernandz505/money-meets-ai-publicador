# Activación — punto actual

El propietario ya autorizó la activación condicionada y el paso de OAuth a Producción. No volver a pedir esas aprobaciones. La app de Google ya está en Producción, pero el refresh token guardado aún conserva un vencimiento de unas 26 horas: se comprobó con Google después del cambio. Falta renovarlo y guardar el nuevo valor como secreto GOOGLE_REFRESH_TOKEN.

El auxiliar `renovar_blogger.py` es de uso interactivo del propietario: necesita su JSON original del cliente de escritorio. Abre el consentimiento de Google, comprueba acceso al blog correcto y entrega el permiso solo en memoria para copiarlo a GitHub. No imprime claves, no guarda archivos de tokens y no crea artículos. El propietario debe introducir y guardar la credencial nueva; no pegarla en el chat.

Antes de terminar: ejecutar readiness con el nuevo secreto, comprobar persistencia, actualizar oauth_persistence_checked/approved y responsable de revisión, poner FREE_TIER_CONFIRMED=true y ENABLE_PUBLISH=true, habilitar el cron 17 14 * * * (08:17 Managua). Los borradores de validación antiguos quedan fuera de publicación si vencieron o no registran fecha original.

Noticias: máximo 120 horas desde publicación original, última novedad oficial disponible primero. Las biografías mantienen sus fechas históricas y una actualización no se considera noticia nueva. Cuatro categorías diarias, sin redes sociales y sin Herramientas de IA.

---

# Conexiones y validación antes de activar

## Repositorio y secretos

Se reutiliza `Joehernandz505/money-meets-ai-publicador` porque ya estaba dedicado a Blogger y tuvo una prueba correcta el 26 de octubre, hora de Managua (27/10 UTC). Aquella prueba no demuestra que el token siga vigente. La conexión GitHub de esta sesión permite trabajar con el repositorio, no leer el valor de sus secretos.

En Settings → Secrets and variables → Actions, utilizar los secretos:

- `GEMINI_API_KEY`: clave de un proyecto gratuito de Google AI Studio sin facturación vinculada. No pegarla en chats, código o incidencias.
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`: nombres que ya usa el publicador anterior. La nueva implementación también acepta `BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET`, `BLOGGER_REFRESH_TOKEN` como alternativa.
- `GROQ_API_KEY`: solo si posteriormente se decide usar respaldo gratuito. No es necesario para arrancar.

Variables: `FREE_TIER_CONFIRMED=true` solo después de comprobar el proyecto. `ENABLE_PUBLISH=false` durante toda la validación. `GROQ_FREE_TIER_CONFIRMED` se deja sin configurar.

No hace falta ampliar permisos si los secretos Blogger existentes siguen funcionando. Si caducaron, habilitar Blogger API v3 y autorizar OAuth con `https://www.googleapis.com/auth/blogger` para la cuenta administradora del blog `2588723661486266159`. Este alcance permite escritura en los blogs autorizados de esa cuenta; el código comprueba el ID y URL de este blog. No existe un alcance de API que solo cree borradores. Usar acceso offline para renovar tokens sin guardar contraseñas. El propietario debe completar el consentimiento de Google y guardar los secretos.

[Documentación OAuth](https://developers.google.com/identity/protocols/oauth2#expiration): una app externa en estado Testing puede entregar refresh tokens que expiran a los siete días para este alcance. Resolver la configuración de consentimiento adecuada y comprobar persistencia antes de activar la programación; no asumir que el éxito de hoy será permanente.

## Secuencia inicial

1. Ejecutar pruebas automáticas. La comprobación «Read-only connection readiness» verifica OAuth, acceso al blog, existencia de clave Gemini y disponibilidad del modelo sin generar ni publicar.
2. La comprobación «Four layout drafts - never publish» crea o recupera cuatro borradores de maquetación, marcados «NO PUBLICAR», con imágenes y créditos de los artículos de referencia. Abrirlos en Blogger y revisar con el tema real. No son borradores de noticias Gemini ni validan hechos nuevos.
3. Comprobar cuota y coste en AI Studio y GitHub. Validar el modelo configurado antes de poner `FREE_TIER_CONFIRMED=true`.
4. En «Money Meets AI editorial», ejecutar manualmente `mode=draft`. Se consultan todas las entradas públicas, programadas y borradores, se eligen temas nuevos y se preparan cuatro artículos completos. La redacción/revisión debe pasar en las cuatro categorías antes de la primera inserción. Si falla una, no se rellena con datos inventados.
5. Revisar los cuatro borradores completos: fidelidad visual, narración, fuentes que realmente sostienen cada cifra y fecha, biografía sin repetición, autenticidad del retrato, licencias y enlaces. Confirmar que apoyo IA está declarado y que no se atribuye revisión humana inexistente. Comprobar versiones móvil, escritorio, clara y oscura.
6. Repetir el modo borrador el mismo día: debe recuperar los cuatro IDs, sin duplicarlos. Probar interrupción después de una inserción y recuperación. Si una escritura pudo completarse pero no dejó registro, inspeccionar el marcador en Blogger; no volver a insertar a ciegas ni publicar un borrador sin registro.
7. Revisar minutos, errores y persistencia OAuth. Registrar la aprobación inicial en `validation.json`, con cuatro IDs de artículos completos (no los de maquetación), nombre del responsable y comprobaciones verdaderas.
8. Solo entonces cambiar `ENABLE_PUBLISH=true`, completar todas las banderas de validación y descomentar `schedule` en el workflow editorial. La configuración propuesta es un lote a las 08:17 de Managua, cuatro artículos al día. Los horarios de Actions pueden retrasarse; no equivalen a un SLA. Desactivan programaciones de repositorios públicos inactivos según sus reglas, si en el futuro cambia la visibilidad.

## Detener y recuperar

`ENABLE_PUBLISH=false` bloquea la publicación incluso si el horario está activo. Comentar `schedule` detiene nuevas ejecuciones por horario. Los borradores permanecen para revisión. Los artículos públicos no se eliminan automáticamente.

Cada categoría tiene un marcador por fecha de Managua. Reintentar el mismo día reutiliza entradas existentes. Si ya hay publicaciones de la ejecución, no las vuelve a publicar; si falta alguna, completa solo su categoría. Esto no crea una transacción atómica de cuatro publicaciones: un error de red durante la promoción puede dejar un lote parcialmente público, recuperable por IDs.

No modificar a mano el contenido de un borrador que vaya a promover el agente: su huella debe coincidir con la registrada. Si necesita corrección editorial, revisarlo y registrar una nueva versión conscientemente antes de publicar. Los borradores de días anteriores no se promocionan automáticamente como noticias de hoy.

## Categoría futura

`Herramientas de IA` está declarada con `enabled=false`, sin feed, menú, etiqueta publicada ni horario. Activarla requerirá otra revisión de formato; no se añade una quinta entrada diaria por accidente.
