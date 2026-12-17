<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Un espacio de trabajo local y de código abierto para texto, documentos, escritura con IA e ingeniería de prompts.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="Estado de la integración continua"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Última versión publicada"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="Licencia MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Abrir el espacio de trabajo Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Descargar para escritorio</a> · <a href="docs/USER_GUIDE.md">Guía de uso</a></p>

<!-- release:begin -->
**CleanText Studio v3.1.0-rc.1 candidato**

Recupera tablas sin separador y exporta las fórmulas compatibles como ecuaciones editables de Word. El código fuente añade un analizador común en Rust/WASM, CLI y un servidor MCP local. Las descargas son de v3.0.0.

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md)

**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [Última versión](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![El espacio de trabajo Limpieza de texto de v3.0.0 con el texto original y una vista previa estructurada del documento](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio convierte texto pegado y documentos de trabajo en archivos Markdown, TXT y Word limpios y estructurados, y sigue adelante donde un limpiador convencional se detiene. Cinco espacios de trabajo conectados funcionan en su dispositivo: **Limpieza de texto** con control de reglas y revisión lado a lado, **Conversión de archivos** que conserva tablas y ecuaciones de Word, **Escritura con IA (AI Writing)** con corrección, pulido, reescritura y revisión por diferencias, **Estudio de instrucciones (Prompt Studio)** para crear, probar y versionar prompts estructurados, y **Ajustes y Acerca de** para modelos, proveedores, idiomas, temas, almacenamiento y actualizaciones.

Las peticiones a la nube solo ocurren cuando configura su propio proveedor y confirma cada envío. Los flujos de trabajo principales no necesitan cuenta, clave API ni descargas de modelos.

[**PRUÉBELO EN EL NAVEGADOR**](https://sirizhao.github.io/CleanText-Studio/) · [**DESCARGUE LA APLICACIÓN DE ESCRITORIO**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Lea la guía de uso](docs/USER_GUIDE.md)

Si CleanText Studio resulta útil en su trabajo, [añada una estrella al proyecto](https://github.com/SiriZhao/CleanText-Studio) para que otras personas lo encuentren.

<!-- topic:toc -->

## En esta página

[Novedades](#novedades-de-v300) · [Espacios de trabajo](#espacios-de-trabajo-principales) · [Recorrido](#recorrido-por-el-producto) · [Escritorio y Web](#escritorio-frente-a-web) · [Descarga e instalación](#descarga-e-instalación) · [Inicio rápido](#inicio-rápido) · [Privacidad](#privacidad-y-enfoque-local) · [Arquitectura](#arquitectura) · [Calidad](#calidad-e-ingeniería) · [Preguntas frecuentes](#preguntas-frecuentes) · [Contribuir](#contribuir) · [Desarrolladores](#para-desarrolladores)

<!-- topic:whats-new -->

## Novedades de v3.0.0

v3.0.0 construye el producto de escritura con IA e ingeniería de prompts sobre la base del espacio de trabajo introducida en 2.5.5. Adiciones verificadas:

- **Escritura con IA (AI Writing)** — corrección, pulido, acortamiento, ampliación, reescritura en un estilo, traducción e instrucciones personalizadas, con controles por herramienta, protecciones de contenido, procesamiento solo de la selección y revisión en Diff antes de que los cambios lleguen a su texto.
- **Estudio de instrucciones (Prompt Studio)** — un banco de trabajo para prompts estructurados: 90 plantillas integradas en nueve categorías, secciones y variables, adjuntos con rangos seleccionados, presupuesto de tokens, revisión estática, aserciones, comparación con un segundo modelo, revisiones e importación y exportación de activos.
- **Gestión de modelos locales** — recomendaciones según el hardware, descargas GGUF de Qwen3.5-2B y Qwen3.5-4B con verificación SHA-256 fijada, progreso y cancelación, directorio de almacenamiento seleccionable e inferencia mediante el runtime llama.cpp incluido.
- **Proveedores en la nube, BYOK** — OpenAI, DeepSeek, Anthropic, Gemini y cualquier endpoint compatible con OpenAI. Las claves residen en el almacén de credenciales del sistema operativo o en la sesión actual, nunca en archivos de configuración.
- **Un interruptor para todo el acceso a la red** — desactivar el ajuste de red detiene las descargas de modelos y todas las peticiones a la nube.
- **Canales de actualización** — comprobaciones en los canales estable y beta contra GitHub Releases con el activo correspondiente a su plataforma y su suma de verificación.
- **Una base más ligera para el espacio de trabajo** — el separador de ancho compartido entre paneles redimensionables, borradores conservados al cambiar de espacio de trabajo y persistencia del Estudio de instrucciones que sobrevive a la reinstalación (verificado en la evidencia de aceptación de Windows).
- **Publicación en tres plataformas** — Setup para Windows x64, DMG para macOS arm64 y DEB para Linux x86_64, junto con un ZIP Web sin conexión, cada uno con su manifiesto de compilación y cubiertos por la aceptación nativa de instalación, arranque, actualización y desinstalación en CI.

<!-- topic:why -->

## Por qué este enfoque

El texto copiado de un navegador, un chat o una herramienta de IA llega con saltos de línea rotos, marcas Markdown sueltas y listas inconsistentes. En Word, un encabezado, una celda de tabla o una ecuación es algo más que una secuencia de caracteres, y un simple buscar y reemplazar no puede distinguir con fiabilidad la estructura útil del ruido de formato. CleanText Studio modela el documento en su lugar: encabezados, listas, tablas, enlaces, código y fórmulas compatibles siguen visibles en la vista previa, sobreviven a la conversión donde el formato lo permite y llegan a la exportación como tablas nativas de Word y ecuaciones OMML editables.

La misma visión centrada en la estructura se traslada al trabajo con IA. Las peticiones de escritura muestran qué se va a enviar y devuelven los resultados como diferencias revisables. Los prompts se ensamblan a partir de secciones, variables y contexto seleccionado con un presupuesto de tokens visible. Nada sale del dispositivo a menos que configure un proveedor y confirme la petición.

<!-- topic:features -->

## Espacios de trabajo principales

### Limpieza de texto (Text cleanup)

Elija cómo se tratan las marcas de Markdown, los emoji, las etiquetas de acción fragmentadas, las URL sueltas, los saltos de párrafo y las fórmulas. Compare el original y el resultado en texto o en vista previa estructurada y copie o exporte TXT, Markdown o DOCX. `Ctrl + Enter` ejecuta el procesamiento. La limpieza es determinista y no necesita ningún servicio de IA.

### Conversión de archivos (File conversion)

Markdown, TXT y DOCX se convierten en todas las direcciones en ambos clientes. El escritorio añade la cola de archivos, el `.doc` binario heredado a través de un puente con LibreOffice local, tablas nativas de Word con celdas combinadas compatibles y ecuaciones reconocidas de tipo LaTeX u OMML exportadas como ecuaciones editables de Word. Los diagnósticos señalan contenido que conviene revisar y la conversión nunca promete una idéntidad pixel a pixel. Los detalles están en la [guía de conversión](docs/DOCUMENT_CONVERSION.md).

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
- **90 plantillas integradas en nueve categorías:** programación (implementar una función, corregir un error, arquitectura y refactorizaciones, cambios de API, migraciones de base de datos, revisión de código, revisión de seguridad), académico, investigación, asistente, instrucciones de generación de imágenes, flujos de varios pasos, optimización de tokens, configuración y personalizado.
- **Contexto que cabe:** adjunte archivos con rangos seleccionados y resúmenes, incorpore contexto de proyecto y aplique perfiles delegados, políticas y nodos de flujo de trabajo.
- **Presupuesto y optimización:** estimaciones de tokens en vivo frente a un presupuesto por prompt, con pasadas de optimización deterministas.
- **Pruebe antes de publicar:** revisión estática con hallazgos y correcciones de un clic, reglas de aserción (`contains:`, `json`, `maxLength:`), entradas de prueba, comparación con un segundo modelo y temperatura para ejecuciones de modelo.
- **Trabajo versionado:** guarde una versión, restáurela e inspeccione diferencias campo a campo.
- **Alcance honesto:** las plantillas preparan prompts para usarlos con Codex, Claude Code u otros agentes. CleanText Studio no los invoca, no los controla y no está integrado oficialmente con ellos.

### Ajustes y gestión de modelos

- **Apariencia:** tema sistema, claro u oscuro; doce idiomas de interfaz, incluido el árabe de derecha a izquierda.
- **IA y modelos:** resumen del hardware y nivel recomendado; descargas GGUF Q4_K_M de Qwen3.5-2B (unos 1,4 GB) y Qwen3.5-4B (unos 3,0 GB) con progreso, cancelación y verificación SHA-256; directorio de modelos seleccionable y modelo predeterminado.
- **Proveedores:** configuración con su propia clave (BYOK) para OpenAI, DeepSeek, Anthropic, Gemini y endpoints compatibles con OpenAI, con URL base predeterminadas por proveedor y restauración de valores.
- **Privacidad:** un interruptor de red que rige las descargas de modelos y todas las peticiones a la nube, junto con notas sobre el límite de los datos.
- **Almacenamiento:** exportación e importación de copias del espacio de trabajo y limpieza de caché.
- **Acerca de y actualizaciones:** versión, notas de la publicación, canal de actualización (estable/beta) y comprobación manual.

<!-- topic:showcase -->

## Recorrido por el producto

Capturas del espacio de trabajo v3.0.0 publicado (compilación Web; la aplicación de escritorio usa la misma interfaz).

| Escritura con IA (AI Writing) | Estudio de instrucciones (Prompt Studio) |
| --- | --- |
| ![Espacio de trabajo de Escritura con IA con las herramientas de corrección, pulido, acortamiento, ampliación y reescritura](assets/screenshots/current/v3-ai-writing.png) | ![Biblioteca de activos del Estudio de instrucciones con secciones estructuradas, presupuesto de tokens y temperatura](assets/screenshots/current/v3-prompt-studio.png) |

| Gestión de modelos | Limpieza de texto en tema oscuro |
| --- | --- |
| ![Gestión de modelos con descargas de modelos locales y ajustes de proveedores](assets/screenshots/current/v3-model-settings.png) | ![Espacio de trabajo de Limpieza de texto con tema oscuro](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Más vistas: conversión, ajustes, móvil y derecha a izquierda</summary>

![Espacio de trabajo de Conversión de archivos con el original y la vista previa del documento](assets/screenshots/current/v3-conversion.png)

![Espacio de trabajo de Ajustes con los controles de apariencia e idioma](assets/screenshots/current/v3-settings.png)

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
| Varios archivos | Cola de archivos | Un archivo por vez |
| Límite de tamaño por archivo | Depende de los recursos del sistema | 20 MiB |
| Tablas y celdas combinadas de Word | Tablas nativas y combinaciones compatibles | Las estructuras importadas pueden normalizarse |
| Ecuaciones de Word | El OMML compatible se mantiene editable en las exportaciones | 3.1 RC admite parte de OMML y conserva el resto como texto con aviso |
| Edición, borradores, revisión en Diff y exportación de AI Writing | Sí | Sí |
| Ejecuciones de modelos de AI Writing | Sí, con su modelo o proveedor | No |
| Autoría y ensamblado determinista en Prompt Studio | Sí | Sí |
| Pruebas de prompts con un segundo modelo e inferencia en vivo | Sí | No |
| Descarga y gestión de modelos locales | Sí | No |
| Configuración de proveedores en la nube (BYOK) | Sí | No |
| Datos del espacio de trabajo | Almacenamiento local de la aplicación, sobrevive a la reinstalación (verificado) | Almacenamiento del navegador en este dispositivo |
| Portapapeles y diálogos de archivos nativos | Sí | Se aplican los permisos del navegador |
| Comprobaciones de actualización y canales | Sí | Las publica el mantenedor |
| Idiomas y temas | 12; claro, oscuro, sistema | 12; claro, oscuro, sistema |

El cliente Web es una aplicación estática: su worker procesa el archivo seleccionado dentro del navegador y el flujo de limpieza y conversión no sube contenidos. Cargar la página alojada sigue contactando con su anfitrión y el funcionamiento sin conexión no está garantizado. Elija Web para una tarea rápida con un solo archivo; elija escritorio para colas, `.doc` heredado, mayor fidelidad en Word, modelos e inferencia.

<!-- topic:download -->

## Descarga e instalación

La [publicación v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) incluye únicamente instaladores estándar:

| Plataforma | Activo | Instalación |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` | Ejecute el Setup; elija por usuario o para todos los usuarios; desinstale desde la configuración de Windows |
| macOS Apple Silicon (arm64) | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` | Abra el DMG y arrastre la aplicación a Aplicaciones; elimínela para desinstalar |
| Linux x86_64 (Ubuntu 24.04) | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.0.0-Linux-x86_64.deb`; retire el paquete con su gestor |
| Archivo Web sin conexión | `CleanText-Studio-v3.0.0-Web.zip` | Extraiga y sirva los archivos estáticos localmente |

Desde v3.0.0, la distribución de escritorio ya no incluye paquetes ZIP portables, ZIP de macOS ni tar.gz para Linux; las compilaciones anteriores siguen disponibles en el [historial de publicaciones](https://github.com/SiriZhao/CleanText-Studio/releases). Cada paquete lleva un `BUILD_MANIFEST.json` con su commit de origen y su etiqueta exactos.

Los paquetes de Windows no están firmados. El paquete de macOS tiene una firma ad hoc y no está notarizado, por lo que el sistema puede mostrar un aviso de seguridad. Compruebe que la descarga procede de la publicación oficial y verifique su suma de verificación; no desactive las protecciones del sistema. En el primer arranque, permita el acceso a la red solo si prevé descargar un modelo o usar un proveedor en la nube.

Verifique la integridad con `SHA256SUMS.txt` de la misma publicación. En Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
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

### Revisar un texto con Escritura con IA

Seleccione texto en **Escritura con IA**, active *Proceso de texto seleccionado*, elija **Corregir** y pulse **Generar**. En escritorio con un modelo configurado, la vista previa de la solicitud muestra qué se enviará; confirme, revise el resultado en la vista Diff y aplique solo lo que acepte.

### Crear un prompt en el Estudio de instrucciones

Elija una plantilla (por ejemplo *Corregir un error* en la categoría de programación), rellene el objetivo y las variables, adjunte el rango de código pertinente, compare la estimación de tokens con el presupuesto, ejecute la revisión estática y exporte el prompt ensamblado. Guarde versiones a medida que el prompt evoluciona.

### Preparar contexto para flujos de agentes

Use el preajuste **Markdown para agentes de IA** en Conversión de archivos para reorganizar pasos numerados reconocibles mientras conserva bloques de código, rutas e instrucciones, y pegue el resultado en su agente. El preajuste es determinista; no invoca ni controla ningún agente.

### Configurar un modelo (escritorio)

Abra **Ajustes** y entre en **IA y modelos** para descargar un modelo local Qwen3.5 (con recomendación según el hardware), o en **Proveedores** para añadir su propia clave de OpenAI, DeepSeek, Anthropic, Gemini o un endpoint compatible con OpenAI. El interruptor de red gobierna ambas vías.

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
| Ejecuta modelos locales | Corregir textos sin enviar nada | Descargar Qwen3.5 en escritorio y mantener el interruptor de red apagado |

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

Una lista de acciones sencilla se mantiene como lista. Para una fórmula admitida como `$x^2 + y^2 = z^2$`, la ruta DOCX de escritorio puede exportar una ecuación editable de Word, mientras que la salida Web representa las fórmulas como texto.

En el Estudio de instrucciones (Prompt Studio), una plantilla *Corregir un error* ensambla Objetivo, Flujo de trabajo, Requisitos y Criterios de aceptación a partir de sus variables, adjunta el rango de código seleccionado, informa de la estimación de tokens frente al presupuesto y ejecuta aserciones como `contains:pasos de reproducción` antes de publicarlo.
<!-- topic:privacy -->

## Privacidad y enfoque local

- **Se ejecuta en su dispositivo de forma predeterminada:** la limpieza, la vista previa estructurada, la conversión, el ensamblado determinista de prompts, la revisión estática y las exportaciones no necesitan cuenta, clave ni red.
- **El navegador guarda su archivo en el navegador:** el worker Web procesa localmente el archivo seleccionado y el flujo de trabajo no sube contenidos. Cargar la página alojada sigue contactando con su anfitrión.
- **La red es opcional y explícita:** el interruptor de red del escritorio gobierna las descargas de modelos y todas las peticiones a la nube. Una petición a un proveedor muestra el texto seleccionado, el proveedor, el modelo y el tamaño, y solo se envía tras su confirmación.
- **Las claves se quedan en el sistema operativo:** las claves API van al almacén de credenciales del sistema donde está soportado, o viven solo en la sesión actual. Nunca se escriben en el JSON de ajustes.
- **Lo que guardan los proveedores en la nube** sigue sus términos y políticas de privacidad; el análisis de contenidos sensibles es de mejor esfuerzo, así que revise el texto antes de enviarlo.
- **Los modelos locales** ejecutan la inferencia en su máquina; los pesos del modelo se descargan aparte, se verifican con SHA-256 fijada y mantienen sus términos Apache-2.0.
- **Los datos viven localmente:** los datos del espacio de trabajo de escritorio persisten en el almacenamiento de la aplicación (verificado tras reinstalar) y los datos Web, en el almacenamiento de este navegador. Sin telemetría y sin cuenta de CleanText Studio.

Lea la documentación de [privacidad](docs/PRIVACY.md), [uso de datos con IA](docs/AI_PRIVACY.md) y [configuración de API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Arquitectura

Una sola interfaz React del espacio de trabajo funciona en ambos entornos. La aplicación de escritorio la incrusta en Tauri 2 y alcanza el motor de Python mediante un host Rust y un sidecar de JSON Lines. El cliente Web ejecuta la limpieza y la conversión compatible en workers de TypeScript.

```mermaid
flowchart LR
    UI[Interfaz del espacio de trabajo React<br/>TypeScript + Vite] --> SHELL{Entorno de ejecución}
    SHELL -->|escritorio| TAURI[Host Rust de Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Workers Web<br/>limpieza y conversión en el navegador]
    SIDECAR --> MODELS[Modelos locales mediante llama.cpp<br/>GGUF con SHA-256 fijada]
    SIDECAR --> CLOUD[Proveedores BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatibles]
```

```text
web/src/                 Interfaz React, workers TypeScript, localización
web/src-tauri/           Host Rust/Tauri 2 de escritorio
web/src-tauri/python/    Puente JSON Lines al sidecar de Python
src/cleantext_studio/    Motor Python: cleaners, document, math, intelligence, llm
evaluation/              Casos deterministas del Estudio de instrucciones
```

El escritorio heredado PySide6 (`python -m cleantext_studio.main`) es la aplicación histórica de la serie 2.x, conservada para la cobertura de regresión del núcleo. No es el punto de entrada de escritorio de v3.0.0.

<!-- topic:quality -->

## Calidad e ingeniería

Los números siguientes proceden del pipeline de publicación de v3.0.0:

- La suite de Python pasa con un 91,5 % de cobertura en los módulos del motor bajo puerta de control (se exige 90 %); 55 casos de Vitest; pruebas de extremo a extremo con Playwright en Chromium, Firefox y WebKit, incluidas ventanas móviles.
- Evaluación determinista del Estudio de instrucciones (Prompt Studio): 152 de 152 casos (`evaluation/intelligence_cases.json`). Mide el comportamiento basado en reglas, no la calidad de salida de un modelo real.
- Doce catálogos de traducción con 897 claves, coherencia del idioma de la interfaz, auditorías de cadenas visibles al usuario, comprobaciones de comportamiento de limpieza congelado y revisión de seguridad de dependencias se ejecutan en CI.
- Aceptación nativa en ejecutores reales: Windows (instalación limpia, rutas personalizadas y con espacios, recuperación de rutas protegidas, actualización desde una carga 2.5.5 verificada por suma, arranque y prueba rápida, desinstalación, reinstalación, persistencia de IndexedDB), macOS arm64 (instalación del DMG, comprobaciones de arquitectura, prueba rápida, conservación de datos) y Ubuntu 24.04 (instalación del DEB, prueba rápida, conservación de datos). Las evidencias JSON se publican con la versión.
- Cada activo de la publicación lleva un `BUILD_MANIFEST.json` (commit, etiqueta, anfitrión, estado del árbol) y `SHA256SUMS.txt` cubre el conjunto completo de activos; el archivo Web incluye un SBOM CycloneDX.

La cobertura y la evaluación determinista son puertas de control sobre las superficies analizadas, no una afirmación sobre la calidad general del producto ni sobre el comportamiento del modelo.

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

Los modelos GGUF Q4_K_M Qwen3.5-2B y Qwen3.5-4B incluidos se ejecutan en CPU mediante llama.cpp; Ajustes muestra el hardware detectado y recomienda un nivel. Otros archivos de modelo no los gestiona la aplicación.

**¿Se suben mis archivos?**

No. La limpieza y la conversión se ejecutan en local en ambos clientes. Solo una petición de IA confirmada envía el texto seleccionado al proveedor configurado.

**¿Puede convertir archivos de Word y ecuaciones?**

DOCX está admitido en ambos clientes con distinta fidelidad. El escritorio puede conservar la estructura compatible y exportar las ecuaciones reconocidas como ecuaciones editables de Word; Web puede simplificar objetos de Word y emite el texto de las fórmulas. El `.doc` binario requiere escritorio y LibreOffice local.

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
4. Quien desarrolle puede hacer un fork, crear ramas, añadir pruebas y abrir una pull request; lea [CONTRIBUTING.md](CONTRIBUTING.md) y la [guía de desarrollo](docs/DEVELOPMENT.md).

No adjunte documentos privados, claves API, información personal ni registros sin desclasificar a los issues públicos. Informe de vulnerabilidades de seguridad de forma privada siguiendo [SECURITY.md](SECURITY.md). Una [estrella en GitHub](https://github.com/SiriZhao/CleanText-Studio) ayuda a que otras personas descubran el proyecto.

<!-- topic:developer -->

## Para desarrolladores

La aplicación de escritorio publicada es Tauri 2 (Rust) que aloja el espacio de trabajo React/TypeScript con un sidecar de Python 3.12 sobre JSON Lines. La CI fija Node.js 24.14.0 y Rust stable.

Desarrollo Web, desde `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # servidor de desarrollo Vite, modo web
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desarrollo de escritorio, primero desde la raíz del repositorio y luego desde `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # compilación nativa para su sistema operativo
npm run tauri:dev                    # ejecutar la aplicación de escritorio
npm run tauri:build                  # empaquetar los instaladores
```

Las compilaciones de escritorio en Windows usan WebView2 y MSVC, y el instalador necesita Inno Setup. Las comprobaciones básicas son `ruff check .`, `mypy src` y `python -m pytest`; la CI añade puertas de localización, limpieza congelada, regresión de conversión, seguridad de dependencias y empaquetado por plataforma. La aplicación heredada PySide6 (`python -m cleantext_studio.main`) sigue disponible para la regresión del núcleo, no como entrada del producto v3.0.0.

<!-- topic:limitations -->

## Límites conocidos

- La conversión consciente de la estructura no garantiza viajes de ida y vuelta sin pérdidas ni visualmente idénticos; revise los diagnósticos y abra las exportaciones importantes en la aplicación de destino.
- Web procesa un archivo por vez con un límite de 20 MiB, sin `.doc`, sin gestión de modelos y sin inferencia.
- La importación DOCX en Web puede simplificar objetos de Word; la salida de fórmulas es texto, no OMML editable.
- La conversión de `.doc` en escritorio requiere una instalación local de LibreOffice.
- Solo las fórmulas compatibles se convierten en ecuaciones editables de Word; las expresiones mal formadas o no admitidas exigen revisión.
- La inferencia local cubre los modelos GGUF Qwen3.5-2B y Qwen3.5-4B incluidos a través del runtime llama.cpp fijado; otros archivos de modelo no se gestionan.
- Las peticiones a la nube dependen de la disponibilidad, los términos y los cargos de su proveedor.
- Los paquetes de Windows no están firmados; el paquete de macOS tiene firma ad hoc y no está notarizado.
- La evaluación determinista del Estudio de instrucciones (Prompt Studio) mide el comportamiento basado en reglas, no la calidad de salida de un modelo real.

<!-- topic:license -->

## Información del proyecto

CleanText Studio se distribuye bajo la [licencia MIT](LICENSE). Consulte el [historial de cambios](CHANGELOG.md) para la trayectoria del proyecto, la [política de seguridad](SECURITY.md) para informes de vulnerabilidades, las [licencias de terceros](THIRD_PARTY_LICENSES.md) y los [avisos](THIRD_PARTY_NOTICES.md) para la atribución de dependencias, y [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) para las compilaciones publicadas. Los pesos de los modelos se licencian bajo Apache-2.0 y se descargan aparte. Mantenedor: SiriZhao. Se agradecen los informes de fallos concretos, las mejoras de documentación y las contribuciones de traducción.
