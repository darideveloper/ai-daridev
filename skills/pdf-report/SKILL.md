---
name: pdf-report
description: Convierte markdown (notas de Obsidian o informes sueltos) a PDF con el estándar visual de Dari Developer — portada, colores de marca, logo en la esquina, cabecera corrida, numeración de página, tablas, callouts y código. Úsala siempre que haya que generar, exportar o imprimir un PDF a partir de markdown, o cuando se pida "pásalo a PDF", "exporta el informe", "genera el PDF del reporte".
license: MIT
compatibility: opencode
metadata:
  opencode/slash: "true"
  opencode/autoinvoke: "true"
---

# PDF Report — estándar de marca

Un comando, un CSS. Nada que decidir por documento: los colores, medidas y
muebles viven en `brand.css` y se aplican a todos los PDF.

## Uso

```bash
~/.agents/skills/pdf-report/scripts/md2pdf informe.md            # -> informe.pdf al lado
~/.agents/skills/pdf-report/scripts/md2pdf informe.md salida.pdf # ruta explícita
~/.agents/skills/pdf-report/scripts/md2pdf informe.md --toc      # con índice
```

El script imprime la ruta del PDF generado. Requisitos ya instalados:
`pandoc` y `weasyprint`. No instala nada, no usa red.

## Qué genera

| Elemento | Comportamiento |
|---|---|
| Portada | Automática si el `.md` tiene frontmatter (`title`, `subtitle`, `author`, `date`). Retícula cian de 15 mm, fila mono superior con logo 10 mm, kicker del subtítulo con regla de 48×2 px, título mono extrabold 33 pt y brazo `}` de marca al 6 % |
| Muebles | Logo 9 mm arriba-derecha, título corrido en mono arriba-izquierda, pie centrado `PÁG. 02 / 04 · DARI DEVELOPER · DARIDEVELOPER.COM` con hairline. **Nada de esto en la portada** |
| Colores | Tinta `#0B0E11`, texto `#16232C`, acento `#0E7490`, cian de marca `#67E8F9`, hairlines `#E8F1F6` |
| Tipografía | JetBrains Mono (h1/h2/h3, etiquetas, código, metadatos) e Inter (texto corrido). Inter viene incluida en `fonts/`; JetBrains se toma del sistema |
| Jerarquía | h1 mono 800 con regla cian encima; h2 mono 700 con hairline encima y subrayado cian al ancho del texto; h3 mono 700 en cian profundo |
| Obsidian | `[[wikilinks]]` → texto, `> [!warning]` y familia → callouts con color, `- [ ]`/`- [x]` → casillas, `==resaltado==` → fondo cian |
| Tablas | Estilo editorial sin relleno: cabecera mono versalita sobre regla cian, filas con hairlines, cifras tabulares; ≤10 filas no se parten, las largas repiten cabecera |
| Tablas anchas | Un bloque `::: {.wide}` con el título dentro lleva la tabla a A4 apaisada, en el mismo perfil tipográfico pero compacto (7,6 pt) |
| Código | Panel claro con marcador `▸` cian, borde hairline y monoespaciado 8 pt |

## Reglas para el agente

1. **Nunca inventes estilos por documento.** Si algo no encaja, se cambia
   `brand.css` (y con eso cambian todos los PDF), no un CSS ad-hoc suelto.
2. No añadas `--css` extra ni variables de color en el comando: el estándar es
   el estándar. Para una excepción puntual, pásale argumentos extra de pandoc,
   nada más.
3. Escribe el markdown con frontmatter `title`/`subtitle`/`author`/`date`
   cuando el PDF sea un entregable; sin frontmatter no hay portada.
4. Verifica el resultado: `pdfinfo salida.pdf` para páginas y una captura con
   `pdftoppm -png -r 80 salida.pdf p` si hay dudas de maquetación.
5. **No renderiza Mermaid.** Si la nota tiene bloques ` ```mermaid `, avísalo
   o sustitúyelos por una imagen ya renderizada antes de convertir.
6. **Tablas de 8 columnas o más:** envuelve el título y la tabla en un bloque
   `::: {.wide}` … `:::` (cada marca en su línea, sin sangría). Sale en A4
   apaisada; sin el bloque, la tabla se sale del papel. El resto se queda en
   vertical.

## Ejemplo vivo

`example/informe-ejemplo-v2.md` es la referencia vigente del estándar:
portada con retícula, callouts, tabla larga, tareas, código y nota al pie.
`example/informe-ejemplo.md` + `.pdf` se conservan como la versión 1, sin
retícula ni tipografía mono de display, para comparar. Si tocas `brand.css`,
regenera la v2 para comprobar que no rompiste nada.

## Estructura

```
pdf-report/
├── SKILL.md
├── brand.css              # el estándar completo (única fuente de verdad)
├── obsidian.lua           # wikilinks, callouts, casillas, tablas cortas
├── logo.png               # logo circular 400×400
├── fonts/                 # Inter 400/600/700 en woff2 (65 KB)
├── scripts/md2pdf         # pandoc -> HTML -> weasyprint
└── example/               # informe-ejemplo-v2 (vigente) y v1 (histórico)
```

## Limitaciones conocidas

- Matemáticas: WeasyPrint no renderiza MathML; fórmulas complejas salen como
  texto. Si un documento es matemático, conviene otro motor.
- El contador de páginas incluye la portada.
- Las imágenes se resuelven relativas al `.md` (también `attachments/`).
