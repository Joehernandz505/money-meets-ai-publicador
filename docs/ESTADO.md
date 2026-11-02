# Estado verificado — 1 de noviembre de 2026, Managua

El agente quedó instalado en [Joehernandz505/money-meets-ai-publicador](https://github.com/Joehernandz505/money-meets-ai-publicador). La publicación automática permanece desactivada.

## Completado

- Índice de los 31 artículos existentes y análisis de 11 muestras de las cuatro categorías.
- Plantillas HTML extraídas y documentación de sus variantes visuales.
- Implementación del lote de cuatro categorías, incluida biografía diaria; categoría futura inactiva y sin redes sociales.
- Dieciséis pruebas locales y [comprobación correcta en GitHub](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/41364957335).
- [Conexión con Blogger verificada](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/41364957451), reutilizando los secretos existentes sin mostrar sus valores.
- [Cuatro borradores de maquetación creados](https://github.com/Joehernandz505/money-meets-ai-publicador/actions/runs/41364957337), visibles en Blogger y marcados «PRUEBA VISUAL — NO PUBLICAR». Siguen existiendo 31 artículos publicados; no se añadió ninguno público.
- Inspección directa del nivel gratuito y cuotas de AI Studio, sin revelar ni copiar claves. Modelo configurado: 10 RPM, 250.000 TPM y 20 RPD. Generación de imágenes: cero cuota en los modelos revisados.

## Borradores de prueba

| Categoría | ID | Abrir en Blogger |
|---|---|---|
| IA | 3552624244460635357 | [Editar/revisar](https://www.blogger.com/blog/post/edit/2588723661486266159/3552624244460635357) |
| Economía | 8998048673403088730 | [Editar/revisar](https://www.blogger.com/blog/post/edit/2588723661486266159/8998048673403088730) |
| Tecnología | 1205783782713768758 | [Editar/revisar](https://www.blogger.com/blog/post/edit/2588723661486266159/1205783782713768758) |
| Biografías | 2337829682820562471 | [Editar/revisar](https://www.blogger.com/blog/post/edit/2588723661486266159/2337829682820562471) |

Estos cuatro borradores son pruebas del diseño con contenido de relleno explícito, no artículos generados por Gemini ni perfiles nuevos. Sus IDs no se usarán como aprobación factual en `validation.json`.

Se repitió la prueba de maquetación: recuperó los mismos cuatro IDs sin crear duplicados. La ficha biográfica se comprobó en la vista previa real de Blogger, en escritorio y smartphone con tema oscuro; sigue pendiente la revisión visual completa de los cuatro artículos definitivos.

## Pendiente para completar la validación

1. Guardar en GitHub una clave del proyecto Gemini gratuito como `GEMINI_API_KEY`, mediante la interfaz segura de secretos. Nunca enviarla al chat.
2. Comprobar minutos disponibles y gasto adicional bloqueado en la cuenta GitHub. Su página de facturación requiere iniciar sesión en el navegador.
3. Probar acceso al modelo con esa clave, asociar su proyecto y confirmar el nivel gratuito. Solo entonces establecer `FREE_TIER_CONFIRMED=true`.
4. Crear los cuatro artículos completos en modo borrador, revisar hechos y licencias, comparar con el diseño del blog y probar recuperación sin duplicados.
5. Registrar la validación inicial con sus cuatro IDs y activar posteriormente los dos interruptores. Mientras falte cualquiera de esos pasos, no se publicará contenido automáticamente.

La responsabilidad editorial sigue en el administrador. Una segunda llamada al modelo no equivale a una revisión profesional ni garantiza que toda afirmación sea verdadera.
