<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logotipo de CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Documentos claros, listos para lo que sigue.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licencia MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Probar la versión Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Descargar la aplicación de escritorio</a> · <a href="docs/USER_GUIDE.md">Guía de uso</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Última versión](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Espacio de trabajo de escritorio de CleanText Studio](assets/screenshots/current/locale-main-es.png)

CleanText Studio es un espacio de trabajo de código abierto para ordenar textos copiados y documentos habituales en Markdown, TXT y Word con una estructura clara. Permite limpiar texto, convertir formatos, previsualizar el resultado y revisar su estructura. La aplicación de escritorio sirve para trabajar con colas de archivos y documentos Word con mayor profundidad; la versión Web permite procesar un archivo en el navegador sin instalar nada.

[**Probar la versión Web**](https://sirizhao.github.io/CleanText-Studio/) · [**Descargar la aplicación de escritorio**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Leer la guía de uso](docs/USER_GUIDE.md)

Si CleanText Studio te resulta útil para estudiar, trabajar o desarrollar, puedes [darle una estrella en GitHub](https://github.com/SiriZhao/CleanText-Studio) para que otras personas lo encuentren.

<!-- topic:toc -->
## Contenido

[Por qué usarlo](#por-qué-usar-cleantext-studio) · [Funciones](#funciones) · [Escritorio o Web](#escritorio-o-web) · [Primeros pasos](#empieza-en-cinco-minutos) · [A quién ayuda](#a-quién-le-resulta-útil) · [Formatos](#matriz-de-formatos) · [Ejemplos](#ejemplos-reproducibles) · [Arquitectura](#arquitectura-en-pocas-palabras) · [Privacidad](#privacidad-y-control-de-los-datos) · [Preguntas frecuentes](#preguntas-frecuentes) · [Contribuir](#participa-en-el-proyecto)

<!-- topic:why -->
## Por qué usar CleanText Studio

El texto copiado de una página, un chat o una herramienta de IA puede traer saltos de línea incómodos, marcas Markdown sobrantes y listas desordenadas. En Word, un encabezado, una celda de tabla o una fórmula no son simples caracteres. Una búsqueda y sustitución no suele distinguir con fiabilidad la estructura útil del ruido de formato.

CleanText Studio permite limpiar y convertir el documento, revisar una vista estructurada y consultar diagnósticos antes de exportarlo. Markdown es un formato de texto con marcas ligeras para títulos, listas, enlaces, código y tablas; DOCX es el formato de documento editable de Word. Convertir entre ambos facilita seguir editando, compartir el contenido u organizar contexto para un flujo de trabajo con IA.

Puedes probar la versión Web sin instalar la aplicación de escritorio. Ninguna versión requiere una cuenta de CleanText Studio. El proyecto usa la licencia MIT; la limpieza y conversión básicas no necesitan un servicio de IA, una clave API ni pagar a un proveedor de modelos.

<!-- topic:features -->
## Funciones

- **Limpieza de texto:** configura el tratamiento de marcas Markdown, párrafos, saltos de línea, URL y etiquetas de acción fragmentadas. Revisa el original y el resultado antes de copiar o exportar.
- **Estructura documental:** trata títulos, párrafos, listas, enlaces, código, tablas y fórmulas compatibles como elementos del documento, en lugar de borrar símbolos indiscriminadamente.
- **Conversión entre Markdown, TXT y Word:** importa y exporta Markdown, texto UTF-8 y DOCX. Los diagnósticos señalan elementos que conviene revisar.
- **Tablas y fórmulas:** la versión de escritorio procesa tablas nativas de Word, celdas combinadas compatibles y fórmulas reconocidas de estilo LaTeX u OMML de Word. Las fórmulas compatibles pueden exportarse como ecuaciones editables de Word; esto no significa que se admita todo LaTeX.
- **Agent-ready Markdown:** un preajuste determinista organiza pasos y listas reconocibles sin alterar bloques de código, rutas ni instrucciones. No invoca, controla ni se integra oficialmente con Codex, Claude Code u otros agentes.
- **Mejora opcional con IA:** en escritorio, configura tu proveedor y tu clave, revisa el texto elegido y los datos de la solicitud y confirma el envío. Examina la sugerencia antes de aceptarla.
- **Interfaz localizada:** ambas versiones ofrecen doce idiomas, incluido árabe con escritura RTL, y temas claro, oscuro o según el sistema.

<!-- topic:desktop -->
<!-- topic:web -->
## Escritorio o Web

| Capacidad | Escritorio | Web |
| --- | --- | --- |
| Entrada y salida Markdown, TXT y DOCX | Sí | Sí |
| `.doc` binario antiguo | Sí, con LibreOffice local | No |
| Varios archivos | Cola de archivos | Uno cada vez |
| Límite por archivo | Depende de los recursos del equipo | 20 MiB |
| Tablas Word y celdas combinadas | Tablas nativas y combinaciones compatibles | La estructura importada puede normalizarse |
| Ecuaciones Word | OMML compatible puede seguir siendo editable | Las fórmulas se representan como texto |
| Mejora opcional con IA | Sí, con un proveedor configurado por ti | No disponible |
| Idiomas y temas | 12; claro, oscuro, sistema | 12; claro, oscuro, sistema |

La versión Web es una aplicación estática que procesa el archivo elegido localmente mediante un Web Worker del navegador; el flujo de limpieza y conversión no sube su contenido. Al abrir el sitio alojado sí se realizan las solicitudes normales al proveedor de alojamiento, y no se garantiza su uso sin conexión. Para una tarea rápida con un archivo, usa Web. Para colas, `.doc` antiguo, más estructuras de Word o mejora opcional con IA, elige escritorio.

![Espacio de trabajo de conversión de documentos](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## Empieza en cinco minutos

### Prueba la versión Web

1. Abre el [espacio de trabajo Web de CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). No necesitas cuenta ni clave API.
2. En la barra lateral, elige **Text Cleaning** o **Document Conversion**.
3. Pega el texto en el área de origen o elige **Open file** para cargar un archivo Markdown, TXT o DOCX de hasta 20 MiB.
4. Para convertir, elige el formato de salida y, si te conviene, un preajuste como **Agent-ready Markdown**.
5. Pulsa **Clean text** o **Convert**. Revisa la vista previa y los diagnósticos; después usa **Copy** o **Download**.

Los nombres en negrita son las etiquetas reales de la interfaz en inglés; la aplicación ofrece doce idiomas. Web no admite `.doc` binario, procesamiento por lotes ni mejora con IA. Puede simplificar objetos propios de Word y exporta las fórmulas como texto, no como ecuaciones nativas de Word. Consulta la [guía de conversión](docs/DOCUMENT_CONVERSION.md).

### Tutorial 1: limpiar texto copiado de una herramienta de IA

Abre **Text Cleaning**, pega el borrador, selecciona las opciones adecuadas para su origen y ejecuta la limpieza. Compara el original y el resultado en vista de texto o documento. Comprueba títulos, listas, enlaces y fórmulas; luego copia o exporta a Markdown, TXT o DOCX. Conserva el original hasta revisar el archivo exportado.

### Tutorial 2: convertir Markdown en un documento Word editable

En **Document Conversion**, abre un archivo `.md`, selecciona DOCX como destino y elige el preajuste estructural que corresponda al contenido. Convierte y revisa la vista previa, los diagnósticos, las tablas y las fórmulas. Descarga el DOCX y ábrelo en Word u otro editor compatible. La paginación y el diseño no tienen por qué coincidir exactamente.

### Tutorial 3: preparar Markdown para un flujo con agentes

En **Document Conversion** de escritorio, abre un TXT o DOCX, elige Markdown como salida y selecciona **Agent-ready Markdown**. Antes de exportar, revisa títulos, pasos, listas, bloques de código, rutas y diagnósticos. Añade el Markdown al contexto o a las instrucciones del agente que uses. CleanText Studio prepara el documento; el agente se ejecuta por separado.

<!-- topic:download -->
## Descarga e instalación

Descarga la versión más reciente en [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- **Windows x64:** instalador Setup para la instalación habitual o Portable ZIP para extraer y ejecutar.
- **macOS Apple Silicon:** ZIP para equipos Mac con Apple Silicon.
- **Linux x86_64:** paquete tar.gz.
- **Web:** ZIP para uso sin conexión; algunas funciones del navegador o integraciones aún pueden necesitar conexión.

Los paquetes de escritorio incluyen el entorno necesario y no requieren instalar Python. La versión actual de la aplicación es **2.5.5**; la revisión **v2.5.5-r1** tiene archivos propios y distintos de los de la etiqueta original `v2.5.5`. Usa el enlace a la última versión y no busques paquetes por nombres antiguos.

Los paquetes de Windows no están firmados. El paquete de macOS tampoco está firmado ni notarizado, por lo que el sistema puede mostrar una advertencia. Comprueba que lo descargaste desde la versión oficial y verifica el hash; no desactives las protecciones del sistema. Desinstala el instalador de Windows desde la configuración del sistema. Para la versión portátil, elimina la carpeta extraída. En macOS, sigue las indicaciones de seguridad habituales. Si Linux indica que falta una biblioteca del sistema, consulta las notas de la versión.

Descarga `SHA256SUMS.txt` desde la misma versión y compara el hash del paquete. Ejemplo en Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-r1-Windows-x64-Setup.exe -Algorithm SHA256
```

El hash comprueba que el archivo coincide con el valor publicado; no equivale a una firma de código. Consulta la [guía de compilación y publicación](docs/RELEASE.md).

<!-- topic:privacy -->
## Privacidad y control de los datos

La limpieza básica, la vista previa y la conversión se ejecutan localmente. El Web Worker procesa en el navegador el archivo seleccionado; el flujo de limpieza y conversión no sube su contenido. Abrir el sitio alojado sí requiere solicitudes web normales y no garantiza disponibilidad sin conexión.

La mejora con IA es opcional y solo está disponible en escritorio. Tras configurar un proveedor, seleccionar texto, revisar la solicitud y confirmar el envío, ese texto se envía al servicio elegido. Su conservación y tratamiento dependen de las políticas del proveedor. Cuando la plataforma lo permite, las claves API se guardan en el almacén de credenciales del sistema; también pueden conservarse solo durante la sesión. No se escriben en el JSON normal de configuración. La detección de datos sensibles es un intento, no una garantía. Revisa el texto y el proveedor antes de enviarlo.

Consulta [privacidad](docs/PRIVACY.md), [tratamiento de datos de IA](docs/AI_PRIVACY.md), [configuración de API](docs/API_CONFIGURATION.md) y la [política de seguridad](SECURITY.md).

<!-- topic:scenarios -->
## A quién le resulta útil

| Perfil | Tarea habitual | Cómo empezar |
| --- | --- | --- |
| Usuario general | Arreglar saltos al copiar de una web o un chat | Pegar, revisar la vista previa y copiar o descargar |
| Estudiante | Ordenar apuntes y material de estudio | Conservar títulos y listas y exportar un DOCX editable |
| Investigador | Pasar fórmulas y tablas compatibles a Word | Convertir en escritorio y revisar sus diagnósticos |
| Personal de oficina | Ordenar actas, informes o documentos | Abrir TXT, Markdown o DOCX y exportar tras revisar |
| Escritor | Preparar un borrador para otro formato | Comparar la estructura antes de compartirlo |
| Usuario de IA | Preparar instrucciones y contexto de proyecto | Exportar Agent-ready Markdown y revisar código y rutas |
| Desarrollador | Organizar especificaciones y notas del repositorio | Mantener legibles títulos, enlaces, listas y código |

<!-- topic:conversion -->
## Matriz de formatos

Los formatos de origen de la tabla pueden convertirse a los destinos indicados. El `.doc` binario es un formato antiguo de Word, no otra forma de llamar a DOCX.

| Origen | Destinos en escritorio | Destinos en Web | Observaciones |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Analiza la estructura para previsualizar y exportar |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | El reconocimiento depende del texto y del preajuste |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Web puede simplificar elementos propios de Word |
| `.doc` binario | Markdown, TXT, DOCX con LibreOffice local | No compatible | Hay que instalar LibreOffice aparte |

La conversión de escritorio utiliza un árbol documental para los elementos compatibles y puede conservar tablas nativas, celdas combinadas compatibles y fórmulas reconocidas. Encabezados y pies, cuadros de texto, comentarios, campos, notas al pie, imágenes, tablas complejas o fórmulas no compatibles pueden no conservarse por completo. Markdown tampoco representa todos los diseños de Word. Revisa los diagnósticos y abre los documentos importantes en la aplicación de destino. Ninguna conversión garantiza que no haya pérdidas ni que el diseño sea idéntico. Consulta la [guía de conversión](docs/DOCUMENT_CONVERSION.md).

<!-- topic:examples -->
## Ejemplos reproducibles

El preajuste Agent-ready Markdown organiza de forma determinista pasos numerados que reconoce; no pide a un modelo que reescriba el contenido.

**Texto de entrada**

```text
1. Objetivo del proyecto
Describe el público y el alcance.
2. Restricciones
No modifiques los archivos originales.
```

**Salida real del conversor de escritorio**

```markdown
# Objetivo del proyecto
Describe el público y el alcance.
## Restricciones
No modifiques los archivos originales.
```

Una lista normal de acciones conserva su contenido:

```text
- Revisar el original
- Comprobar las advertencias
- Exportar el resultado
```
En Markdown sigue siendo una lista: no se convierte en títulos ni se reescribe con un modelo.

En el flujo DOCX de escritorio, una fórmula compatible como `$x^2 + y^2 = z^2$` puede exportarse como una ecuación de Word editable. Comprueba el diagnóstico y el resultado; el ejemplo no implica compatibilidad completa con LaTeX y Web representa las fórmulas como texto.

<!-- topic:architecture -->
## Arquitectura en pocas palabras

Los clientes de escritorio y navegador tienen procesos independientes. Comparten conceptos de producto y trabajo de localización, no un único entorno de ejecución multiplataforma.

```mermaid
flowchart LR
  U["Usuario"] --> D["Escritorio: Python / PySide6"]
  U --> W["Web: TypeScript / Vite"]
  D --> DC["Limpieza y conversión documental"]
  DC --> DT["Árbol documental / entrada / salida / fórmulas"]
  DT --> DP["Vista previa y diagnósticos"]
  D --> AI["Interfaz de proveedores opcional"]
  AI --> EXT["Solicitud confirmada por el usuario"]
  W --> WW["Web Worker del navegador"]
  WW --> WC["Limpieza y conversión en el navegador"]
  WC --> WP["Vista previa y descarga"]
```

La aplicación de escritorio separa limpiadores, modelos y adaptadores documentales, conversores, importación y exportación, tratamiento de fórmulas, interfaz PySide6 y proveedores de IA opcionales. La aplicación Web estática tiene su propio proceso TypeScript con Worker y bibliotecas para el navegador; no usa LibreOffice ni la capa de proveedores de IA del escritorio.

```text
src/cleantext_studio/  aplicación de escritorio y proceso documental
web/src/               espacio Web, Worker, conversión y localización
tests/                 pruebas unitarias, documentales, integración, regresión y UI
docs/                  guías de uso, conversión, privacidad, arquitectura y desarrollo
```

<!-- topic:limitations -->
## Limitaciones conocidas

- La conversión basada en estructura no garantiza un resultado sin pérdidas ni idéntico píxel a píxel.
- Web procesa un archivo cada vez, con un límite de 20 MiB; no admite `.doc` ni mejora con IA.
- Web puede simplificar objetos propios de Word al importar DOCX. Las fórmulas se exportan como texto, no como ecuaciones OMML editables.
- Para convertir `.doc` binario en escritorio hace falta tener LibreOffice instalado localmente.
- Solo las fórmulas compatibles pueden convertirse en ecuaciones Word editables. Las fórmulas mal formadas o no compatibles requieren revisión.
- Algunos elementos del documento pueden simplificarse u omitirse; revisa los diagnósticos y los resultados importantes en la aplicación de destino.
- La mejora con IA requiere configurar un proveedor propio y puede tener coste. El proyecto no proporciona una clave API pública.

<!-- topic:faq -->
## Preguntas frecuentes

**¿Es gratis? ¿Necesito una cuenta?**

El proyecto usa la licencia MIT. Ni la versión Web ni la de escritorio requieren una cuenta de CleanText Studio.

**¿Necesito IA o una clave API?**

No. La limpieza y conversión funcionan sin IA. Solo necesitas tu propia configuración si eliges la mejora con IA de escritorio.

**¿Se suben mis archivos?**

Los flujos de limpieza y conversión procesan los datos localmente; Web utiliza un Worker del navegador. Si confirmas una solicitud de mejora con IA, el texto seleccionado se envía al proveedor configurado.

**¿Admite documentos Word y fórmulas?**

Ambas versiones admiten DOCX con distintos niveles de conservación. Escritorio puede mantener estructuras compatibles y exportar fórmulas reconocidas como ecuaciones Word editables. Web puede simplificar objetos y representa las fórmulas como texto. `.doc` binario requiere escritorio y LibreOffice local.

**¿Por qué cambió el diseño del documento Word?**

Word permite diseños y objetos que Markdown o el conversor del navegador no pueden representar. Revisa los diagnósticos y las [notas de conversión](docs/DOCUMENT_CONVERSION.md), y abre el resultado en un editor DOCX.

**¿Por qué el sistema advierte sobre la descarga?**

Los paquetes actuales de Windows no están firmados; el paquete de macOS tampoco está firmado ni notarizado. Usa la página oficial de Releases, comprueba el hash y sigue las indicaciones del sistema. No desactives las protecciones.

**¿Cómo cambio el idioma o el tema?**

Abre **Settings** y elige un idioma o **Light**, **Dark** o **System**. Ambos clientes ofrecen doce idiomas y esas tres opciones de tema.

<!-- topic:contribute -->
## Participa en el proyecto

No hace falta programar para colaborar. Prueba un flujo, comparte un caso real, informa de un problema reproducible o señala una traducción poco natural. Mejorar la documentación y las traducciones también ayuda.

1. Revisa los [Issues existentes](https://github.com/SiriZhao/CleanText-Studio/issues) y los Pull Requests; comenta los cambios grandes antes de empezar.
2. Para informar de un error, incluye la versión, el sistema operativo, los pasos para reproducirlo y el resultado esperado y real en el [formulario de errores](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Quienes desarrollan pueden hacer un Fork, crear una rama enfocada, añadir o actualizar pruebas y abrir un Pull Request.
4. Lee las pautas de [contribución](CONTRIBUTING.md), la [guía de desarrollo](docs/DEVELOPMENT.md) y la [guía de traducción](docs/TRANSLATION_GUIDE.md).

No publiques documentos privados, claves API, datos personales ni registros sin limpiar en Issues públicos. Informa de vulnerabilidades de forma privada según [SECURITY.md](SECURITY.md). Si te resulta útil, puedes [darle una estrella en GitHub](https://github.com/SiriZhao/CleanText-Studio) para que otras personas lo descubran.

<!-- topic:developer -->
## Para desarrolladores

El cliente de escritorio utiliza Python 3.12 y PySide6. El cliente Web estático usa TypeScript, Vite y Web Workers; CI fija Node.js 24.14.0. Empieza por las guías de [desarrollo](docs/DEVELOPMENT.md), [arquitectura](docs/ARCHITECTURE.md), [conversión documental](docs/DOCUMENT_CONVERSION.md) y [contribución](CONTRIBUTING.md).

En Windows, crea el entorno y ejecuta la aplicación de escritorio:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

Para iniciar el servidor de desarrollo Web desde la raíz del repositorio:

```sh
cd web
npm ci
npm run dev
```

Las comprobaciones principales son `ruff check .`, `mypy src` y `python -m pytest`. En `web/`, ejecuta `npm test`, `npm run build` y `npm run e2e`. CI también comprueba traducciones, comportamiento de limpieza congelado, regresiones de conversión, seguridad de dependencias y paquetes para las plataformas previstas. Consulta el flujo para ver la matriz y los umbrales; una prueba local no valida otros sistemas operativos.

<!-- topic:license -->
## Información del proyecto

CleanText Studio se distribuye bajo la [Licencia MIT](LICENSE). El [registro de cambios](CHANGELOG.md) recoge la historia; [SECURITY.md](SECURITY.md) explica cómo informar de vulnerabilidades; las [licencias de terceros](THIRD_PARTY_LICENSES.md) y los [avisos](THIRD_PARTY_NOTICES.md) atribuyen dependencias; los paquetes publicados están en [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Mantenedor: SiriZhao. Se agradecen los informes concretos, las mejoras de documentación y las contribuciones de localización.
