<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Limpie texto copiado, convierta Markdown en documentos de Word editables y revise los cambios de la IA en su dispositivo.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="Estado de la integración continua"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Última versión publicada"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="Licencia MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Abrir el espacio de trabajo Web</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Descargar para escritorio</strong></a> · <a href="#inicio-rápido">Inicio rápido</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Descarga estable · v3.5.0</strong></a> · <a href="docs/README.md">Guías y ejemplos</a> · <a href="docs/release/v3.5.1.en.md"><strong>Avance de v3.5.1</strong></a></p>

<!-- topic:product -->

Pegue una respuesta de un chat o abra un archivo Markdown, TXT o DOCX. Compare el original con la vista previa, compruebe los títulos, las tablas y las ecuaciones y copie o exporte el resultado. La limpieza y la conversión se realizan localmente sin cuenta, clave de API ni modelo.

![El espacio de trabajo Limpieza de texto de v3.5.0 con el texto original y una vista previa estructurada del documento](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## En esta página

[Novedades](#novedades-de-v350) · [Pruebe una tabla sin fila separadora](#pruebe-una-tabla-sin-fila-separadora) · [Espacios de trabajo](#espacios-de-trabajo-principales) · [Recorrido](#recorrido-por-el-producto) · [Escritorio y Web](#escritorio-frente-a-web) · [Descarga e instalación](#descarga-e-instalación) · [Inicio rápido](#inicio-rápido) · [CLI & MCP](#cli--mcp) · [Privacidad](#privacidad-y-enfoque-local) · [Arquitectura](#arquitectura) · [Calidad](#calidad-e-ingeniería) · [Preguntas frecuentes](#preguntas-frecuentes) · [Contribuir](#contribuir) · [Desarrolladores](#para-desarrolladores)

<!-- topic:whats-new -->

**[Avance de v3.5.1](docs/release/v3.5.1.en.md)** · Las medidas con unidades se conservarán en la frase al exportar a Word.

## Novedades de v3.5.0

- El analizador de tablas en Rust recupera filas separadoras en tablas compatibles y conserva las barras verticales del código y de las fórmulas. La conversión a Word conserva mejor las celdas combinadas, los enlaces y el formato de texto.
- **AI Writing** permite centrarse en un panel o comparar los cambios en paralelo. En **Prompt Studio**, empiece con una tarea y una plantilla y abra las variables y las herramientas de revisión cuando las necesite.
- Convierta archivos por lotes con `cts` o conecte un cliente local con `cts-mcp`. Ambos usan el mismo motor de documentos que la aplicación de escritorio.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [Historial de cambios](CHANGELOG.md) · [Guía de uso (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## Pruebe una tabla sin fila separadora

Abra [field-notes.md](evaluation/showcase/field-notes.md?plain=1) en la sección de conversión y expórtelo a DOCX. Compare el resultado con [el documento de Word de ejemplo](reports/showcase/automation/direct.docx?raw=1). La tabla tiene tres filas y tres columnas. El código `a|b` ocupa una sola celda. Puede editar las dos ecuaciones de la tabla y la sumatoria que aparece debajo.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## Espacios de trabajo principales

### Limpieza de texto (Text cleanup)

Elija cómo se tratan las marcas de Markdown, los emoji, las etiquetas de acción fragmentadas, las URL sueltas, los saltos de párrafo y las fórmulas. Compare el original y el resultado en texto o en vista previa estructurada y copie o exporte TXT, Markdown o DOCX. `Ctrl + Enter` ejecuta el procesamiento. La limpieza es determinista y no necesita ningún servicio de IA.

### Conversión de archivos (File conversion)

Ambas versiones permiten poner hasta 100 archivos en la cola de conversión y cambiar de archivo sin perder los borradores. Convierta entre Markdown, TXT y DOCX y consulte la vista previa y los avisos. Los archivos `.doc` antiguos requieren la aplicación de escritorio y LibreOffice instalado localmente. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### Escritura con IA (AI Writing)

- **Herramientas:** corrección, pulido, acortamiento, ampliación, reescritura en un estilo, traducción, arreglos de idioma e instrucción personalizada. Los controles avanzados fijan intensidad, audiencia, objetivo, longitud y estructura de salida por herramienta.
- **Protecciones:** los encabezados, las listas, el Markdown, las tablas y los nombres pueden fijarse para que una reescritura no los desinfle.
- **Selección primero:** active *Proceso de texto seleccionado* para enviar solo lo que haya resaltado. La vista previa de la solicitud muestra proveedor, modelo y tamaño antes de confirmar.
- **Revisar, no sobrescribir:** los resultados llegan a un panel Resultado aparte con vistas Compare y Diff. Acepte o rechace cambios, aplique al original o exporte.
- **Estado que resiste:** los borradores persisten al cambiar de espacio de trabajo. El modo Enfoque y el separador ligero compartido mantienen legibles las sesiones largas.
- **Web frente a escritorio:** la edición, la organización y la exportación funcionan en el navegador; la configuración de modelos y la inferencia son funciones de escritorio.

### Estudio de instrucciones (Prompt Studio)

- **Biblioteca de activos:** prompts, plantillas, proyectos, perfiles, políticas, pruebas y flujos de trabajo con búsqueda, favoritos, orden, importación y exportación de paquetes de activos.
- **Construcción estructurada:** parta de un objetivo y deje que el constructor rápido cree las secciones Objetivo, Flujo de trabajo, Requisitos y Criterios de aceptación; 13 tipos de variables rellenan los marcadores en el ensamblado.
- **90 plantillas integradas en 9 categorías**

  Agentes de programación (24) · IA general (8) · Investigación en profundidad (10) · Investigación académica (10) · Flujos con varios agentes (10) · Creación de imágenes (8) · Optimización de tokens y contexto (7) · Configuración y habilidades de agentes (9) · Plantillas personalizadas (4).

  Usa las plantillas para reproducir un error o preparar una respuesta a los revisores de un artículo.
- **Contexto que cabe:** adjunte archivos con rangos seleccionados y resúmenes, incorpore contexto de proyecto y aplique perfiles delegados, políticas y nodos de flujo de trabajo.
- **Presupuesto y optimización:** estimaciones de tokens en vivo frente a un presupuesto por prompt, con pasadas de optimización deterministas.
- **Pruebe antes de publicar:** revisión estática con hallazgos y correcciones de un clic, reglas de aserción (`contains:`, `json`, `maxLength:`), entradas de prueba, comparación con un segundo modelo y temperatura para ejecuciones de modelo.
- **Trabajo versionado:** guarde una versión, restáurela e inspeccione diferencias campo a campo.
- **Alcance honesto:** las plantillas preparan prompts para usarlos con Codex, Claude Code u otros agentes. CleanText Studio no los invoca, no los controla y no está integrado oficialmente con ellos.

### Ajustes y gestión de modelos

- **Apariencia:** tema sistema, claro u oscuro; doce idiomas de interfaz, incluido el árabe de derecha a izquierda.
- **IA y modelos:** En el escritorio, descargue por separado Qwen3.5-2B o Qwen3.5-4B (GGUF) y el entorno de ejecución llama.cpp. Los modelos funcionan en CPU. La configuración recomienda uno según el equipo.
- **Proveedores:** configuración con su propia clave (BYOK) para OpenAI, DeepSeek, Anthropic, Gemini y endpoints compatibles con OpenAI, con URL base predeterminadas por proveedor y restauración de valores.
- El ajuste de red de la IA controla las descargas de modelos y del entorno de ejecución y las solicitudes a la nube. Las actualizaciones se configuran por separado.
- **Almacenamiento:** exportación e importación de copias del espacio de trabajo y limpieza de caché.
- **Acerca de y actualizaciones:** versión, notas de la publicación, canal de actualización (estable/beta) y comprobación manual.

<!-- topic:showcase -->

## Recorrido por el producto

Capturas de la versión web en inglés. La aplicación de escritorio comparte la misma interfaz.

| Escritura con IA (AI Writing) | Estudio de instrucciones (Prompt Studio) |
| --- | --- |
| ![Espacio de trabajo de Escritura con IA con las herramientas de corrección, pulido, acortamiento, ampliación y reescritura](assets/screenshots/current/v3-ai-writing.png) | ![Tarea, secciones y versión guardada en Prompt Studio](assets/screenshots/current/v3-prompt-studio.png) |

| Revise un párrafo con AI Writing | Limpieza de texto en tema oscuro |
| --- | --- |
| ![Selección de cambios palabra por palabra en AI Writing](assets/screenshots/current/v3-ai-writing-dark.png) | ![Espacio de trabajo de Limpieza de texto con tema oscuro](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Más vistas: conversión, ajustes, móvil y derecha a izquierda</summary>

![Espacio de trabajo de Conversión de archivos con el original y la vista previa del documento](assets/screenshots/current/v3-conversion.png)

![Espacio de trabajo de Ajustes con los controles de apariencia e idioma](assets/screenshots/current/v3-settings.png)

![Configuración web con el aviso de que los modelos requieren la aplicación de escritorio](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![Espacio de trabajo Web en la ventana de un teléfono](assets/screenshots/current/v3-mobile.png)

![Interfaz árabe de derecha a izquierda en la ventana de un teléfono](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## Escritorio frente a Web

| Capacidad | Escritorio | Web |
| --- | --- | --- |
| Limpieza de texto con controles de reglas y vista previa | Sí | Sí |
| Entrada y salida de Markdown, TXT y DOCX | Sí | Sí |
| `.doc` binario heredado | Sí, con LibreOffice local | No |
| Varios archivos | Cola de archivos (100) | Cola de archivos (100) |
| Límite de tamaño por archivo | 20 MiB | 20 MiB |
| Tablas y celdas combinadas de Word | Tablas nativas y combinaciones compatibles | Las estructuras importadas pueden normalizarse |
| Ecuaciones de Word | El OMML compatible se mantiene editable en las exportaciones | 3.5 admite parte de OMML y conserva el resto como texto con aviso |
| Edición, borradores, revisión en Diff y exportación de AI Writing | Sí | Sí |
| Ejecuciones de modelos de AI Writing | Sí, con su modelo o proveedor | No |
| Autoría y ensamblado determinista en Prompt Studio | Sí | Sí |
| Pruebas de prompts con un segundo modelo e inferencia en vivo | Sí | No |
| Descarga y gestión de modelos locales | Sí | No |
| Configuración de proveedores en la nube (BYOK) | Sí | No |
| Datos del espacio de trabajo | Almacenamiento local de la aplicación, sobrevive a la reinstalación (verificado) | Almacenamiento del navegador en este dispositivo |
| Portapapeles y diálogos de archivos nativos | Sí | Se aplican los permisos del navegador |
| Comprobaciones de actualización y canales | GitHub Releases · stable / beta | `version.json` |
| Idiomas y temas | 12; claro, oscuro, sistema | 12; claro, oscuro, sistema |

El navegador procesa los archivos en el dispositivo, con un límite de 20 MiB por archivo. Puede editar borradores, comparar revisiones y preparar instrucciones. Use la versión de escritorio para ejecutar un modelo local o confirmar un envío a su proveedor.

<!-- topic:download -->

## Descarga e instalación

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [Última versión](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| Plataforma | Activo | Instalación |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Ejecute el Setup; elija por usuario o para todos los usuarios; desinstale desde la configuración de Windows |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | Abra el DMG y arrastre la aplicación a Aplicaciones; elimínela para desinstalar |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; retire el paquete con su gestor |
| Archivo Web sin conexión | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | Descomprima el ZIP y sirva los archivos por HTTP en `/CleanText-Studio/`. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Los paquetes de Windows no están firmados. El paquete de macOS tiene una firma ad hoc y no está notarizado, por lo que el sistema puede mostrar un aviso de seguridad. Compruebe que la descarga procede de la publicación oficial y verifique su suma de verificación; no desactive las protecciones del sistema. En el primer arranque, permita el acceso a la red solo si prevé descargar un modelo o usar un proveedor en la nube.

Verifique la integridad con [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) de la misma publicación. En Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

La suma confirma que el archivo coincide con la publicada; no es una firma de código. Consulte la [guía de publicación y compilación](docs/RELEASE.md).

<!-- topic:getting-started -->

## Inicio rápido

### Probarlo en el navegador

1. Abra el [espacio de trabajo Web de CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). No hace falta cuenta ni clave API.
2. En la barra lateral, elija **Limpieza de texto** o **Conversión de archivos**.
3. Pegue texto o abra un archivo Markdown, TXT o DOCX de hasta 20 MiB.
4. Ejecute **Limpiar** o **Convertir documento**, revise la vista previa y los diagnósticos y copie o descargue.

Los nombres en negrita siguen las etiquetas de la interfaz; la aplicación se muestra en doce idiomas.

### Limpiar texto copiado de una herramienta de IA

Abra **Limpieza de texto**, pegue el borrador, elija las reglas que corresponden a su origen y ejecute la limpieza. Compruebe encabezados, listas, URL y fórmulas en la vista previa y copie o exporte. Conserve el original hasta revisar la exportación.

### Convertir Markdown en un documento Word editable

En **Conversión de archivos**, añada un archivo `.md`, fije el destino en DOCX, elija un preajuste de estructura y convierta. Revise el resumen y las advertencias, exporte y abra el resultado en Word; los diagnósticos informan de tablas y ecuaciones si algo se simplificó.

### Revise un párrafo con AI Writing

Envíe el párrafo seleccionado a AI Writing. En el navegador, cree una revisión a partir del original y edite el resultado. En el escritorio también puede pedir una corrección al modelo. En la vista de diferencias, elija qué cambios aplicar al original.

### Crear un prompt en el Estudio de instrucciones

Describa la tarea, elija una plantilla y cree la instrucción. Revise la vista previa y ejecute el análisis estático. Guarde una versión con `Ctrl+S` o `⌘S` para compararla o restaurarla desde el historial.

### Preparar contexto para flujos de agentes

Use el preajuste **Markdown para agentes de IA** en Conversión de archivos para reorganizar pasos numerados reconocibles mientras conserva bloques de código, rutas e instrucciones, y pegue el resultado en su agente. El preajuste es determinista; no invoca ni controla ningún agente.

### Configurar un modelo (escritorio)

Abra **Ajustes** y entre en **IA y modelos** para descargar un modelo local Qwen3.5 (con recomendación según el hardware), o en **Proveedores** para añadir su propia clave de OpenAI, DeepSeek, Anthropic, Gemini o un endpoint compatible con OpenAI. El interruptor de red gobierna ambas vías.

### CLI & MCP

Instale el wheel de su plataforma en un entorno virtual de Python 3.12. Añada el extra `mcp` para usar el servidor local. El instalador de escritorio no añade estos comandos al PATH. Ejecute el ejemplo desde la raíz del repositorio con un nombre de salida nuevo.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## Para quién es útil

| Si usted… | Una tarea típica | Un siguiente paso útil |
| --- | --- | --- |
| Se inicia en herramientas de documentos | Eliminar saltos de línea incómodos del texto copiado | Pegar el texto, revisar la vista previa y copiar el resultado verificado |
| Estudiante | Organizar apuntes o material de estudio | Conservar encabezados y listas y exportar un DOCX editable |
| Investigador | Llevar fórmulas y tablas compatibles a Word | Convertir en escritorio y revisar los diagnósticos de fórmulas y tablas |
| Trabaja en una oficina | Limpiar actas de reuniones o informes | Abrir TXT, Markdown o DOCX y exportar tras comprobar la estructura |
| Escribe o publica | Mover un borrador entre formatos habituales | Comparar la vista previa del documento antes de compartir la exportación |
| Edita con IA | Corregir o reescribir un párrafo con seguridad | Revisar el Diff y aceptar los cambios de forma selectiva |
| Hace ingeniería de prompts | Crear y probar un prompt de tarea reutilizable | Ejecutar la revisión estática y las aserciones antes de publicarlo |
| Usa agentes de código | Preparar instrucciones de tarea y contexto de proyecto | Exportar Markdown para agentes de IA y revisar código y rutas |
| Desarrolla software | Organizar especificaciones y notas del repositorio | Mantener legibles encabezados, enlaces, listas y código en bloques |
| Ejecuta modelos locales | Corregir textos sin enviar nada | Use Qwen3.5 sin conexión tras descargar el modelo y el entorno de ejecución |

<!-- topic:conversion -->

## Matriz de formatos

Cada origen admitido se convierte en los destinos indicados según el cliente. El `.doc` binario es un formato antiguo e independiente de Word, no otro nombre para DOCX.

| Origen | Destinos en escritorio | Destinos en Web | Notas |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Se analiza para la vista previa estructurada y la exportación |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | El reconocimiento de estructura depende del contenido y del preajuste |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | La importación en el navegador puede simplificar objetos propios de Word |
| `.doc` binario | Markdown, TXT, DOCX con LibreOffice local | No compatible | Requiere una instalación local aparte de LibreOffice |

La conversión de escritorio usa un árbol de documento estructurado: puede conservar tablas nativas, celdas combinadas compatibles y ecuaciones reconocidas. Algunos encabezados y pies de página, cuadros de texto, comentarios, campos, notas al pie, imágenes, diseños de tabla complejos o fórmulas no admitidas pueden no sobrevivir al viaje de ida y vuelta. Ninguna pareja de formatos garantiza una conversión idéntica pixel a pixel.

<!-- topic:examples -->

## Ejemplos resueltos

El preajuste determinista para agentes reorganiza pasos numerados reconocibles sin reescribir el contenido:

```text
1. Objetivo del proyecto
Describa el público y el alcance.
2. Restricciones
Mantenga los archivos fuente sin cambios.
```

```markdown
# Objetivo del proyecto
Describa el público y el alcance.
## Restricciones
Mantenga los archivos fuente sin cambios.
```

En el Estudio de instrucciones (Prompt Studio), una plantilla *Corregir un error* ensambla Objetivo, Flujo de trabajo, Requisitos y Criterios de aceptación a partir de sus variables, adjunta el rango de código seleccionado, informa de la estimación de tokens frente al presupuesto y ejecuta aserciones como `contains:pasos de reproducción` antes de publicarlo.

<!-- topic:privacy -->

## Privacidad y enfoque local

- **Se ejecuta en su dispositivo de forma predeterminada:** la limpieza, la vista previa estructurada, la conversión, el ensamblado determinista de prompts, la revisión estática y las exportaciones no necesitan cuenta, clave ni red.
- **El navegador guarda su archivo en el navegador:** el worker Web procesa localmente el archivo seleccionado y el flujo de trabajo no sube contenidos. Cargar la página alojada sigue contactando con su anfitrión.
- Compruebe el proveedor, el modelo y el contenido seleccionado antes de confirmar la solicitud a la nube. La instrucción puede incluir fragmentos de los adjuntos elegidos.
- **Las claves se quedan en el sistema operativo:** las claves API van al almacén de credenciales del sistema donde está soportado, o viven solo en la sesión actual. Nunca se escriben en el JSON de ajustes.
- **Lo que guardan los proveedores en la nube** sigue sus términos y políticas de privacidad; el análisis de contenidos sensibles es de mejor esfuerzo, así que revise el texto antes de enviarlo.
- **Los modelos locales** ejecutan la inferencia en su máquina; los pesos del modelo se descargan aparte, se verifican con SHA-256 fijada y mantienen sus términos Apache-2.0.
- **Los datos viven localmente:** los datos del espacio de trabajo de escritorio persisten en el almacenamiento de la aplicación (verificado tras reinstalar) y los datos Web, en el almacenamiento de este navegador. Sin telemetría y sin cuenta de CleanText Studio.

Lea la documentación de [privacidad](docs/PRIVACY.md), [uso de datos con IA](docs/AI_PRIVACY.md) y [configuración de API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Arquitectura

El diagrama y los resultados de las pruebas corresponden a [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0).

Ambas versiones comparten la interfaz de React y TypeScript. Tauri 2 se comunica con el motor Python mediante JSON Lines. Los workers del navegador ejecutan el analizador de tablas de Rust en WebAssembly. La CLI y el servidor MCP usan la biblioteca nativa. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[Interfaz del espacio de trabajo React<br/>TypeScript + Vite] --> SHELL{Entorno de ejecución}
    SHELL -->|escritorio| TAURI[Host Rust de Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Workers Web<br/>limpieza y conversión en el navegador]
    SIDECAR --> MODELS[Modelos locales mediante llama.cpp<br/>GGUF con SHA-256 fijada]
    SIDECAR --> CLOUD[Proveedores BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatibles]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 Interfaz React, workers TypeScript, localización
web/src-tauri/           Host Rust/Tauri 2 de escritorio
web/src-tauri/python/    Puente JSON Lines al sidecar de Python
src/cleantext_studio/    Motor Python: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              Casos deterministas del Estudio de instrucciones
```

El escritorio heredado PySide6 (`python -m cleantext_studio.main`) es la aplicación histórica de la serie 2.x, conservada para la cobertura de regresión del núcleo. No es el punto de entrada de escritorio de v3.5.0.

<!-- topic:quality -->

## Calidad e ingeniería

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Evaluación determinista del Estudio de instrucciones (Prompt Studio): 152 de 152 casos (`evaluation/intelligence_cases.json`). Mide el comportamiento basado en reglas, no la calidad de salida de un modelo real.
- Doce catálogos de traducción con 929 claves, coherencia del idioma de la interfaz, auditorías de cadenas visibles al usuario, comprobaciones de comportamiento de limpieza congelado y revisión de seguridad de dependencias se ejecutan en CI.
- La publicación incluye informes de instalación de Windows, macOS y Linux, un manifiesto de compilación por plataforma, sumas SHA-256 y un inventario de componentes de la versión web.

<!-- topic:faq -->

## Preguntas frecuentes

**¿Es gratuito CleanText Studio y necesito una cuenta?**

El proyecto está bajo la licencia MIT. Ni el espacio de trabajo Web ni la aplicación de escritorio requieren una cuenta de CleanText Studio.

**¿Necesito IA o una clave API para limpiar o convertir texto?**

No. La limpieza, la conversión, la vista previa y el ensamblado determinista de prompts funcionan sin ningún modelo ni clave.

**¿Qué puedo ejecutar en local sin enviar texto a ninguna parte?**

Toda la limpieza y la conversión, los flujos de edición y revisión de AI Writing y, en escritorio con un modelo Qwen3.5 descargado, la corrección, el pulido, la reescritura y las ejecuciones de prompts, con el interruptor de red apagado.

**¿Qué proveedores en la nube están admitidos?**

OpenAI, DeepSeek, Anthropic, Gemini y cualquier endpoint compatible con OpenAI, cada uno con su propia clave (BYOK). El proyecto no facilita claves ni asume los cargos del proveedor.

**¿Los modelos locales necesitan GPU?**

En el escritorio, descargue por separado Qwen3.5-2B o Qwen3.5-4B (GGUF) y el entorno de ejecución llama.cpp. Los modelos funcionan en CPU. La configuración recomienda uno según el equipo.

**¿Se suben mis archivos?**

No. La limpieza y la conversión se ejecutan en local en ambos clientes. Solo una petición de IA confirmada envía el texto seleccionado al proveedor configurado.

**¿Puede convertir archivos de Word y ecuaciones?**

Ambas versiones exportan las ecuaciones compatibles como objetos editables de Word. La versión web admite parte de OMML y conserva las expresiones no compatibles como texto con un aviso. Compruebe los documentos complejos en la aplicación de escritorio.

**¿Por qué un documento Word exportado se ve distinto?**

Word puede contener maquetación y objetos que Markdown o el conversor no pueden representar. Revise los diagnósticos y las [notas de formato](docs/DOCUMENT_CONVERSION.md) y compruebe la exportación en un editor DOCX.

**¿Por qué mi sistema muestra un aviso sobre el instalador?**

Los paquetes de Windows no están firmados; el paquete de macOS tiene firma ad hoc y no está notarizado. Descargue desde la publicación oficial, verifique la suma de verificación y siga las indicaciones del sistema sin desactivar protecciones.

**¿Cómo cambio el idioma o el tema y obtengo actualizaciones?**

**Ajustes** y **Acerca de y ayuda** concentran el tema (sistema/claro/oscuro) y los doce idiomas. Las comprobaciones de actualización del escritorio siguen el canal estable o beta y enlazan el activo correspondiente con su suma de verificación.

<!-- topic:contribute -->

## Contribuir

No hace falta escribir código para ayudar. Pruebe un flujo de trabajo, comparta un caso de uso real, informe de un problema reproducible o señale una traducción que suene forzada; la documentación y la localización también son contribuciones.

1. Consulte los [issues existentes](https://github.com/SiriZhao/CleanText-Studio/issues) y las pull requests; comente un cambio grande antes de empezarlo.
2. Para fallos, incluya la versión de la aplicación, el sistema operativo, los pasos de reproducción y el resultado esperado frente al obtenido en un [informe de fallo](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Las mejoras de traducción siguen la [guía de traducción](docs/TRANSLATION_GUIDE.md) y el [glosario](docs/TRANSLATION_GLOSSARY.md); mantenga sin cambios los nombres de producto, los formatos, los comandos y las URL.
4. Consulta la [guía de contribución](CONTRIBUTING.md) para corregir documentos, traducciones o ejemplos.

No adjunte documentos privados, claves API, información personal ni registros sin desclasificar a los issues públicos. Informe de vulnerabilidades de seguridad de forma privada siguiendo [SECURITY.md](SECURITY.md). Una [estrella en GitHub](https://github.com/SiriZhao/CleanText-Studio) ayuda a que otras personas descubran el proyecto.

<!-- topic:developer -->

## Para desarrolladores

> Ejecuta estos comandos en el [código fuente de v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0). Esta rama reúne las descargas, las guías y los ejemplos. El desarrollo continúa en otro repositorio. Los derechos de la licencia MIT se mantienen. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

La aplicación de escritorio publicada es Tauri 2 (Rust) que aloja el espacio de trabajo React/TypeScript con un sidecar de Python 3.12 sobre JSON Lines. La CI fija Node.js 24.14.0 y Rust stable.

Desarrollo Web, desde `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # servidor de desarrollo Vite, modo web
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desarrollo de escritorio, primero desde la raíz del repositorio y luego desde `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # compilación nativa para su sistema operativo
npm run tauri:dev                    # ejecutar la aplicación de escritorio
npm run tauri:build                  # empaquetar los instaladores
```

Las compilaciones de escritorio en Windows usan WebView2 y MSVC, y el instalador necesita Inno Setup. Las comprobaciones básicas son `ruff check .`, `mypy src` y `python -m pytest`; la CI añade puertas de localización, limpieza congelada, regresión de conversión, seguridad de dependencias y empaquetado por plataforma. La aplicación heredada PySide6 (`python -m cleantext_studio.main`) sigue disponible para la regresión del núcleo, no como entrada del producto v3.5.0.

<!-- topic:limitations -->

## Límites conocidos

- La conversión consciente de la estructura no garantiza viajes de ida y vuelta sin pérdidas ni visualmente idénticos; revise los diagnósticos y abra las exportaciones importantes en la aplicación de destino.
- La conversión de `.doc` en escritorio requiere una instalación local de LibreOffice.
- Solo las fórmulas compatibles se convierten en ecuaciones editables de Word; las expresiones mal formadas o no admitidas exigen revisión.
- Las peticiones a la nube dependen de la disponibilidad, los términos y los cargos de su proveedor.
- Los paquetes de Windows no están firmados; el paquete de macOS tiene firma ad hoc y no está notarizado.
- La evaluación determinista del Estudio de instrucciones (Prompt Studio) mide el comportamiento basado en reglas, no la calidad de salida de un modelo real.

<!-- topic:license -->

## Información del proyecto

CleanText Studio se distribuye bajo la [licencia MIT](LICENSE). Consulte el [historial de cambios](CHANGELOG.md) para la trayectoria del proyecto, la [política de seguridad](SECURITY.md) para informes de vulnerabilidades, las [licencias de terceros](THIRD_PARTY_LICENSES.md) y los [avisos](THIRD_PARTY_NOTICES.md) para la atribución de dependencias, y [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) para las compilaciones publicadas. Los pesos de los modelos se licencian bajo Apache-2.0 y se descargan aparte. Mantenedor: SiriZhao. Se agradecen los informes de fallos concretos, las mejoras de documentación y las contribuciones de traducción.
