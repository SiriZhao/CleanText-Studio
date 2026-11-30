<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logotipo de CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Un espacio de trabajo de documentos y Markdown, de código abierto, para personas y agentes de IA.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licencia MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Abrir el espacio Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Descargar la aplicación de escritorio</a> · <a href="docs/USER_GUIDE.md">Guía de usuario</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Última versión](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Espacio de trabajo de escritorio de CleanText Studio](assets/screenshots/current/locale-main-es.png)

CleanText Studio ayuda a convertir texto copiado y documentos de trabajo en archivos Markdown, TXT y Word claros y estructurados. La aplicación de escritorio ofrece las funciones completas de limpieza y conversión; la versión Web procesa y exporta archivos localmente en el navegador.

<!-- topic:why -->
## Por qué usar CleanText Studio

- Limpia texto copiado o borradores generados con IA sin perder títulos, listas, tablas, código, enlaces ni fórmulas compatibles.
- Convierte entre Markdown, TXT y DOCX, consulta los diagnósticos y usa el modo Agent-ready Markdown para conservar instrucciones y código.
- Revisa el resultado antes de exportar. La aplicación de escritorio también abre archivos binarios DOC antiguos mediante una instalación local de LibreOffice.

<!-- topic:features -->
## Funciones principales

- **Limpieza de texto:** configura el tratamiento de Markdown, párrafos, URL y etiquetas de operación fragmentadas.
- **Estructura documental:** un árbol común conserva títulos, listas, tablas, celdas combinadas, enlaces y fórmulas de Word compatibles durante la vista previa y la exportación.
- **Conversión:** admite entrada y salida Markdown, TXT y DOCX. Las fórmulas compatibles pueden convertirse en ecuaciones editables de Word. Los elementos que quizá no se conserven aparecen en los diagnósticos y pueden requerir revisión.
- **Mejora opcional con IA:** configura un proveedor con tu propia clave y revisa el contenido antes de enviarlo. La sugerencia de IA no sustituye el resultado local sin confirmación.
- **Interfaz:** doce idiomas, incluido el árabe RTL, y temas claro, oscuro o según el sistema.

<!-- topic:desktop -->
<!-- topic:web -->
## Escritorio y Web

| Función | Escritorio | Web |
| --- | --- | --- |
| Entrada y salida | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| `.doc` binario | Requiere LibreOffice local | No compatible |
| Conversión por lotes | Cola de archivos | Un archivo cada vez |
| Limpieza | Completa y estructurada | Flujo de limpieza en el navegador |
| Límite de archivo | Según los recursos disponibles | 20 MiB por archivo |
| Estructura de Word | Tablas nativas, celdas combinadas y fórmulas OMML compatibles | Puede simplificar elementos propios de Word; las fórmulas se representan como texto |
| Mejora con IA | Proveedor BYOK opcional | No disponible |
| Idiomas y temas | 12 idiomas; claro, oscuro y sistema | 12 idiomas; claro, oscuro y sistema |

La versión Web procesa documentos en un Web Worker del navegador y no sube los archivos. Consulta la [guía de conversión](docs/DOCUMENT_CONVERSION.md) para conocer los formatos y sus límites.

<!-- topic:download -->
## Descarga e inicio rápido

Abre el [espacio Web](https://sirizhao.github.io/CleanText-Studio/) sin instalar nada. Las versiones de escritorio están en [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- Instalador y ZIP portátil para Windows x64
- ZIP para macOS Apple Silicon
- tar.gz para Linux x86_64
- ZIP Web para uso sin conexión

La versión **v2.5.5-r1** contiene paquetes revisados; la versión de la aplicación sigue siendo **2.5.5**. Sus archivos son distintos de los publicados bajo la etiqueta original `v2.5.5`. Descarga `SHA256SUMS.txt` desde la misma versión y compara el hash del archivo. Los paquetes de Windows no están firmados; los de macOS tampoco están firmados ni notariados.

Para desarrollar desde el código fuente, usa Python 3.12:

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

<!-- topic:privacy -->
## Privacidad

La limpieza y conversión de documentos se ejecutan localmente. Los archivos de la versión Web permanecen en el navegador. La mejora opcional con IA de escritorio envía el texto seleccionado al proveedor que configures solo después de que revises y confirmes la solicitud. El tratamiento posterior depende de las políticas de ese proveedor. Cuando la plataforma lo permite, las claves API se guardan en el almacén de credenciales del sistema; también pueden mantenerse solo durante la sesión. No se escriben en el JSON de configuración normal. Consulta [IA y privacidad](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Desarrollo y contribuciones

La aplicación de escritorio usa Python y PySide6; la Web estática usa TypeScript, Vite y workers del navegador. El código principal está en `src/cleantext_studio/` y el de Web en `web/src/`. Empieza por la [guía de desarrollo](docs/DEVELOPMENT.md), la [arquitectura](docs/ARCHITECTURE.md) y las [pautas de contribución](CONTRIBUTING.md).

Ejecuta `ruff check .`, `mypy src` y `python -m pytest`. En `web/`, ejecuta `npm ci`, `npm test`, `npm run build` y `npm run e2e`.

<!-- topic:license -->
## Proyecto

El proyecto se distribuye bajo la [Licencia MIT](LICENSE). Consulta también el [registro de cambios](CHANGELOG.md), la [política de seguridad](SECURITY.md), las [licencias de terceros](THIRD_PARTY_LICENSES.md) y los [avisos de terceros](THIRD_PARTY_NOTICES.md). Se agradecen los informes de errores, las mejoras concretas y las contribuciones a la documentación y las traducciones.
