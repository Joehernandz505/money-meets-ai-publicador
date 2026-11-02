# Inspección editorial y visual — 1 de noviembre de 2026

## Método y alcance

Se consultó la portada y el feed público JSON de Blogger con 31 entradas. Se inspeccionó el HTML de 11 artículos: dos de IA, dos de Economía, dos de Tecnología y las cinco biografías. Las etiquetas se solapan: IA 10, Economía 10, Tecnología 12 y Biografías 5; sumarlas no da el total de artículos. `data/existing.json` contiene el índice con URL, fecha y etiquetas. `evidence/samples.json` registra encabezados, estilos, imágenes y extensiones. Se revisaron además la política editorial y la página del autor. No se usaron las afirmaciones del chat anterior como evidencia del formato.

La inspección de navegador confirma portada y páginas individuales. Las observaciones de contenido no certifican la exactitud histórica de cada artículo publicado: se usan como referencia de diseño y voz, nunca como fuente factual para nuevas noticias.

## Muestra representativa

| Categoría | Referencias observadas | HTML conservado |
|---|---|---|
| IA | [Wikimedia y reutilización de fuentes](https://moneymeets-ai.blogspot.com/2026/10/wikimedia-pide-distinguir-entre.html), 31/10; [Ingeniería de contexto](https://moneymeets-ai.blogspot.com/2026/10/ingenieria-de-contexto-por-que-darle.html), 29/10 | post-3 y post-8 |
| Economía | [Perspectivas de Nicaragua](https://moneymeets-ai.blogspot.com/2026/10/nicaragua-preve-crecer-entre-35-y-45-en.html), 31/10; [Remesas](https://moneymeets-ai.blogspot.com/2026/10/enviar-remesas-por-que-una-comision-de.html), 29/10 | post-2 y post-7 |
| Tecnología | [Cable Canadá–UE](https://moneymeets-ai.blogspot.com/2026/10/canada-y-la-union-europea-exploran-un.html), 31/10; [Passkeys](https://moneymeets-ai.blogspot.com/2026/10/passkeys-como-iniciar-sesion-sin.html), 29/10 | post-1 y post-6 |
| Biografías | [Tim Berners-Lee](https://moneymeets-ai.blogspot.com/2026/10/tim-berners-lee-el-creador-de-la-web.html); [Grace Hopper](https://moneymeets-ai.blogspot.com/2026/10/grace-hopper-la-pionera-que-acerco-la.html); [Warren Buffett](https://moneymeets-ai.blogspot.com/2026/10/warren-buffett-como-convirtio-una.html); [Fei-Fei Li](https://moneymeets-ai.blogspot.com/2026/10/fei-fei-li-la-cientifica-que-quiere-que.html); [Jensen Huang](https://moneymeets-ai.blogspot.com/2026/10/jensen-huang-de-los-videojuegos-al.html) | post-0, post-5, post-9, post-10 y post-11 |

## Tema exterior, compartido

- Marca «Money Meets AI», lema «EL FUTURO TIENE CONTEXTO.»; título de portada «El futuro, en perspectiva.».
- Tipografía `Arial,Helvetica,sans-serif`. Variables de CSS: acento `#c8f750`, texto `#17201b`, papel `#f6f7f2`, superficie blanca, secundario `#535d55`, borde `#dce1d8`, radio general 16 px.
- Modo oscuro observado: fondo verde muy oscuro, superficies verdes, texto claro y acento lima. El CSS del tema sobreescribe fondos y colores del cuerpo del artículo; no debe duplicarse en el HTML de cada entrada.
- Portada con historia destacada de gran imagen, rejilla de historias, categorías y módulo de biografías. Barra superior de mercados de 80 px. Estos módulos pertenecen al tema y quedan fuera del publicador.
- En detalle: categoría, H1 grande, firma Joe enlazada y fecha; cuerpo de lectura, etiquetas, comentarios y regreso al inicio. No insertar un segundo H1 ni una firma humana ficticia en el cuerpo.

## Noticias y explicadores: secuencia real

1. Entradilla en un párrafo: `font-size:20px;line-height:1.6`. Parte de una situación reconocible y plantea por qué interesa el tema.
2. `figure` con imagen limpia y texto alternativo descriptivo; las muestras recientes usan margen vertical 30 px e imagen `display:block;width:100%;height:auto;border-radius:14px`. Algunas muestras anteriores solo usan ancho 100 % y altura automática.
3. Pie: tamaño 13 px, interlineado 1,5, color `#535d55`, margen superior 10 px en los artículos recientes. Las ilustraciones sintéticas se identifican y aclaran que no documentan hechos reales.
4. Cinco subtítulos H2 en las seis muestras de noticias/explicadores. Desarrollo con párrafos, definiciones sencillas, ejemplos identificados y límites de lo conocido. No hay títulos de sección fijos comunes: dependen del asunto.
5. Citas y tablas cuando ayudan. Los artículos recientes usan cita con borde izquierdo lima de 4 px, fondo `#edf1e8`, margen 28 px y relleno 16×22 px. Las tablas recientes están en contenedor horizontal, ancho 100 %, bordes colapsados y celdas con relleno 12 px; las anteriores usan tablas sin estilos inline. Las citas no son obligatorias.
6. Fuentes al final. Variantes: `div` de 14 px con color secundario y margen superior 30 px; o `p/small`. Enlaces a documentos concretos; fechas de revisión y distinción entre datos de fuente y ejemplos propios.
7. Recuadro «Para seguir entendiendo» con dos enlaces internos: borde 1 px `#dce1d8`, radio 12 px, margen vertical 36 px y relleno 22 px. En muestras anteriores es `section` y H2 de 23 px; en las recientes es `div` y H2 con margen superior cero.

Las extensiones observadas, incluyendo fuentes y relacionados, van de 530 a 782 palabras en estas seis muestras. Es una medición, no una regla antigua inventada. El prompt favorece profundidad comparable; no añade un mínimo editorial retrospectivo.

## Biografías: variantes verificadas

La entradilla usa 22 px e interlineado 1,55. Aparecen retratos auténticos con procedencia, autor, fecha de archivo cuando consta, licencia y modificaciones. No reemplazar retratos por personas sintéticas.

Tim Berners-Lee muestra una ficha oscura inline: fondo `#17201b`, texto `#f6f7f2`, borde superior 3 px lima, radio 16 px, relleno 26 px, margen 28 px. Rótulo de 12 px con espaciado de letras 2 px. Seis campos: nacimiento, lugar, formación, aporte principal, proyectos y actualización.

Grace Hopper, Buffett, Fei-Fei Li y Huang usan `.bio-facts`: rejilla de dos columnas, separación 16 px, relleno 24 px, fondo `#f6f7f2` y radio 12 px. En pantallas de hasta 720 px pasa a una columna. Los nombres de los campos varían. Huang añade `.bio-timeline`, con borde izquierdo lima de 2 px y relleno izquierdo 24 px. Buffett presenta la foto con ancho automático y altura máxima 520 px. No hay una cronología obligatoria para todas las biografías.

Cinco o seis H2 narrativos, además del bloque final de relacionados. Incluyen trayectoria, contribuciones, influencia y contexto actual cuando existe evidencia. Se distinguen participación de una empresa, inversión corporativa e inversión personal. Las cinco extensiones medidas van de 629 a 908 palabras.

## Decisión de implementación

Las plantillas de `templates/` se extrajeron de los cuatro artículos del 31/10, uno por categoría, conservando las envolturas originales de entradilla, figura, ficha, fuentes y relacionados. El agente sustituye contenido, no el tema. Las variantes anteriores se conservan en `evidence/`; no se afirma que la ficha oscura haya sido la única plantilla usada.

La primera versión genera H2 y párrafos, con tablas y citas opcionales cuyas envolturas se extrajeron de la muestra de Economía y se guardaron en `templates/modules.json`. Las citas publicadas deben aparecer literalmente en la fuente y sumar como máximo 25 palabras por fuente. La cronología de Huang se conserva como variante de referencia, sin imponerla a cada perfil. La validación visual de los cuatro borradores decidirá si la variante más reciente es la adecuada. Los formatos no incluyen un bloque de redes, emojis sistemáticos ni CTA comercial obligatorio: no se observaron esas reglas.

La declaración de apoyo sustancial de IA se incorpora al bloque existente de fuentes conforme a la [política editorial](https://moneymeets-ai.blogspot.com/p/politica-editorial.html). No se inventa revisión humana. La API inserta título, cuerpo y etiquetas; no promete un campo SEO de Blogger no expuesto por el método utilizado.
