<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logo von CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Klare Dokumente. Bereit für den nächsten Schritt.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">MIT-Lizenz</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web-Arbeitsbereich ausprobieren</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Desktop-App herunterladen</a> · <a href="docs/USER_GUIDE.md">Benutzerhandbuch</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Neueste Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![CleanText Studio Desktop-Arbeitsbereich](assets/screenshots/current/locale-main-de.png)

CleanText Studio ist ein quelloffener Arbeitsbereich, der kopierte Texte und Dokumente in übersichtliche, strukturierte Markdown-, TXT- und Word-Dateien überführt. Hier lassen sich Inhalte bereinigen und konvertieren, in der Vorschau prüfen und strukturelle Hinweise lesen. Die Desktop-App eignet sich für Dateiwarteschlangen und umfangreichere Word-Dokumente; die Web-Version verarbeitet eine Datei direkt im Browser und benötigt keine Installation.

[**Web-Arbeitsbereich ausprobieren**](https://sirizhao.github.io/CleanText-Studio/) · [**Desktop-App herunterladen**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Benutzerhandbuch lesen](docs/USER_GUIDE.md)

Wenn CleanText Studio Studium, Arbeit oder Entwicklung erleichtert, hilft ein [Stern auf GitHub](https://github.com/SiriZhao/CleanText-Studio) anderen dabei, das Projekt zu finden.

<!-- topic:toc -->
## Inhalt

[Warum dieses Projekt](#warum-cleantext-studio) · [Funktionen](#funktionen) · [Desktop oder Web](#desktop-oder-web) · [Schnelleinstieg](#in-fünf-minuten-startklar) · [Anwendungsfälle](#für-wen-ist-es-gedacht) · [Formate](#formatübersicht) · [Beispiele](#nachvollziehbare-beispiele) · [Architektur](#architektur-im-überblick) · [Datenschutz](#datenschutz-und-datenkontrolle) · [FAQ](#häufige-fragen) · [Mitwirken](#am-projekt-mitwirken)

<!-- topic:why -->
## Warum CleanText Studio

Aus Browsern, Chats oder KI-Tools kopierter Text enthält oft ungünstige Zeilenumbrüche, überflüssige Markdown-Zeichen und uneinheitliche Listen. Überschriften, Tabellenzellen und Formeln in Word sind außerdem mehr als einfache Zeichenfolgen. Eine Suche-und-Ersetzen-Funktion kann nützliche Struktur und Formatierungsreste nicht zuverlässig auseinanderhalten.

Mit CleanText Studio lassen sich Dokumente bereinigen und umwandeln, bevor Sie die strukturierte Vorschau und Diagnosehinweise prüfen und den Export erstellen. Markdown ist ein Textformat mit einfachen Markierungen für Überschriften, Listen, Links, Code und Tabellen; DOCX ist das bearbeitbare Dokumentformat von Word. Die Umwandlung hilft beim Weiterbearbeiten, Teilen und beim Zusammenstellen von Kontext für KI-gestützte Arbeitsabläufe.

Die Web-Version lässt sich ohne Desktop-Installation ausprobieren. Für keine der beiden Versionen ist ein CleanText-Studio-Konto erforderlich. Das Projekt steht unter der MIT-Lizenz. Für die grundlegende Bereinigung und Umwandlung brauchen Sie weder einen KI-Dienst noch einen API-Schlüssel oder ein kostenpflichtiges Modell.

<!-- topic:features -->
## Funktionen

- **Textbereinigung:** Legen Sie fest, wie Markdown-Markierungen, Absätze und Zeilenumbrüche, URLs sowie aufgeteilte Aktionsbezeichnungen behandelt werden. Prüfen Sie Quelle und Ergebnis vor dem Kopieren oder Export.
- **Dokumentstruktur:** Überschriften, Absätze, Listen, Links, Code, Tabellen und unterstützte Formeln werden als Dokumentelemente behandelt, statt Zeichen pauschal zu entfernen.
- **Markdown-, TXT- und Word-Konvertierung:** Markdown, UTF-8-Text und DOCX lassen sich importieren und exportieren. Diagnosehinweise nennen Inhalte, die geprüft werden sollten.
- **Tabellen und Formeln:** Die Desktop-Version verarbeitet native Word-Tabellen, unterstützte verbundene Zellen sowie erkannte LaTeX-ähnliche oder Word-OMML-Formeln. Unterstützte Formeln können als bearbeitbare Word-Gleichungen ausgegeben werden; das ist keine vollständige LaTeX-Unterstützung.
- **Agent-ready Markdown:** Eine deterministische Voreinstellung strukturiert erkennbare Schritte und Listen und erhält Codeblöcke, Pfade und Anweisungen. Sie ruft Codex, Claude Code oder andere Agenten weder auf noch steuert oder integriert sie diese offiziell.
- **Optionale KI-Überarbeitung:** Auf dem Desktop konfigurieren Sie Ihren Anbieter und Schlüssel, prüfen den ausgewählten Text und die Anfrage und bestätigen den Versand. Übernehmen Sie einen Vorschlag erst nach eigener Prüfung.
- **Mehrsprachige Oberfläche:** Beide Clients unterstützen zwölf Sprachen, darunter Arabisch mit RTL-Schreibrichtung, sowie helle, dunkle und systemabhängige Designs.

<!-- topic:desktop -->
<!-- topic:web -->
## Desktop oder Web

| Funktion | Desktop | Web |
| --- | --- | --- |
| Markdown, TXT und DOCX ein- und ausgeben | Ja | Ja |
| Älteres binäres `.doc` | Mit lokal installiertem LibreOffice | Nicht unterstützt |
| Mehrere Dateien | Dateiwarteschlange | Eine Datei pro Durchgang |
| Dateigröße | Abhängig von verfügbaren Systemressourcen | 20 MiB je Datei |
| Word-Tabellen und verbundene Zellen | Native Tabellen und unterstützte Verbindungen | Importierte Strukturen können normalisiert werden |
| Word-Formeln | Unterstütztes OMML kann bearbeitbar bleiben | Formeln werden als Text dargestellt |
| Optionale KI-Überarbeitung | Mit selbst konfiguriertem Anbieter | Nicht verfügbar |
| Sprachen und Designs | 12; hell, dunkel, System | 12; hell, dunkel, System |

Der Web-Client ist eine statische Browser-Anwendung. Ein Web Worker verarbeitet ausgewählte Dateien lokal im Browser; die Bereinigungs- und Konvertierungsabläufe laden den Dateiinhalt nicht hoch. Beim Aufruf der gehosteten Website fallen normale Anfragen an den Hosting-Anbieter an, und ein Offline-Betrieb ist nicht garantiert. Für eine schnelle Einzeldatei-Aufgabe eignet sich Web. Dateiwarteschlange, altes `.doc`, umfangreichere Word-Strukturen und optionale KI-Überarbeitung gibt es in der Desktop-App.

![Dokumentkonvertierung in CleanText Studio](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## In fünf Minuten startklar

### Web-Version ausprobieren

1. Öffnen Sie den [CleanText-Studio-Webarbeitsbereich](https://sirizhao.github.io/CleanText-Studio/). Konto und API-Schlüssel sind nicht erforderlich.
2. Wählen Sie in der Seitenleiste **Text Cleaning** oder **Document Conversion**.
3. Fügen Sie Text in das Quellfeld ein oder öffnen Sie über **Open file** eine Markdown-, TXT- oder DOCX-Datei mit höchstens 20 MiB.
4. Wählen Sie beim Konvertieren das Zielformat und bei Bedarf eine Voreinstellung wie **Agent-ready Markdown**.
5. Starten Sie **Clean text** oder **Convert**, prüfen Sie Vorschau und Diagnose und wählen Sie anschließend **Copy** oder **Download**.

Die fett markierten Namen sind die tatsächlichen Bezeichnungen der englischen Oberfläche; insgesamt stehen zwölf Sprachen zur Wahl. Web unterstützt weder binäres `.doc` noch Stapelverarbeitung oder KI-Überarbeitung. Word-spezifische Objekte können vereinfacht werden; Formeln werden als Text und nicht als native Word-Gleichung ausgegeben. Details enthält der [Konvertierungsleitfaden](docs/DOCUMENT_CONVERSION.md).

### Anleitung 1: Text aus einem KI-Tool bereinigen

Öffnen Sie **Text Cleaning**, fügen Sie den Entwurf ein, wählen Sie passende Bereinigungsoptionen und starten Sie den Vorgang. Vergleichen Sie Quelle und Ergebnis in der Text- oder Dokumentvorschau. Prüfen Sie Überschriften, Listen, Links und Formeln und kopieren oder exportieren Sie anschließend als Markdown, TXT oder DOCX. Bewahren Sie das Original auf, bis Sie den Export kontrolliert haben.

### Anleitung 2: Markdown in ein bearbeitbares Word-Dokument umwandeln

Öffnen Sie in **Document Conversion** eine `.md`-Datei, wählen Sie DOCX als Ziel und eine geeignete Strukturvoreinstellung. Prüfen Sie nach der Konvertierung Vorschau, Diagnosen, Tabellen und Formeln. Laden Sie das Dokument herunter und öffnen Sie es in Word oder einem kompatiblen DOCX-Editor. Seitenaufteilung und Layout müssen nicht exakt übereinstimmen.

### Anleitung 3: Markdown für einen Agenten vorbereiten

Öffnen Sie in der Desktop-Version unter **Document Conversion** eine TXT- oder DOCX-Datei, wählen Sie Markdown und **Agent-ready Markdown**. Kontrollieren Sie Überschriften, Schritte, Listen, Codeblöcke, Pfade und Diagnosen vor dem Export. Verwenden Sie die Markdown-Datei anschließend als Kontext oder Anweisung für den Agenten Ihrer Wahl. CleanText Studio bereitet das Dokument vor; der Agent läuft separat.

<!-- topic:download -->
## Herunterladen und installieren

Die Pakete stehen in der [neuesten GitHub-Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest) bereit:

- **Windows x64:** Setup-Installer für die reguläre Installation oder Portable-ZIP zum Entpacken und Starten.
- **macOS Apple Silicon:** ZIP für Macs mit Apple-Silicon-Prozessor.
- **Linux x86_64:** tar.gz-Paket.
- **Web:** Offline-ZIP; einzelne Browserfunktionen oder Integrationen können dennoch eine Netzwerkverbindung erfordern.

Die Desktop-Pakete enthalten ihre Laufzeitumgebung; Python muss nicht separat installiert werden. Die aktuelle Anwendungsversion ist **2.5.5**. Die Revision **v2.5.5-r1** besitzt eigene Pakete, getrennt von den Dateien des ursprünglichen Tags `v2.5.5`. Verwenden Sie den Link zur neuesten Version und nicht veraltete Dateinamen.

Windows-Pakete sind unsigniert. Das macOS-Paket ist weder signiert noch notarisiert und kann daher eine Systemwarnung auslösen. Prüfen Sie die offizielle Quelle und die Prüfsumme; schalten Sie den Systemschutz nicht aus. Den Windows-Installer entfernen Sie über die Systemeinstellungen. Bei der portablen Version genügt es, den entpackten Ordner zu löschen. Folgen Sie unter macOS nach dem Entpacken den üblichen Sicherheitshinweisen. Fehlt unter Linux eine Systembibliothek, lesen Sie die Hinweise zur Version.

Laden Sie `SHA256SUMS.txt` aus derselben Version herunter und vergleichen Sie die Prüfsumme des Pakets. Beispiel für Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-r1-Windows-x64-Setup.exe -Algorithm SHA256
```

Der Hash-Vergleich bestätigt die Übereinstimmung mit dem veröffentlichten Wert, ersetzt jedoch keine Codesignatur. Weitere Informationen stehen in der [Build- und Release-Anleitung](docs/RELEASE.md).

<!-- topic:privacy -->
## Datenschutz und Datenkontrolle

Die grundlegende Bereinigung, Vorschau und Dokumentkonvertierung laufen lokal. Der Web Worker verarbeitet die ausgewählte Datei im Browser; die Bereinigungs- und Konvertierungsabläufe laden ihren Inhalt nicht hoch. Beim Besuch der gehosteten Website werden normale Webanfragen gesendet; Offline-Nutzung ist nicht garantiert.

KI-Überarbeitung ist optional und nur in der Desktop-App verfügbar. Nachdem Sie einen Anbieter eingerichtet, Text ausgewählt, die Anfrage geprüft und den Versand bestätigt haben, wird der ausgewählte Text an den konfigurierten Dienst gesendet. Dessen Umgang mit den Daten richtet sich nach den eigenen Richtlinien. Wo unterstützt, speichert der Betriebssystem-Schlüsselbund API-Schlüssel; alternativ bleiben sie auf die aktuelle Sitzung beschränkt. In gewöhnliches Einstellungs-JSON werden sie nicht geschrieben. Die Erkennung sensibler Daten erfolgt nach bestem Bemühen und ist keine Garantie. Prüfen Sie Text und Anbieter vor dem Versand.

Weitere Informationen: [Datenschutz](docs/PRIVACY.md), [KI-Datenverarbeitung](docs/AI_PRIVACY.md), [API-Konfiguration](docs/API_CONFIGURATION.md) und [Sicherheitsrichtlinie](SECURITY.md).

<!-- topic:scenarios -->
## Für wen ist es gedacht

| Zielgruppe | Typische Aufgabe | Praktischer Einstieg |
| --- | --- | --- |
| Einsteiger | Umbrüche aus Browser oder Chat bereinigen | Einfügen, Vorschau prüfen und Ergebnis kopieren oder laden |
| Studierende | Vorlesungsnotizen und Lernmaterial ordnen | Überschriften und Listen erhalten, als bearbeitbares DOCX exportieren |
| Forschende | Unterstützte Formeln und Tabellen nach Word übernehmen | Auf dem Desktop konvertieren und Diagnosen prüfen |
| Büroanwender | Besprechungsnotizen oder Berichte ordnen | TXT, Markdown oder DOCX öffnen, Struktur prüfen und exportieren |
| Schreibende | Einen Entwurf in anderen Formaten weiterverwenden | Vorschau vergleichen, bevor Sie das Ergebnis teilen |
| KI-Anwender | Aufgaben und Projektkontext vorbereiten | Agent-ready Markdown exportieren, Code und Pfade prüfen |
| Entwickler | Spezifikationen und Repository-Notizen pflegen | Überschriften, Links, Listen und Code gut lesbar halten |

<!-- topic:conversion -->
## Formatübersicht

Die aufgeführten Eingabeformate können in die angegebenen Zielformate umgewandelt werden. Binäres `.doc` ist ein älteres Word-Format und nicht eine andere Bezeichnung für DOCX.

| Quelle | Desktop-Ziele | Web-Ziele | Hinweise |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Struktur für Vorschau und Export wird analysiert |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Strukturerkennung hängt von Inhalt und Voreinstellung ab |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Web kann Word-spezifische Objekte vereinfachen |
| Binäres `.doc` | Markdown, TXT, DOCX mit lokalem LibreOffice | Nicht unterstützt | LibreOffice muss separat installiert sein |

Die Desktop-Konvertierung nutzt für unterstützte Inhalte einen strukturierten Dokumentbaum und kann native Tabellen, unterstützte verbundene Zellen sowie erkannte Formeln erhalten. Kopf- und Fußzeilen, Textfelder, Kommentare, Felder, Fußnoten, Bilder, komplexe Tabellen und nicht unterstützte Formeln lassen sich möglicherweise nicht vollständig übertragen. Auch Markdown kann nicht jedes Word-Layout ausdrücken. Prüfen Sie Diagnosen und wichtige Exporte in der Zielanwendung. Eine verlustfreie oder pixelgenau gleiche Konvertierung wird nicht garantiert. Weitere Grenzen erläutert der [Konvertierungsleitfaden](docs/DOCUMENT_CONVERSION.md).

<!-- topic:examples -->
## Nachvollziehbare Beispiele

Die Voreinstellung Agent-ready Markdown wendet feste Regeln auf erkannte nummerierte Schritte an; sie lässt keinen Modelltext generieren.

**Eingabetext**

```text
1. Projektziel
Zielgruppe und Umfang beschreiben.
2. Einschränkungen
Quelldateien unverändert lassen.
```

**Tatsächliche Ausgabe des Desktop-Konverters**

```markdown
# Projektziel
Zielgruppe und Umfang beschreiben.
## Einschränkungen
Quelldateien unverändert lassen.
```

Eine gewöhnliche Aufgabenliste behält ihren Inhalt:

```text
- Quelle prüfen
- Warnungen kontrollieren
- Ergebnis exportieren
```
In Markdown bleibt sie eine Liste; sie wird weder in Überschriften umgewandelt noch von einem Modell umgeschrieben.

Eine unterstützte Formel wie `$x^2 + y^2 = z^2$` kann im Desktop-DOCX-Ablauf als bearbeitbare Word-Gleichung ausgegeben werden. Prüfen Sie Diagnose und Ergebnis: Das Beispiel bedeutet keine vollständige LaTeX-Unterstützung; Web gibt Formeln als Text aus.

<!-- topic:architecture -->
## Architektur im Überblick

Desktop- und Browser-Clients besitzen getrennte Verarbeitungspfade. Sie teilen Produktkonzepte und Lokalisierungsarbeit, aber keine gemeinsame plattformübergreifende Laufzeit.

```mermaid
flowchart LR
  U["Nutzer"] --> D["Desktop: Python / PySide6"]
  U --> W["Web: TypeScript / Vite"]
  D --> DC["Bereinigung und Dokumentkonvertierung"]
  DC --> DT["Dokumentbaum / Import / Export / Formeln"]
  DT --> DP["Vorschau und Diagnose"]
  D --> AI["Optionale Provider-Schnittstelle"]
  AI --> EXT["Vom Nutzer bestätigte Anfrage"]
  W --> WW["Browser-Web-Worker"]
  WW --> WC["Bereinigung und Konvertierung im Browser"]
  WC --> WP["Vorschau und Download"]
```

Die Desktop-App trennt Bereiniger, Dokumentmodelle und Adapter, Konverter, Import/Export, Formelverarbeitung, PySide6-Oberfläche und optionale KI-Provider. Die statische Web-App hat eine eigene TypeScript-Worker-Pipeline und Browserbibliotheken; sie nutzt weder die LibreOffice-Anbindung noch die KI-Provider-Schicht der Desktop-App.

```text
src/cleantext_studio/  Desktop-App und Dokumentverarbeitung
web/src/               Browser-Arbeitsbereich, Worker, Konvertierung, Lokalisierung
tests/                 Unit-, Dokument-, Integrations-, Regressions- und UI-Tests
docs/                  Benutzer-, Konvertierungs-, Datenschutz-, Architektur- und Dev-Guides
```

<!-- topic:limitations -->
## Bekannte Grenzen

- Strukturbezogene Konvertierung garantiert weder Verlustfreiheit noch ein pixelgenau identisches Layout.
- Web verarbeitet eine Datei pro Durchgang bis maximal 20 MiB; `.doc` und KI-Überarbeitung werden nicht unterstützt.
- Beim Web-DOCX-Import können Word-spezifische Objekte vereinfacht werden. Formeln werden als Text und nicht als bearbeitbare OMML-Gleichung ausgegeben.
- Für die Konvertierung binärer `.doc`-Dateien auf dem Desktop muss LibreOffice lokal installiert sein.
- Nur unterstützte Formeln lassen sich als bearbeitbare Word-Gleichungen exportieren. Fehlerhafte oder nicht unterstützte Ausdrücke müssen geprüft werden.
- Dokumentelemente können vereinfacht oder ausgelassen werden. Kontrollieren Sie Diagnosehinweise und wichtige Ergebnisse in der Zielanwendung.
- Optionale KI-Überarbeitung erfordert einen selbst konfigurierten Anbieter und kann Kosten verursachen. Ein öffentlicher API-Schlüssel wird nicht bereitgestellt.

<!-- topic:faq -->
## Häufige Fragen

**Ist das kostenlos? Brauche ich ein Konto?**

Das Projekt steht unter der MIT-Lizenz. Für Web-Version und Desktop-App ist kein CleanText-Studio-Konto erforderlich.

**Brauche ich KI oder einen API-Schlüssel?**

Nein. Bereinigung und Konvertierung funktionieren ohne KI. Einen eigenen Schlüssel benötigen Sie nur für die optionale KI-Überarbeitung auf dem Desktop.

**Werden meine Dateien hochgeladen?**

Die Bereinigungs- und Konvertierungsabläufe verarbeiten Inhalte lokal; Web nutzt einen Browser-Worker. Wenn Sie eine KI-Anfrage bestätigen, wird der ausgewählte Text an Ihren konfigurierten Anbieter gesendet.

**Werden Word-Dokumente und Formeln unterstützt?**

Beide Versionen können DOCX verarbeiten, aber mit unterschiedlicher Erhaltung. Desktop kann unterstützte Strukturen übernehmen und erkannte Formeln als bearbeitbare Word-Gleichungen exportieren. Web kann Word-Objekte vereinfachen und Formeln als Text ausgeben. Binäres `.doc` erfordert Desktop und lokales LibreOffice.

**Warum sieht das exportierte Word-Dokument anders aus?**

Word enthält Layouts und Objekte, die Markdown oder der Browserkonverter nicht abbilden kann. Prüfen Sie die Diagnosen und die [Konvertierungshinweise](docs/DOCUMENT_CONVERSION.md) und öffnen Sie den Export in einem DOCX-Editor.

**Warum warnt mein Betriebssystem vor dem Download?**

Die aktuellen Windows-Pakete sind unsigniert; das macOS-Paket ist ebenfalls unsigniert und nicht notarisiert. Laden Sie über die offizielle Release-Seite, gleichen Sie die Prüfsumme ab und beachten Sie die Hinweise des Systems. Deaktivieren Sie keine Schutzfunktionen.

**Wie ändere ich Sprache oder Design?**

Wählen Sie unter **Settings** eine Sprache oder **Light**, **Dark** bzw. **System**. Beide Clients unterstützen zwölf Sprachen und diese drei Designoptionen.

<!-- topic:contribute -->
## Am Projekt mitwirken

Zum Mitwirken müssen Sie nicht programmieren. Testen Sie einen Ablauf, teilen Sie einen konkreten Anwendungsfall, melden Sie einen reproduzierbaren Fehler oder weisen Sie auf eine unnatürliche Übersetzung hin. Auch Dokumentation und Lokalisierung sind wertvolle Beiträge.

1. Prüfen Sie [bestehende Issues](https://github.com/SiriZhao/CleanText-Studio/issues) und Pull Requests. Größere Änderungen sollten vorher besprochen werden.
2. Geben Sie bei einem Fehler Version, Betriebssystem, Schritte zur Reproduktion, erwartetes und tatsächliches Verhalten im [Bug-Report-Formular](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml) an.
3. Entwickler können das Repository forken, einen fokussierten Branch anlegen, Änderungen testen und einen Pull Request erstellen.
4. Lesen Sie [CONTRIBUTING.md](CONTRIBUTING.md), den [Entwicklungsleitfaden](docs/DEVELOPMENT.md) und den [Übersetzungsleitfaden](docs/TRANSLATION_GUIDE.md).

Veröffentlichen Sie keine privaten Dokumente, API-Schlüssel, persönlichen Daten oder unbereinigten Protokolle in öffentlichen Issues. Sicherheitslücken melden Sie privat gemäß [SECURITY.md](SECURITY.md). Wenn das Projekt hilfreich ist, hilft ein [GitHub-Stern](https://github.com/SiriZhao/CleanText-Studio) anderen beim Auffinden.

<!-- topic:developer -->
## Für Entwickler

Der Desktop-Client nutzt Python 3.12 und PySide6. Der statische Web-Client basiert auf TypeScript, Vite und Browser-Web-Workern; CI verwendet fest Node.js 24.14.0. Beginnen Sie mit [Entwicklung](docs/DEVELOPMENT.md), [Architektur](docs/ARCHITECTURE.md), [Dokumentkonvertierung](docs/DOCUMENT_CONVERSION.md) und [Mitwirken](CONTRIBUTING.md).

Unter Windows Umgebung einrichten und Desktop-App starten:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

Den Web-Entwicklungsserver starten Sie aus dem Repository-Stamm:

```sh
cd web
npm ci
npm run dev
```

Die wichtigsten Prüfungen sind `ruff check .`, `mypy src` und `python -m pytest`. Führen Sie in `web/` `npm test`, `npm run build` und `npm run e2e` aus. CI prüft außerdem Lokalisierung, eingefrorenes Bereinigungsverhalten, Konvertierungsregressionen, Abhängigkeitssicherheit und Pakete für unterstützte Plattformen. Maßgeblich für Plattformmatrix und Grenzwerte ist der Workflow; ein lokaler Test belegt keine Prüfung auf anderen Betriebssystemen.

<!-- topic:license -->
## Projektinformationen

CleanText Studio wird unter der [MIT-Lizenz](LICENSE) veröffentlicht. Die [Änderungshistorie](CHANGELOG.md) beschreibt die Entwicklung; [SECURITY.md](SECURITY.md) erläutert Sicherheitsmeldungen; [Drittanbieter-Lizenzen](THIRD_PARTY_LICENSES.md) und [Hinweise](THIRD_PARTY_NOTICES.md) führen Abhängigkeiten auf; veröffentlichte Pakete finden Sie unter [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Maintainer: SiriZhao. Konkrete Fehlerberichte sowie Beiträge zu Dokumentation und Lokalisierung sind willkommen.
