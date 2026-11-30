<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio Logo"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Ein quelloffener Dokument- und Markdown-Arbeitsplatz für Menschen und KI-Agenten.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT-Lizenz</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web-Arbeitsplatz öffnen</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Desktop-App herunterladen</a> · <a href="docs/USER_GUIDE.md">Benutzerhandbuch</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Neueste Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio Desktop-Arbeitsplatz](assets/screenshots/current/locale-main-de.png)

CleanText Studio macht aus kopierten Texten und Arbeitsdokumenten übersichtliche, strukturierte Markdown-, TXT- und Word-Dateien. Die Desktop-App bietet die vollständige Textbereinigung und Dokumentkonvertierung. Die Web-Version verarbeitet und exportiert Dateien lokal im Browser.

<!-- topic:why -->
## Warum CleanText Studio

- Bereinigen Sie kopierte Texte und KI-Entwürfe, ohne Überschriften, Listen, Tabellen, Code, Links oder unterstützte Formeln zu verlieren.
- Konvertieren Sie Markdown, TXT und DOCX, prüfen Sie Diagnosen und nutzen Sie das Agent-ready-Markdown-Profil, das Anweisungen und Code unverändert lässt.
- Prüfen Sie das Ergebnis vor dem Export. Die Desktop-App liest auch ältere binäre DOC-Dateien über ein lokal installiertes LibreOffice ein.

<!-- topic:features -->
## Funktionen

- **Textbereinigung:** Legen Sie fest, wie Markdown-Zeichen, Absätze, URLs und fragmentierte Aktionshinweise behandelt werden.
- **Dokumentstruktur:** Ein gemeinsamer Dokumentbaum erhält Überschriften, Listen, Tabellen, verbundene Zellen, Links und unterstützte Word-Formeln in Vorschau und Export.
- **Konvertierung:** Markdown, TXT und DOCX als Ein- und Ausgabe. Unterstützte Formeln lassen sich als bearbeitbare Word-Formeln ausgeben. Möglicherweise vereinfachte Elemente werden in Diagnosen aufgeführt und können eine Prüfung erfordern.
- **Optionale KI-Optimierung:** Richten Sie einen Anbieter mit Ihrem eigenen Schlüssel ein und prüfen Sie den Text vor dem Senden. Ein KI-Vorschlag ersetzt das lokale Ergebnis nicht automatisch.
- **Oberfläche:** Zwölf Sprachen, darunter Arabisch mit RTL, sowie helle, dunkle oder systemabhängige Darstellung.

<!-- topic:desktop -->
<!-- topic:web -->
## Desktop und Web im Vergleich

| Funktion | Desktop | Web |
| --- | --- | --- |
| Ein- und Ausgabe | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| Binäres `.doc` | Lokales LibreOffice erforderlich | Nicht unterstützt |
| Stapelverarbeitung | Dateiwarteschlange | Eine Datei pro Vorgang |
| Bereinigung | Vollständig und strukturerhaltend | Bereinigungsablauf im Browser |
| Dateigröße | Abhängig von verfügbaren Systemressourcen | 20 MiB je Datei |
| Word-Struktur | Native Tabellen, unterstützte verbundene Zellen und OMML-Formeln | Word-spezifische Objekte können vereinfacht werden; Formeln werden als Text dargestellt |
| KI-Optimierung | Optionaler BYOK-Anbieter | Nicht verfügbar |
| Sprachen und Darstellung | 12 Sprachen; hell, dunkel, System | 12 Sprachen; hell, dunkel, System |

Die Web-Version verarbeitet Dokumente in einem Browser-Web-Worker und lädt sie nicht hoch. Formate und Einschränkungen beschreibt der [Konvertierungsleitfaden](docs/DOCUMENT_CONVERSION.md).

<!-- topic:download -->
## Download und Schnellstart

Der [Web-Arbeitsplatz](https://sirizhao.github.io/CleanText-Studio/) benötigt keine Installation. Desktop-Versionen finden Sie bei [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest):

- Windows-x64-Installationsprogramm und portable ZIP-Datei
- ZIP-Datei für macOS Apple Silicon
- tar.gz für Linux x86_64
- Offline nutzbare Web-ZIP-Datei

Das Release **v2.5.5-r1** enthält überarbeitete Pakete; die Anwendungsversion bleibt **2.5.5**. Die Dateien unterscheiden sich von denen des ursprünglichen Tags `v2.5.5`. Laden Sie `SHA256SUMS.txt` aus demselben Release herunter und vergleichen Sie den Datei-Hash. Windows-Pakete sind unsigniert; macOS-Pakete sind ebenfalls unsigniert und nicht notariell beglaubigt.

Für die Entwicklung aus dem Quellcode benötigen Sie Python 3.12:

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
## Datenschutz

Textbereinigung und Dokumentkonvertierung laufen lokal. Dateien der Web-Version bleiben im Browser. Die optionale KI-Optimierung der Desktop-App sendet ausgewählten Text erst dann an den konfigurierten Anbieter, wenn Sie die Anfrage geprüft und bestätigt haben. Für die weitere Verarbeitung gelten dessen Richtlinien. Sofern unterstützt, liegen API-Schlüssel im Anmeldedatenspeicher des Betriebssystems; alternativ bleiben sie auf die Sitzung beschränkt. In gewöhnliche Einstellungs-JSON-Dateien werden sie nicht geschrieben. Einzelheiten stehen unter [KI und Datenschutz](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Entwicklung und Beiträge

Die Desktop-App basiert auf Python und PySide6, die statische Web-App auf TypeScript, Vite und Browser-Workern. Der Kern liegt in `src/cleantext_studio/`, der Web-Code in `web/src/`. Lesen Sie den [Entwicklungsleitfaden](docs/DEVELOPMENT.md), die [Architekturbeschreibung](docs/ARCHITECTURE.md) und die [Beitragsrichtlinien](CONTRIBUTING.md).

Führen Sie `ruff check .`, `mypy src` und `python -m pytest` aus. In `web/` verwenden Sie `npm ci`, `npm test`, `npm run build` und `npm run e2e`.

<!-- topic:license -->
## Projekt

Das Projekt steht unter der [MIT-Lizenz](LICENSE). Beachten Sie außerdem das [Änderungsprotokoll](CHANGELOG.md), die [Sicherheitsrichtlinie](SECURITY.md), die [Lizenzen von Drittanbietern](THIRD_PARTY_LICENSES.md) und die [Hinweise zu Drittanbietern](THIRD_PARTY_NOTICES.md). Fehlerberichte, gezielte Korrekturen sowie Beiträge zu Dokumentation und Übersetzungen sind willkommen.
