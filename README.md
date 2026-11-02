# Money Meets AI — agente editorial

Implementación inicial para [moneymeets-ai.blogspot.com](https://moneymeets-ai.blogspot.com/), inspeccionado el 1 de noviembre de 2026.

**Estado: publicación automática desactivada; validación inicial pendiente.**

Implementado en GitHub. Las 16 pruebas pasaron localmente y en Actions; Blogger conectado y cuatro borradores de maquetación creados, todos `DRAFT`. Falta `GEMINI_API_KEY` en el repositorio. AI Studio muestra Free Tier y cuota de 20 solicitudes diarias para el modelo configurado en Default Gemini Project. Falta verificar minutos disponibles/bloqueo de gasto en GitHub y ejecutar cuatro borradores completos con Gemini.

Se indexaron 31 artículos y se estudiaron 11 ejemplos reales. Las cuatro plantillas proceden de su HTML, con las variantes documentadas en [el informe editorial](docs/PLANTILLAS.md). El tema de Blogger controla cabecera, firma, fecha, navegación y modo claro/oscuro; el agente solo inserta el cuerpo y las etiquetas.

El lote previsto contiene IA, Economía, Tecnología y una Biografía al día. Herramientas de IA permanece inactiva. No existen integraciones de redes sociales.

## Qué está implementado

- Descubrimiento en RSS oficiales, consulta de documentos originales y trazabilidad de fuentes.
- Redacción con Gemini; evidencia literal y segunda revisión automática. Respaldo Groq opcional, desactivado.
- Imágenes previamente autorizadas o búsqueda en Commons con licencia comercial compatible, atribución y revisión visual automática. Generación de imágenes desactivada.
- Catálogo histórico, comparación de títulos y personajes, y marcadores por categoría/fecha para recuperar ejecuciones parciales.
- Inserción siempre como borrador; publicación separada con acta inicial y doble interruptor.
- Pruebas de conexión de solo lectura y cuatro borradores de maquetación explícitamente marcados «NO PUBLICAR».

## Empezar

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m editorial.agent --mode local
```

El modo local necesita la clave Gemini y la confirmación de nivel gratuito. Sin ellas se detiene. Nunca simula una conexión exitosa.

En GitHub, las comprobaciones se ejecutan con los cambios y la prueba de maquetación crea cuatro borradores utilizando la autorización de Blogger existente si sigue vigente. La producción solo tiene disparo manual: el horario está comentado. Los borradores de maquetación reutilizan imágenes de sus artículos de referencia y conservan sus créditos; no son artículos nuevos ni validan la redacción Gemini.

Consulta [conexiones, cuotas y puesta en marcha](docs/ACTIVACION.md) y [costes y limitaciones](docs/CUOTAS.md). Repositorio elegido: `Joehernandz505/money-meets-ai-publicador`, privado y previamente dedicado al proyecto.

## Límites que deben conocerse

Las revisiones con IA reducen errores, pero no garantizan veracidad. La prueba inicial exige revisión humana de cuatro artículos completos en Blogger. Si no hay evidencia, licencia, cuota o retrato auténtico, el lote se detiene; cuatro publicaciones diarias es el objetivo, no una garantía a costa de la calidad. El código no promete coste cero de una cuenta cuya facturación todavía no se ha inspeccionado.

La cola biográfica inicial contiene cinco personajes nuevos con fuentes de NASA y CHM; al agotarse intenta descubrir perfiles en el listado oficial de premios de CHM. Si no hay un candidato verificable, solicita mantenimiento en lugar de repetir uno. Las fuentes institucionales antiguas pueden describir cargos de otra fecha: el agente debe fecharlos y no convertirlos en cargos actuales.

Los artículos, fotografías y CSS de `evidence/` conservan los derechos originales. Son referencias del proyecto, no recursos con una licencia nueva de redistribución.
