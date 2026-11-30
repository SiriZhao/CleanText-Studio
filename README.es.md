<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5, versión estable** · [Usar Web en línea](https://sirizhao.github.io/CleanText-Studio/) · [Descargar paquetes de escritorio](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Ejecutar localmente](web/README.md)
>
> CleanText Studio is an open-source Document & Markdown Studio for humans and AI agents. Text Cleaning removes presentation residue. Document Conversion preserves structure across Markdown, TXT, DOCX, and real binary DOC input through the desktop LibreOffice bridge.


<p align="center"><strong>Transforme texto desordenado generado y copiado por IA en documentos limpios, estructurados y profesionales.</strong></p>

<p align="center">
  Una aplicación de formato de documentos y limpieza de texto con IA que prioriza la privacidad y lo local para Windows, macOS y Linux.
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.ru.md">Русский</a> · <a href="README.ar.md">العربية</a> · <a href="README.hi.md">हिन्दी</a>
</p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases"><img src="https://img.shields.io/github/v/tag/SiriZhao/CleanText-Studio?label=release&sort=semver" alt="Latest tag"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Windows-x64-0078D4" alt="Windows x64">
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon-000000" alt="macOS Apple Silicon">
  <img src="https://img.shields.io/badge/Linux-x86_64-FCC624" alt="Linux x86_64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/open%20source-community%20welcome-8250df" alt="Open source">
</p>

<p align="center">
  <a href="#download"><strong>Descargar para Windows, macOS y Linux</strong></a> ·
  <a href="#quick-start">Inicio rápido</a> ·
  <a href="#contributing">Contribuir</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-es.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

En el escritorio puedes alternar entre limpieza y conversión desde la barra lateral sin perder el documento ni los resultados. El idioma y el tema se ajustan en Configuración: siguen al sistema de forma predeterminada y recuerdan tu selección. La versión web está disponible en los mismos 12 idiomas y exporta TXT UTF-8, Word DOCX o Markdown estructurado. Los archivos no salen del navegador. Algunos objetos propios de Word pueden simplificarse y las fórmulas se conservan como texto.

>  [v2.5.5 ? Compilaci?n original](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**Publicado:** v2.5.5 · **Descargas de escritorio:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Espacio Web:** [usar en línea](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio ayuda a convertir páginas copiadas, notas y borradores asistidos por IA en documentos editables sin aplanar su útil estructura. Limpia los residuos de la presentación, recupera títulos, listas, tablas y expresiones matemáticas admitidas y luego exporta archivos pulidos DOCX o UTF-8 TXT.

- **Mantener estructura:** recupere títulos, citas, listas, tablas, enlaces y párrafos en lugar de tratar el documento como un flujo de caracteres.
- **Mantener fórmulas editables:** detectar LaTeX admitidos, importar Word OMML admitidos y emitir ecuaciones nativas Word OMML.
- **Mantener la estructura DOCX nativa:** abrir documentos Word a través de un árbol canónico, preservar las celdas de la tabla fusionada y limpiar sin aplanar la fuente nuevamente al texto.
- **Mantenga el control local:** limpieza básica, vista previa y exportación del trabajo en el dispositivo; El refinamiento opcional de la IA lo inicia explícitamente el usuario.
- **Mantenga la revisión al tanto:** inspeccione el modo Texto o el modo Vista previa antes de exportar.

### Conversión de documentos en v2.5.0

La versión estable v2.5.0 separa la limpieza de texto de la conversión que conserva la estructura. El preset Agent-ready Markdown mantiene las instrucciones, los bloques de código y las rutas sin reescribir el contenido ni enviarlo a un servicio de IA. El espacio Web procesa archivos Markdown, TXT y DOCX de hasta 20 MiB localmente en el navegador. [Úsalo en línea](https://sirizhao.github.io/CleanText-Studio/) o consulta las [instrucciones para ejecutar Web localmente](web/README.md). La conversión de DOC binario, la limpieza completa y OMML compatible siguen siendo funciones de escritorio. Consulta la [matriz de conversión](docs/DOCUMENT_CONVERSION.md).

## ✨ Características

### Limpieza de texto AI para la calidad del documento

CleanText Studio es una herramienta de productividad de escritura y formato de documentos. Elimina residuos de formato innecesarios del texto copiado y asistido por IA, preservando al mismo tiempo el significado. Su finalidad es la calidad de los documentos, la recuperación de estructuras y la exportación.

- Elimina marcadores Markdown, residuos de énfasis, reglas horizontales, fragmentos HTML copiados, emoji decorativos y etiquetas de instrucciones fragmentadas.
- Restaure párrafos naturales con modos compacto, de sección inteligente o de conservar todo el salto de línea.
- Elija cómo se deben conservar el texto mostrado, los enlaces y las URL independientes.

### Markdown limpieza

Elimine Markdown solo de presentación y al mismo tiempo conserve el contenido que necesita un documento: los encabezados, el significado del énfasis, los enlaces, el código y las tablas se pueden manejar de forma independiente en lugar de mediante un reemplazo global destructivo.

### Refinamiento de párrafos

Elija si los resúmenes breves de las fuentes deben convertirse en prosa compacta, permanecer separados en límites significativos o conservar cada salto de párrafo para revisión editorial.

## Motor de recuperación de estructura de documentos

v2.1.0 convierte la salida protegida de limpieza en una escrita `DocumentTree`.
El modo de texto, la vista previa del documento, los informes de estructura y la exportación DOCX consumen eso
mismo árbol, por lo que las tablas y fórmulas no se vuelven a detectar de forma independiente por cada
ruta de salida.- Títulos y jerarquía.
- Listas ordenadas y desordenadas
- Cotizaciones y bloques de código.
- Markdown tablas y celdas limpias
- Párrafos, enlaces y ejecuciones en línea con reconocimiento de fuente
- ID de nodo estables, rangos de fuentes, advertencias de validación y metadatos de respaldo explícitos

Para la entrada nativa DOCX, el adaptador de origen lee párrafos, listas, hipervínculos,
tablas, celdas fusionadas, fórmulas y orden del cuerpo directamente en el formato canónico
árbol. El texto DOCX sin editar permanece consciente de la estructura durante la limpieza; editando el
La proyección de texto invalida el árbol de origen y vuelve a la normalidad.
ruta de recuperación de texto. Word OMML se importa a la misma fórmula AST utilizada por
Obtenga una vista previa y exporte DOCX, para que las ecuaciones admitidas puedan realizar un recorrido de ida y vuelta
`Formula AST -> OMML -> Formula AST` sin ser tratado como texto sin formato.

Las tablas fusionadas se representan con intervalos de filas, intervalos de columnas, anclajes de combinación y
celdas de continuación tanto en el AST canónico como en la Vista previa. DOCX `w:gridSpan` y
`w:vMerge`, más HTML `rowspan` y `colspan`, se asignan a ese modelo compartido y son
restaurado durante la exportación Word.

El complejo dispositivo de regresión contiene 33 títulos, 20 tablas Markdown, 160
filas de datos, 1221 celdas de tabla, incluidos encabezados, y 39 nodos de fórmula. el
La puerta de paridad v2.1.0 verifica las mismas 20 tablas, 180 filas de tabla, 1221 celdas y
39 ecuaciones OMML editables en el DOCX generado, con cero admitido LaTeX
residuo. Las expresiones personalizadas no admitidas o con formato incorrecto siguen siendo revisables y se
reportado; CleanText Studio no reclama cobertura completa de LaTeX.

### Encabezados y listas

Utilice los modos de preservación o naturalización para mantener una jerarquía útil sin incluir marcadores Markdown accidentales en un documento profesional.

### Tablas y citas

Las celdas de la tabla Markdown reciben la misma protección de limpieza que la prosa normal, y las citas/bloques de código siguen siendo bloques distintos en lugar de fusionarse con el texto circundante.

v2.1.0 agrega compatibilidad canónica con celdas fusionadas. La vista previa utiliza intervalos reales de filas/columnas,
y DOCX export escribe fusiones horizontales y verticales desde el mismo árbol.
Las tablas HTML fusionadas se aceptan como entrada y se convierten al mismo formato canónico.
representación.

### Soporte de fórmula avanzada

El manejo de fórmulas es deliberadamente estructural en lugar de una colección de reemplazos de texto para mostrar.

- Detectar `$...$`, `$$...$$`, `\(...\)`, `\[...]` y candidatos de fórmulas simples delimitadas en prosa, listas y celdas de tablas.
- Analizar un subconjunto LaTeX seguro en un AST compartido por Vista previa y exportación DOCX.
- Admite fracciones, raíces indexadas, escrituras, delimitadores, acentos, estilos comunes, símbolos griegos, funciones, integrales, sumas, productos, límites y matrices admitidas.
- Exportar fórmulas admitidas como fuente Word OMML editable en lugar de fuente LaTeX visible.
- Importación admitida Word OMML en la fórmula AST en lugar de perder ecuaciones nativas al aplanar el texto.

**Límites de detección.**

Los candidatos a fórmulas están protegidos antes de la limpieza ordinaria. El detector rechaza URL obvias, rutas Windows, texto tipo código y valores en dólares tipo moneda para evitar convertir texto normal en ecuaciones.

**Normalización de fórmulas.**

Los problemas de espaciado y delimitadores obvios se pueden normalizar dentro de la ejecución de la fórmula protegida. El texto fuente alrededor de una fórmula en línea sigue siendo texto normal y mantiene su puntuación.

**Word OMML.**

Las fórmulas admitidas se convierten en elementos nativos de Office Math, como fracciones, raíces, guiones, acentos, delimitadores, matrices y operadores n-arios. Están pensados ​​para seguir siendo editables en Word.

**OMML importación.**Cuando un DOCX ya contiene Office Math nativo, el adaptador conserva la fórmula
límites y analiza las estructuras soportadas en el AST compartido. No compatible
OMML se mantiene visible en la proyección del texto, marcado con una advertencia y nunca
reemplazado silenciosamente por una ecuación parcial.

### Exportar y revisar

| Capacidad | Lo que obtienes |
| --- | --- |
| **DOCX exportar** | Encabezados, listas, tablas y ecuaciones editables compatibles Word nativos. |
| **TXT exportar** | Una transferencia de texto limpia UTF-8 sin objetos de documento enriquecidos. |
| **Markdown entrada** | Limpie la fuente Markdown/MD preservando al mismo tiempo la estructura significativa. |
| **Modos Texto y Vista previa** | Revise el texto normalizado o una vista previa orientada al documento antes de exportar. |

### DOCX exportar

Utilice DOCX cuando un destinatario necesite un documento editable con encabezados, listas, tablas nativas y ecuaciones admitidas. El exportador informa limitaciones estructurales en lugar de aplanar silenciosamente un objeto reconocido.

### TXT exportar

Utilice TXT para una transferencia portátil UTF-8. Conserva la semántica de texto normalizada, pero intencionalmente no puede codificar tablas Word u objetos OMML nativos.

**Vista previa antes de la entrega.**

El modo de vista previa representa el mismo modelo de bloque y fórmula utilizado para la exportación. Es una superficie de revisión, no un motor de reescritura independiente.

### Privacidad primero

- La limpieza básica, la vista previa y la exportación DOCX/TXT se realizan localmente.
- El texto no se carga simplemente porque se pega, se limpia, se obtiene una vista previa o se exporta.
- La mejora de la IA es opcional y utiliza un proveedor, punto final, modelo y clave API elegidos por usted.
- Las claves API nunca se incluyen en la configuración del documento exportado.

**Procesamiento local.**

La limpieza local no requiere una cuenta. La aplicación no tiene una clave pública compartida y no carga un documento como parte del pegado, vista previa, limpieza o exportación normal.

**Acceso a IA propiedad del usuario.**

Cuando se utiliza el refinamiento de la IA, el proveedor seleccionado recibe solo el material requerido por la solicitud iniciada por el usuario. Se siguen aplicando los términos del proveedor y la política de uso compartido de su organización.

## Capturas de pantalla

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-light.png" alt="Browser workspace in Light appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-dark.png" alt="Desktop workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/web-collapsed.png" alt="Browser workspace with collapsed navigation" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-collapsed.png" alt="Desktop preview and collapsed navigation with the rules inspector open" width="48%">
  <img src="assets/screenshots/v2.5.5/web-dark.png" alt="Browser workspace in Dark appearance" width="48%">
  <img src="assets/screenshots/v2.5.5/desktop-conversion.png" alt="Desktop Markdown to DOCX conversion" width="48%">
</div>

<div align="center">
  <img src="assets/screenshots/v2.5.5/desktop-about.png" alt="Desktop About and help" width="48%">
  <img src="assets/screenshots/v2.5.5/web-mobile.png" alt="Mobile browser workspace" width="48%">
  <img src="assets/screenshots/v2.5.5/web-about.png" alt="Browser About and help" width="48%">
</div>

Todas las capturas de pantalla se capturan desde la aplicación Qt real con contenido de muestra público. No contienen ninguna clave API, ruta privada, ventana del navegador ni maqueta generada.

<a id="download"></a>

## Descargar para Windows, macOS y Linux

CleanText Studio v2.5.5 ofrece paquetes para Windows x64, macOS arm64 y Linux x86_64. Descarga los archivos y consulta las notas y sumas SHA256 en [GitHub Release v2.5.5](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

**[Última versión](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| Paquete | Lo mejor para | Notas |
| --- | --- | --- |
| **Windows Instalador** | Uso diario | Instalación por usuario, entrada al menú Inicio y compatibilidad con desinstalación. |
| **ZIP portátil** | Una carpeta autónoma | Extraiga primero y luego ejecute el ejecutable; no hay instalación Python separada. |
| **SHA256SUMS.txt** | Descargar verificación | Compare su paquete descargado antes de la instalación. |

> v2.5.5 es la versión estable oficial. Descargue el paquete de su plataforma desde GitHub Releases y verifíquelo con el archivo SHA256SUMS.txt incluido.

### Instalador

Elija el instalador cuando desee la integración normal de Windows, una entrada en el menú Inicio y la desinstalación a través de Windows.

### Versión portátilElija el ZIP portátil cuando desee una carpeta independiente. Extráigalo a una ubicación grabable y mantenga los archivos extraídos juntos.


Nombres de archivos de lanzamiento publicados:

- `CleanText-Studio-v2.5.5-Windows-x64-Setup.exe`
- `CleanText-Studio-v2.5.5-Windows-x64-Portable.zip`
- `CleanText-Studio-v2.5.5-macOS-arm64.zip`
- `CleanText-Studio-v2.5.5-Linux-x86_64.tar.gz`
- `CleanText-Studio-v2.5.5-Web.zip`
- `CleanText-Studio-v2.5.5-Windows-x64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-macOS-arm64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Linux-x86_64-SBOM.cdx.json`
- `CleanText-Studio-v2.5.5-Web-SBOM.cdx.json`
- `SHA256SUMS.txt`

### Verificar una descarga

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## Inicio rápido

1. **Pegue o abra texto.** Agregue texto copiado, Markdown, TXT o un documento compatible.
2. **Elija reglas de limpieza.** Seleccione un ajuste preestablecido, luego ajuste Markdown, enlaces, párrafos, encabezados/listas, tablas y opciones de fórmulas.
3. **Procesar y revisar.** Haga clic en **Limpiar**, cambie entre los modos Texto y Vista previa e inspeccione el resultado.
4. **Exportar.** Elija Word para la estructura del documento recuperado o TXT para un archivo de texto normalizado portátil.

### Importar texto

Pegue directamente en el panel de origen o abra la entrada de texto/documento compatible. Conserve la fuente original cuando trabaje con material de archivo, contractual o de publicación.

### Seleccionar reglas

Comience con un ajuste preestablecido y luego cambie solo las configuraciones necesarias para el documento actual. Las selecciones de limpieza son valores estables en lugar de etiquetas traducidas.

### Revisar el resultado

Utilice el modo Texto para inspeccionar texto normalizado y el modo Vista previa para inspeccionar encabezados, listas, tablas y fórmulas antes de realizar una exportación.

## Un breve ejemplo de antes y después

**Entrada**

```markdown
### **Research notes** ✨
---

Read the **draft** first.

- Keep the main conclusion
- Remove decorative labels

| Item | Value |
| --- | --- |
| Formula | \( E = mc^2 \) |

https://example.com/reference
```

**Resultado**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## Tablas, fórmulas y exportación Word

Las tablas Markdown se convierten en bloques de tablas estructuradas. El modo de vista previa muestra una tabla y la exportación DOCX escribe una tabla Word nativa con una fila de encabezado y anchos según el contenido.

Para fórmulas, CleanText Studio protege las matemáticas admitidas mientras se limpia la prosa circundante. v2.1.0 mejora específicamente las expresiones incrustadas en prosa, listas y celdas de tablas. La regresión de dinámica de opinión asigna 172 nodos matemáticos de origen a 172 nodos de vista previa y DOCX sin nodos eliminados, duplicados, movidos, marcadores de falla o nodos raw-LaTeX compatibles.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### Flujo de trabajo de tabla

Revise los encabezados, las celdas y el diseño de las tablas en el modo Vista previa. El resultado DOCX es una tabla nativa en lugar de una cuadrícula separadora Markdown pegada.

### Flujo de trabajo de fórmula

Mantenga las fórmulas en su contexto textual. Para ver la sintaxis admitida, exporte las ecuaciones Word como OMML; para macros desconocidas, revise la advertencia de reserva de fórmula completa antes de la entrega.

## Refinamiento de IA opcional (BYOK)

El refinamiento de la IA es opcional. La limpieza local no requiere una cuenta, una conexión de red ni una clave API. Cuando utiliza deliberadamente el refinamiento de la IA, proporciona su propia configuración de proveedor y la clave API. DeepSeek y otros proveedores expuestos por la configuración instalada se presentan en el cuadro de diálogo de configuración de AI; Revise los términos de datos del proveedor seleccionado antes de enviar material confidencial.

### Configuración del proveedor

El proveedor, el punto final, el modelo, el estilo API y el almacenamiento de claves se configuran en la aplicación. Las identificaciones técnicas siguen siendo independientes de las etiquetas de visualización localizadas.

### Flujo de datos

La aplicación no opera un proxy compartido API. Una solicitud viaja solo al punto final del proveedor que usted configura cuando solicita explícitamente el refinamiento de la IA.

## Localización y temas

La interfaz de usuario del escritorio admite chino simplificado, chino tradicional, inglés, japonés, coreano, español, francés, alemán, portugués brasileño, ruso, árabe e hindi. Los cambios de idioma se producen en tiempo de ejecución y conservan el origen, el resultado, las selecciones y el estado de deshacer. El árabe utiliza el diseño RTL, mientras que las URL, el código y los valores técnicos siguen siendo legibles.

Los temas claros y oscuros comparten un sistema de componentes redondeado. El proyecto no redistribuye las fuentes Apple PingFang.

### Idiomas

Se verifican doce catálogos oficiales de UI para verificar que las claves estén completas y que el texto en tiempo de ejecución sea coherente. La revisión comunitaria de las traducciones es bienvenida.

### Temas

Las paletas claras y oscuras utilizan las mismas reglas de tarjeta, enfoque, casilla de verificación y superficie de desplazamiento para que la jerarquía visual permanezca consistente.

## Requisitos del sistema

- Windows / macOS / Linux
- Un entorno de escritorio Windows, macOS o Linux compatible actualmente
- No hay tiempo de ejecución Python separado para los paquetes de lanzamiento
- Internet solo para descargas de GitHub, enlaces externos o una solicitud de IA que usted realice explícitamente

Windows SmartScreen puede advertir sobre una nueva compilación sin firmar o de baja reputación. Descargue desde la página de versiones del repositorio, verifique la suma de verificación SHA256 y siga la política de instalación de su organización.

### Uso sin conexión

No se necesita conexión de red para la limpieza local, la vista previa o la exportación DOCX/TXT después de la instalación.

## Ejecutar desde la fuente

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### Entorno de desarrollo

Utilice Python 3.12 y los extras de desarrollo. Las herramientas de todas las plataformas del proyecto se ejecutan en CI en ejecutores reales de Windows, macOS y Linux.

## Probar y construir

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\ruff check .
.\.venv\Scripts\mypy src/cleantext_studio
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python scripts/check_translations.py
.\.venv\Scripts\python scripts/audit_user_visible_strings.py
.\.venv\Scripts\pip-audit -r requirements.lock
.\.venv\Scripts\python scripts/verify_cleaning_freeze.py
.\scripts\build_windows.ps1
```

La compilación escribe artefactos portátiles y de instalación, sumas de comprobación, un SBOM y
notas de la versión para `dist/`. La salida de la compilación no se compromete intencionalmente.

### Puertas de calidad

Ruff, mypy, pytest, puertas de cobertura de paquetes, comprobaciones de traducción,
auditorías de cadenas visibles para el usuario, auditorías de dependencia, comprobaciones de capturas de pantalla y la
La limpieza de la protección contra congelación se ejecuta localmente y en CI. Un cambio que afecta estable
El resultado de la limpieza debe explicar y probar ese impacto en la compatibilidad.

## Arquitectura del proyecto

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### Capa de presentación

La interfaz de usuario del escritorio, el sistema de temas y el servicio i18n generan datos estables e ID de mensajes. Cambiar de idioma o tema no debería volver a ejecutar la limpieza ni cambiar el estado del documento.

### Capa central

Los limpiadores, el análisis de fórmulas, el manejo de tablas y los exportadores consumen bloques de documentos estructurados. Esta separación evita que el trabajo de la interfaz de usuario cambie silenciosamente la semántica del contenido.

## Hoja de ruta

### v1.5 — completado

- UI multilingüe en tiempo de ejecución
- Detección de fórmulas y exportación Word OMML
- Tablas nativas Word, exportación DOCX y empaquetado Windows

### Exploración futura

- Soporte para Linux
- compatibilidad con macOS
- Sistema de complementos
- Más proveedores de IA opcionales

Los elementos de la hoja de ruta no son promesas ni plataformas lanzadas actualmente.

### Prioridades comunitarias

Los informes de errores de alta calidad, la revisión de traducciones, las mejoras de la documentación y los accesorios de exportación reproducibles son contribuciones particularmente útiles.

## Limitaciones conocidas

- Las macros LaTeX personalizadas desconocidas pueden requerir una fórmula completa legible en lugar de ecuaciones Word nativas.
- La importación DOCX conserva la estructura admitida, las celdas fusionadas y OMML, pero no puede conservar todos los diseños, objetos incrustados, configuraciones de página o estilos originales de Word.
- Word OMML no compatible permanece visible y revisable, pero no se convierte silenciosamente en una fórmula adivinada.
- TXT no puede llevar tablas nativas Word ni ecuaciones editables.
- Se puede convertir entre Markdown, TXT y DOCX. Los archivos DOC binarios solo se admiten en escritorio con LibreOffice local; la versión Web admite archivos Markdown, TXT y DOCX de hasta 20 MiB.
- El paquete de Windows x64 no está firmado. El ZIP de macOS arm64 no está firmado ni notarizado; el sistema operativo puede pedir confirmación en el primer inicio.

## Preguntas frecuentes

**¿Necesito estar en línea?** No. La limpieza local, la vista previa y la exportación local funcionan sin conexión. La creación de redes solo es necesaria para las acciones que usted elija, como el refinamiento de la IA o la apertura de enlaces externos.

### ¿Mi texto se carga automáticamente?

**¿Se cargará mi documento?** No apto para procesamiento local normal. Una solicitud de un tercero se produce solo cuando usted invoca explícitamente el refinamiento de la IA con su propio proveedor.

### ¿Se requiere una clave API?

**¿Necesito una clave API?** No. Solo se necesita una clave para el refinamiento opcional de la IA.

### ¿Qué documentos son compatibles?

**¿Por qué se recomienda la exportación Word?** DOCX conserva la jerarquía recuperada, las tablas nativas y las ecuaciones editables admitidas con mayor fidelidad que TXT.

### ¿Las ecuaciones son editables?

**¿Las fórmulas son editables?** Las fórmulas admitidas se exportan como ecuaciones Word OMML. Verifique las macros personalizadas desconocidas antes de publicar un documento.

### ¿Cómo cambio de idioma o tema?

Utilice los controles de idioma y tema en la interfaz de usuario del escritorio. El cambio en tiempo de ejecución conserva el documento actual y las opciones de limpieza.

### ¿Cómo puedo contribuir?

**¿Cómo puedo informar un problema?** Utilice las plantillas de problemas e incluya una muestra mínima y no confidencial más el resultado esperado.

## Contribuyendo

Se aceptan contribuciones: informes de errores, correcciones específicas, pruebas, documentación, traducciones e investigación de plataformas. Lea [CONTRIBUTING.md](CONTRIBUTING.md) antes de abrir una solicitud de extracción y [SECURITY.md](SECURITY.md) antes de informar una vulnerabilidad.

Si CleanText Studio le ahorra tiempo, una **Estrella** ayuda a otros desarrolladores a descubrirlo y respalda el mantenimiento continuo. ⭐

## Material de presentación y lanzamiento

- [¿Por qué CleanText Studio?](docs/showcase.md)
- [GitHub copia de lanzamiento](docs/launch/github-launch.md)
- [Kit de lanzamiento de código abierto](docs/launch/README.md)
- [Glosario de traducción](docs/TRANSLATION_GLOSSARY.md)

## Licencia

CleanText Studio está disponible bajo la [MIT License](LICENSE). Consulte [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) para ver avisos de dependencias y fuentes.

> Agradecemos la revisión comunitaria de la traducción de este README.
