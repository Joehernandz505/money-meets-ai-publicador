# Imágenes distintas y títulos en español — 7 de noviembre de 2026

## Error observado

Las entradas de NVIDIA 6G (5633923138893261892) y herramientas Gemini
(555619855931325802) compartían exactamente el mismo archivo de Wikimedia.
El título de Gemini conservaba «Cost per task» en inglés. Comprobar que cada
entrada tuviera una imagen no detectaba la reutilización entre categorías.

## Corrección integrada al publicador diario

- Identidad estable del archivo original de Commons, independiente del servidor,
  tamaño de miniatura, parámetros de seguimiento y codificación de espacios.
- Comprobación adicional de SHA-256 cuando está disponible, para bytes idénticos
  alojados bajo otras URLs. No se presenta como un detector visual de todos los recortes.
- Historial formado por registros del agente y fotos principales del catálogo real
  de Blogger, incluidos borradores y entradas creadas manualmente.
- Reserva de imágenes dentro del lote: cada categoría excluye las ya elegidas
  por las anteriores, también al recuperar contenido guardado.
- Los candidatos usados se descartan antes de descargarlos o gastar una revisión
  visual en Gemini. Una comprobación final del lote precede toda inserción y publicación.
- Filtro de procedencia para evitar reutilizar fotografías de expedientes EFTA/FBI
  como material genérico en noticias no relacionadas.
- Prompt y revisión semántica exigen título en español, conservando nombres propios
  y marcas; guardia explícita para frases sin traducir como «Cost per task».

## Recuperación de imágenes elegibles

Las búsquedas de Commons solicitan más candidatos por término y prueban alternativas
fotográficas específicas de cada categoría. El máximo de revisiones visuales no se
aumenta: los candidatos adicionales solo ayudan a encontrar archivos con licencia,
crédito y relevancia aceptables sin consumir llamadas de revisión innecesarias.
Se mantiene el bloqueo si no aparece una imagen segura; no se repiten fotos usadas
ni se sustituye el retrato auténtico exigido para biografías.

## Cambio auditado sobre las dos entradas LIVE

Se prepara un PATCH limitado a título y bloque de foto/créditos. Se comprueban
hash original, ID, estado, URL y una lectura fresca antes de escribir. No se insertan
artículos ni se usa publish. La verificación posterior exige misma URL, misma fecha
de publicación, estado LIVE y contenido exacto esperado. Una repetición reconoce
el cambio ya aplicado y no vuelve a escribir. Los registros y copias de recuperación
se sincronizan con la corrección.

Las fotos de reemplazo fueron inspeccionadas y no figuraban en las 65 entradas
públicas comprobadas:

- Gemini: Aleksi Tappura, portátil en un escritorio, CC0.
  https://commons.wikimedia.org/wiki/File:Laptop_on_a_desk_(Unsplash).jpg
- NVIDIA: Deavmi, estación base celular en Brandwacht (2016), CC BY-SA 4.0.
  https://commons.wikimedia.org/wiki/File:Cellular_base_station.jpg

Los pies indican que son fotografías de archivo; no muestran una prueba de Gemini
ni equipamiento NVIDIA o una red 6G. Créditos y licencias se conservan en el HTML.

68 pruebas locales correctas: incluye el caso exacto de miniaturas distintas del
mismo archivo, historial de borradores/manuales, bloqueo del lote antes de escribir,
descarte antes de revisión visual, corrección sin editar el cuerpo, detección de
ediciones externas e idempotencia del PATCH. La comprobación pública posterior
es independiente de los tests con respuestas simuladas.

## Resultado real

Workflow 42411869876 completado correctamente. Las dos entradas permanecen LIVE,
con las imágenes nuevas y el título de Gemini en español. El feed público confirma
las cinco imágenes principales distintas, mismo cuerpo fuera de foto/créditos,
mismas URLs y fecha/hora original hasta el segundo. Blogger normaliza la fracción
de milisegundos al actualizar mediante su API; las entradas no se republicaron.

Evidencia: `evidence/live-media-correction-2026-11-07.json` y
`evidence/media-uniqueness-check-2026-11-07.json`. El contador de Gemini siguió en
50: la corrección no consumió llamadas de generación. El workflow de corrección
queda manual para evitar nuevas ejecuciones por edición de su archivo; el cron
normal de publicación sigue activo y usa los nuevos controles.
