<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5 – stabile Version** · [Web-Arbeitsbereich online öffnen](https://sirizhao.github.io/CleanText-Studio/) · [Desktop-Pakete herunterladen](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Lokal starten](web/README.md)
>
> CleanText Studio is an open-source Document & Markdown Studio for humans and AI agents. Text Cleaning removes presentation residue. Document Conversion preserves structure across Markdown, TXT, DOCX, and real binary DOC input through the desktop LibreOffice bridge.


<p align="center"><strong>Verwandeln Sie chaotischen KI-generierten und kopierten Text in saubere, strukturierte, professionelle Dokumente.</strong></p>

<p align="center">
  Eine KI-Anwendung zur Textbereinigung und Dokumentformatierung für Windows, macOS und Linux, bei der der Datenschutz und die Lokalität im Vordergrund stehen.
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
  <a href="#download"><strong>Download für Windows</strong></a> ·
  <a href="#quick-start">Schnellstart</a> ·
  <a href="#contributing">Contribute</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-de.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

In der Desktop-App wechseln Sie über die Seitenleiste zwischen Textbereinigung und Konvertierung, ohne Dokumente oder Ergebnisse zu verlieren. Anzeigesprache und Design folgen standardmäßig dem System; Ihre manuelle Auswahl wird gespeichert. Die Webversion bietet dieselben 12 Sprachen und exportiert UTF-8-TXT, Word-DOCX oder strukturiertes Markdown. Dateien werden im Browser verarbeitet. Word-spezifische Objekte können vereinfacht werden; Formeln bleiben als Text erhalten.

>  [v2.5.5 ? Urspr?nglicher Build](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**Veröffentlicht:** v2.5.5 · **Desktop-Downloads:** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Web-Arbeitsbereich:** [online öffnen](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio hilft dabei, kopierte Seiten, Notizen und KI-gestützte Entwürfe in bearbeitbare Dokumente umzuwandeln, ohne ihre nützliche Struktur zu verflachen. Es bereinigt Präsentationsreste, stellt Überschriften, Listen, Tabellen und unterstützte mathematische Ausdrücke wieder her und exportiert dann polierte DOCX- oder UTF-8 TXT-Dateien.

- **Struktur beibehalten:** Überschriften, Zitate, Listen, Tabellen, Links und Absätze wiederherstellen, anstatt das Dokument als Zeichenstrom zu behandeln.
- **Formeln bearbeitbar halten:** unterstützte LaTeX erkennen, unterstützte Word OMML importieren und native Word OMML-Gleichungen ausgeben.
- **Behalten Sie die native Struktur von DOCX bei:** Öffnen Sie Word-Dokumente über einen kanonischen Baum, behalten Sie zusammengeführte Tabellenzellen bei und bereinigen Sie sie, ohne die Quelle wieder auf Text zu reduzieren.
- **Kontrolle lokal behalten:** grundlegende Bereinigungs-, Vorschau- und Exportarbeiten auf dem Gerät; Die optionale KI-Verfeinerung wird explizit vom Benutzer initiiert.
- **Überprüfung auf dem Laufenden halten:** Überprüfen Sie vor dem Exportieren den Textmodus oder den Vorschaumodus.

### Dokumentkonvertierung in v2.5.0

Die stabile Version v2.5.0 trennt Textbereinigung von strukturtreuer Dokumentkonvertierung. Das Agent-ready-Markdown-Preset erhält Anweisungen, Codeblöcke und Pfade, ohne den Inhalt umzuschreiben oder an einen KI-Dienst zu senden. Der Web-Arbeitsbereich verarbeitet Markdown, TXT und DOCX bis 20 MiB lokal im Browser. [Online öffnen](https://sirizhao.github.io/CleanText-Studio/) oder die [lokale Web-Anleitung](web/README.md) verwenden. Binäre DOC-Dateien, vollständige Bereinigung und unterstütztes OMML bleiben Desktop-Funktionen. Siehe [Konvertierungsmatrix](docs/DOCUMENT_CONVERSION.md).

## ✨ Funktionen

### KI-Textbereinigung für Dokumentenqualität

CleanText Studio ist ein Tool zur Produktivitätssteigerung beim Schreiben und Formatieren von Dokumenten. Es entfernt unnötige Formatierungsreste aus kopiertem und KI-gestütztem Text und behält gleichzeitig die Bedeutung bei. Sein Zweck ist die Qualität von Dokumenten, die Wiederherstellung der Struktur und der Export.

- Entfernen Sie Markdown-Markierungen, Hervorhebungsrückstände, horizontale Linien, kopierte HTML-Fragmente, dekorative Emojis und fragmentierte Anweisungsbeschriftungen.
- Stellen Sie natürliche Absätze mit den Modi „Kompakt“, „Intelligenter Abschnitt“ oder „Alle Zeilenumbrüche beibehalten“ wieder her.
– Wählen Sie aus, wie Anzeigetext, Links und eigenständige URLs beibehalten werden sollen.

### Markdown Bereinigung

Entfernen Sie nur die Präsentation Markdown und behalten Sie dabei den Inhalt bei, den ein Dokument benötigt: Überschriften, Hervorhebungsbedeutung, Links, Code und Tabellen können unabhängig voneinander behandelt werden, anstatt durch eine destruktive globale Ersetzung.

### Absatzverfeinerung

Wählen Sie, ob kurze Quellenumbrüche zu kompakter Prosa werden, an sinnvollen Grenzen getrennt bleiben oder jeden Absatzumbruch für die redaktionelle Überprüfung beibehalten sollen.

## Dokumentstruktur-Wiederherstellungs-Engine

v2.1.0 wandelt die geschützte Ausgabe der Reinigung in eine vom Typ `DocumentTree` um.
Textmodus, Dokumentvorschau, Strukturberichte und DOCX-Export verbrauchen dies
demselben Baum, sodass Tabellen und Formeln nicht von jedem unabhängig voneinander neu erkannt werden
Ausgabepfad.- Überschriften und Hierarchie
- Geordnete und ungeordnete Listen
- Anführungszeichen und Codeblöcke
- Markdown Tabellen und bereinigte Zellen
- Absätze, Links und quellbezogene Inline-Läufe
– Stabile Knoten-IDs, Quellbereiche, Validierungswarnungen und explizite Fallback-Metadaten

Für die native DOCX-Eingabe liest der Quelladapter Absätze, Listen, Hyperlinks,
Tabellen, zusammengeführte Zellen, Formeln und Körperreihenfolge direkt in das Kanonische
Baum. Unbearbeiteter DOCX-Text bleibt während der Bereinigung strukturbewusst; Bearbeiten der
Die Textprojektion macht den Quellbaum ungültig und wechselt zurück zum Normalzustand
Textwiederherstellungspfad. Word OMML wird in die gleiche Formel importiert, die AST verwendet
Vorschau und DOCX-Export, sodass unterstützte Gleichungen im Roundtrip durchlaufen werden können
`Formula AST -> OMML -> Formula AST` ohne als Klartext behandelt zu werden.

Zusammengeführte Tabellen werden durch Zeilenbereiche, Spaltenbereiche, Zusammenführungsanker usw. dargestellt
Fortsetzungszellen sowohl im kanonischen AST als auch in der Vorschau. DOCX `w:gridSpan` und
`w:vMerge` sowie HTML `rowspan` und `colspan` werden diesem freigegebenen Modell zugeordnet und sind
während des Word-Exports wiederhergestellt.

Die komplexe Regressionsvorrichtung enthält 33 Überschriften, 20 Markdown Tabellen, 160
Datenzeilen, 1.221 Tabellenzellen inklusive Überschriften und 39 Formelknoten. Die
Das Paritätsgatter v2.1.0 überprüft dieselben 20 Tabellen, 180 Tabellenzeilen, 1.221 Zellen und
39 bearbeitbare OMML-Gleichungen im generierten DOCX, wobei Null unterstützt wird LaTeX
Rückstand. Nicht unterstützte oder fehlerhafte benutzerdefinierte Ausdrücke können weiterhin überprüft werden
gemeldet; CleanText Studio erhebt keinen Anspruch auf vollständige LaTeX-Abdeckung.

### Überschriften und Listen

Verwenden Sie Konservierungs- oder Naturalisierungsmodi, um eine nützliche Hierarchie beizubehalten, ohne versehentliche Markdown-Markierungen in ein professionelles Dokument zu übernehmen.

### Tabellen und Zitate

Markdown Tabellenzellen erhalten den gleichen Bereinigungsschutz wie normale Prosa, und Zitate/Codeblöcke bleiben eigenständige Blöcke und werden nicht mit dem umgebenden Text zusammengeführt.

v2.1.0 fügt kanonische Unterstützung für zusammengeführte Zellen hinzu. Die Vorschau verwendet echte Zeilen-/Spaltenbereiche.
und DOCX export schreibt horizontale und vertikale Zusammenführungen aus demselben Baum.
Zusammengeführte HTML-Tabellen werden als Eingabe akzeptiert und in das gleiche kanonische Format konvertiert
Darstellung.

### Erweiterte Formelunterstützung

Die Handhabung von Formeln ist bewusst strukturell und nicht eine Sammlung von Anzeigetextersetzungen.

- Erkennen Sie `$...$`, `$$...$$`, `\(...\)`, `\[...]` und begrenzte bloße Formelkandidaten in Prosa, Listen und Tabellenzellen.
– Analysieren Sie eine sichere LaTeX-Teilmenge in einen AST, der von Preview und DOCX-Export gemeinsam genutzt wird.
- Unterstützt Brüche, indizierte Wurzeln, Skripte, Trennzeichen, Akzente, gängige Stile, griechische Symbole, Funktionen, Integrale, Summen, Produkte, Grenzwerte und unterstützte Matrizen.
- Exportieren Sie unterstützte Formeln als bearbeitbare Word OMML statt als sichtbare LaTeX Quelle.
– Importieren Sie unterstützte Word OMML in den Formel-AST, anstatt native Gleichungen durch Textreduzierung zu verlieren.

**Erkennungsgrenzen.**

Formelkandidaten sind vor der normalen Bereinigung geschützt. Der Detektor lehnt offensichtliche URLs, Windows-Pfade, codeähnlichen Text und währungsähnliche Dollarwerte ab, um zu vermeiden, dass normaler Text in Gleichungen umgewandelt wird.

**Formelnormalisierung.**

Abstände und offensichtliche Trennzeichenprobleme können innerhalb des geschützten Formellaufs normalisiert werden. Der Quelltext um eine Inline-Formel bleibt normaler Text und behält seine Zeichensetzung.

**Word OMML.**

Unterstützte Formeln werden zu nativen Office Math-Elementen wie Brüchen, Wurzeln, Skripten, Akzenten, Trennzeichen, Matrizen und n-ären Operatoren. Sie sollen in Word weiterhin bearbeitbar bleiben.

**OMML importieren.**Wenn ein DOCX bereits natives Office Math enthält, behält der Adapter die Formel bei
Grenzen und analysiert unterstützte Strukturen in den gemeinsamen AST. Nicht unterstützt
OMML wird in der Textprojektion sichtbar gehalten, mit einer Warnung markiert und niemals
stillschweigend durch eine Teilgleichung ersetzt.

### Exportieren und überprüfen

| Fähigkeit | Was Sie bekommen |
| --- | --- |
| **DOCX exportieren** | Native Word-Überschriften, Listen, Tabellen und unterstützte bearbeitbare Gleichungen. |
| **TXT exportieren** | Eine saubere UTF-8-Textübergabe ohne umfangreiche Dokumentobjekte. |
| **Markdown Eingabe** | Bereinigen Sie die Markdown/MD-Quelle und bewahren Sie dabei die aussagekräftige Struktur. |
| **Text- und Vorschaumodi** | Überprüfen Sie vor dem Export normalisierten Text oder eine dokumentorientierte Vorschau. |

### DOCX exportieren

Verwenden Sie DOCX, wenn ein Empfänger ein bearbeitbares Dokument mit Überschriften, Listen, nativen Tabellen und unterstützten Gleichungen benötigt. Der Exporteur meldet strukturelle Einschränkungen, anstatt ein erkanntes Objekt stillschweigend zu reduzieren.

### TXT exportieren

Verwenden Sie TXT für eine tragbare UTF-8-Übergabe. Es behält die normalisierte Textsemantik bei, kann jedoch absichtlich keine nativen Word-Tabellen oder OMML-Objekte codieren.

**Vorschau vor der Lieferung.**

Der Vorschaumodus rendert dasselbe Block- und Formelmodell, das beim Export verwendet wird. Es handelt sich um eine Überprüfungsoberfläche, nicht um eine separate Rewrite-Engine.

### Datenschutz zuerst

– Grundlegende Bereinigung, Vorschau und DOCX/TXT-Export werden lokal durchgeführt.
- Text wird nicht hochgeladen, nur weil er eingefügt, bereinigt, in der Vorschau angezeigt oder exportiert wird.
- Die KI-Erweiterung ist optional und verwendet einen von Ihnen gewählten Anbieter, Endpunkt, Modell und API-Schlüssel.
- API-Schlüssel sind niemals in der exportierten Dokumentkonfiguration enthalten.

**Lokale Verarbeitung.**

Für die lokale Bereinigung ist kein Konto erforderlich. Die Anwendung verfügt über keinen gemeinsamen öffentlichen Schlüssel und lädt kein Dokument im Rahmen des normalen Einfügens, der Vorschau, des Bereinigens oder des Exports hoch.

**Benutzereigener KI-Zugriff.**

Bei Verwendung der KI-Verfeinerung erhält der ausgewählte Anbieter nur das Material, das für die vom Benutzer initiierte Anfrage erforderlich ist. Es gelten weiterhin die Bedingungen des Anbieters und die Weitergaberichtlinie Ihrer Organisation.

## Screenshots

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

Alle Screenshots stammen von der echten Qt-Anwendung mit öffentlichen Beispielinhalten. Sie enthalten keinen API-Schlüssel, keinen privaten Pfad, kein Browserfenster und kein generiertes Modell.

<a id="download"></a>

## Herunterladen für Windows, macOS und Linux

CleanText Studio v2.5.5 bietet Pakete für Windows x64, macOS arm64 und Linux x86_64. Downloads, Versionshinweise und SHA256-Prüfsummen finden Sie im [GitHub Release v2.5.5](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

**[Neueste Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| Paket | Am besten für | Notizen |
| --- | --- | --- |
| **Windows Installationsprogramm** | Alltagsgebrauch | Installation pro Benutzer, Startmenüeintrag und Deinstallationsunterstützung. |
| **Portable ZIP** | Ein eigenständiger Ordner | Zuerst extrahieren und dann die ausführbare Datei ausführen; Keine separate Python-Installation. |
| **SHA256SUMS.txt** | Verifizierung herunterladen | Vergleichen Sie Ihr heruntergeladenes Paket vor der Installation. |

> v2.5.5 ist die offizielle stabile Version. Laden Sie das Paket für Ihre Plattform von GitHub Releases herunter und prüfen Sie es mit der enthaltenen SHA256SUMS.txt.

### Installer

Wählen Sie das Installationsprogramm, wenn Sie eine normale Windows-Integration, einen Startmenüeintrag und eine Deinstallation über Windows wünschen.

### Tragbare VersionWählen Sie die tragbare ZIP-Datei, wenn Sie einen eigenständigen Ordner wünschen. Extrahieren Sie es an einen beschreibbaren Speicherort und bewahren Sie die extrahierten Dateien zusammen auf.


Dateinamen der veröffentlichten Veröffentlichungen:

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

### Überprüfen Sie einen Download

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## Schnellstart

1. **Text einfügen oder öffnen.** Kopierten Text, Markdown, TXT oder ein unterstütztes Dokument hinzufügen.
2. **Bereinigungsregeln auswählen.** Wählen Sie eine Voreinstellung aus und passen Sie dann Markdown, Links, Absätze, Überschriften/Listen, Tabellen und Formeloptionen an.
3. **Verarbeiten und überprüfen.** Klicken Sie auf **Bereinigen**, wechseln Sie zwischen Text- und Vorschaumodus und überprüfen Sie das Ergebnis.
4. **Exportieren.** Wählen Sie Word für die wiederhergestellte Dokumentstruktur oder TXT für eine portable normalisierte Textdatei.

### Text importieren

Direkt in das Quellfenster einfügen oder unterstützte Text-/Dokumenteingabe öffnen. Behalten Sie die Originalquelle bei, wenn Sie mit Archiv-, Vertrags- oder Veröffentlichungsmaterial arbeiten.

### Regeln auswählen

Beginnen Sie mit einer Voreinstellung und ändern Sie dann nur die Einstellungen, die für das aktuelle Dokument erforderlich sind. Bei Reinigungsauswahlen handelt es sich eher um stabile Werte als um übersetzte Beschriftungen.

### Überprüfen Sie die Ausgabe

Verwenden Sie den Textmodus, um normalisierten Text zu überprüfen, und den Vorschaumodus, um Überschriften, Listen, Tabellen und Formeln zu überprüfen, bevor Sie einen Export durchführen.

## Ein kurzes Vorher-Nachher-Beispiel

**Eingabe**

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

**Ergebnis**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## Tabellen, Formeln und Word-Export

Markdown Tabellen werden zu strukturierten Tabellenblöcken. Im Vorschaumodus wird eine Tabelle angezeigt, und der DOCX-Export schreibt eine native Word-Tabelle mit einer Kopfzeile und inhaltsbezogenen Breiten.

Bei Formeln schützt CleanText Studio die unterstützte Mathematik, während die umgebende Prosa bereinigt wird. v2.1.0 verbessert insbesondere in Prosa, Listen und Tabellenzellen eingebettete Ausdrücke. Die Opinion-Dynamics-Regression ordnet 172 Quellmathematikknoten 172 Vorschau- und DOCX-Knoten zu, ohne gelöschte, duplizierte, verschobene, Fehlermarkierungs- oder unterstützte Raw-LaTeX-Knoten.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### Tabellenworkflow

Überprüfen Sie Tabellenüberschriften, Zellen und Layout im Vorschaumodus. Das DOCX-Ergebnis ist eine native Tabelle und kein eingefügtes Markdown-Trenngitter.

### Formel-Workflow

Behalten Sie Formeln in ihrem Textkontext bei. Für unterstützte Syntax exportieren Sie Word-Gleichungen als OMML; Lesen Sie bei unbekannten Makros vor der Auslieferung die Fallback-Warnung für die gesamte Formel.

## Optionale KI-Verfeinerung (BYOK)

Die KI-Verfeinerung ist optional. Für die lokale Bereinigung ist kein Konto, keine Netzwerkverbindung oder ein API-Schlüssel erforderlich. Wenn Sie die KI-Verfeinerung bewusst nutzen, geben Sie Ihre eigene Anbieterkonfiguration und den Schlüssel API an. DeepSeek und andere durch die installierte Konfiguration verfügbar gemachte Anbieter werden im AI-Einstellungsdialog angezeigt; Überprüfen Sie die Datenbedingungen des ausgewählten Anbieters, bevor Sie vertrauliches Material senden.

### Anbieterkonfiguration

Anbieter, Endpunkt, Modell, API-Stil und Schlüsselspeicher werden in der Anwendung konfiguriert. Technische IDs bleiben unabhängig von lokalisierten Anzeigebezeichnungen.

### Datenfluss

Die App betreibt keinen Shared Proxy API. Eine Anfrage wird nur an den Anbieterendpunkt weitergeleitet, den Sie konfigurieren, wenn Sie explizit eine KI-Verfeinerung anfordern.

## Lokalisierung und Themen

Die Desktop-Benutzeroberfläche unterstützt vereinfachtes Chinesisch, traditionelles Chinesisch, Englisch, Japanisch, Koreanisch, Spanisch, Französisch, Deutsch, brasilianisches Portugiesisch, Russisch, Arabisch und Hindi. Sprachänderungen erfolgen zur Laufzeit und behalten die Quelle, das Ergebnis, die Auswahl und den Rückgängig-Status bei. Arabisch verwendet das RTL-Layout, während URLs, Code und technische Werte lesbar bleiben.

Helle und dunkle Themen teilen sich ein abgerundetes Komponentensystem. Das Projekt verteilt keine Apple PingFang-Schriftarten weiter.

### Sprachen

Zwölf offizielle UI-Kataloge werden auf Schlüsselvollständigkeit und Laufzeittextkonsistenz überprüft. Community-Rezensionen von Übersetzungen sind willkommen.

### Themen

Die hellen und dunklen Paletten verwenden dieselben Karten-, Fokus-, Kontrollkästchen- und Bildlaufoberflächenregeln, sodass die visuelle Hierarchie konsistent bleibt.

## Systemanforderungen

- Windows / macOS / Linux
- Eine aktuell unterstützte Windows-, macOS- oder Linux-Desktopumgebung
– Keine separate Python-Laufzeit für Release-Pakete
- Internet nur für GitHub-Downloads, externe Links oder eine von Ihnen explizit gestellte KI-Anfrage

Windows SmartScreen kann vor einem neuen nicht signierten Build oder einem Build mit geringer Reputation warnen. Laden Sie es von der Seite „Releases“ des Repositorys herunter, überprüfen Sie die Prüfsumme SHA256 und befolgen Sie die Installationsrichtlinien Ihrer Organisation.

### Offline-Nutzung

Für die lokale Bereinigung, Vorschau oder den DOCX/TXT-Export nach der Installation ist keine Netzwerkverbindung erforderlich.

## Von der Quelle ausführen

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### Entwicklungsumgebung

Verwenden Sie Python 3.12 und die Entwicklungs-Extras. Alle Plattform-Tools des Projekts werden von CI auf echten Windows-, macOS- und Linux-Läufern ausgeführt.

## Testen und erstellen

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

Der Build schreibt tragbare und Installationsartefakte, Prüfsummen, eine SBOM und
Versionshinweise zu `dist/`. Die Build-Ausgabe wird absichtlich nicht festgeschrieben.

### Qualitätstore

Ruff, Mypy, Pytest, Package Coverage Gates, Übersetzungsprüfungen,
Für den Benutzer sichtbare Zeichenfolgenprüfungen, Abhängigkeitsprüfungen, Screenshot-Prüfungen usw
Reinigung des Frostschutzes vor Ort und im CI. Eine Änderung, die sich stabil auswirkt
Die Bereinigungsausgabe muss diese Auswirkungen auf die Kompatibilität erläutern und testen.

## Projektarchitektur

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### Präsentationsebene

Die Desktop-Benutzeroberfläche, das Designsystem und der i18n-Dienst rendern stabile Daten und Nachrichten-IDs. Durch das Wechseln der Sprache oder des Designs sollte die Bereinigung nicht erneut ausgeführt oder der Dokumentstatus geändert werden.

### Kernschicht

Bereinigungsprogramme, Formelanalyse, Tabellenverarbeitung und Exporteure verbrauchen strukturierte Dokumentblöcke. Durch diese Trennung wird verhindert, dass die Arbeit auf der Benutzeroberfläche die Inhaltssemantik stillschweigend ändert.

## Roadmap

### v1.5 – abgeschlossen

- Mehrsprachige Laufzeit-Benutzeroberfläche
- Formelerkennung und Word OMML Export
- Native Word-Tabellen, DOCX-Export und Windows-Verpackung

### Zukünftige Erkundung

- Linux-Unterstützung
- macOS-Unterstützung
- Plugin-System
- Weitere optionale KI-Anbieter

Roadmap-Elemente sind keine Versprechen oder aktuell veröffentlichte Plattformen.

### Gemeinschaftsprioritäten

Besonders nützliche Beiträge sind hochwertige Fehlerberichte, Übersetzungsprüfungen, Dokumentationsverbesserungen und reproduzierbare Exportvorrichtungen.

## Bekannte Einschränkungen

– Unbekannte benutzerdefinierte LaTeX-Makros erfordern möglicherweise einen lesbaren Fallback für die gesamte Formel anstelle nativer Word-Gleichungen.
- Der DOCX-Import behält die unterstützte Struktur, die zusammengeführten Zellen und OMML bei, es können jedoch nicht alle ursprünglichen Word-Layouts, eingebetteten Objekte, Seiteneinstellungen oder Stile beibehalten werden.
– Nicht unterstütztes Word OMML bleibt sichtbar und überprüfbar, wird jedoch nicht stillschweigend in eine erratene Formel umgewandelt.
- TXT kann keine nativen Word-Tabellen oder bearbeitbaren Gleichungen enthalten.
- Markdown, TXT und DOCX werden ineinander konvertiert. Binäre DOC-Eingaben sind nur in der Desktop-App mit lokal installiertem LibreOffice möglich; die Web-Version verarbeitet Markdown, TXT und DOCX bis 20 MiB.
- Das Windows-x64-Paket ist unsigniert. Das macOS-arm64-ZIP ist unsigniert und nicht notarisiert; beim ersten Start kann eine Betriebssystembestätigung erforderlich sein.

## FAQ

**Muss ich online sein?** Nein. Lokale Bereinigung, Vorschau und lokaler Export funktionieren offline. Die Vernetzung ist nur für von Ihnen ausgewählte Aktionen erforderlich, z. B. die KI-Verfeinerung oder das Öffnen externer Links.

### Wird mein Text automatisch hochgeladen?

**Wird mein Dokument hochgeladen?** Nicht für die normale lokale Verarbeitung. Eine Anfrage eines Drittanbieters erfolgt nur, wenn Sie die KI-Verfeinerung explizit bei Ihrem eigenen Anbieter aufrufen.

### Ist ein API-Schlüssel erforderlich?

**Benötige ich einen API-Schlüssel?** Nein. Ein Schlüssel wird nur für die optionale KI-Verfeinerung benötigt.

### Welche Dokumente werden unterstützt?

**Warum wird der Word-Export empfohlen?** DOCX bewahrt die wiederhergestellte Hierarchie, native Tabellen und unterstützte bearbeitbare Gleichungen originalgetreuer als TXT.

### Können Gleichungen bearbeitet werden?

**Können Formeln bearbeitet werden?** Unterstützte Formeln werden als Word OMML Gleichungen exportiert. Überprüfen Sie unbekannte benutzerdefinierte Makros, bevor Sie ein Dokument veröffentlichen.

### Wie wechsle ich die Sprache oder das Thema?

Verwenden Sie die Sprach- und Designsteuerelemente in der Desktop-Benutzeroberfläche. Bei der Laufzeitumschaltung bleiben die aktuellen Dokument- und Bereinigungsoptionen erhalten.

### Wie kann ich beitragen?

**Wie kann ich ein Problem melden?** Verwenden Sie die Problemvorlagen und fügen Sie eine minimale, nicht sensible Probe sowie das erwartete Ergebnis bei.

## Mitwirken

Beiträge sind willkommen: Fehlerberichte, gezielte Korrekturen, Tests, Dokumentation, Übersetzungen und Plattformforschung. Lesen Sie [CONTRIBUTING.md](CONTRIBUTING.md), bevor Sie eine Pull-Anfrage öffnen, und [SECURITY.md](SECURITY.md), bevor Sie eine Schwachstelle melden.

Wenn CleanText Studio Ihnen Zeit spart, hilft ein **Stern** anderen Entwicklern, es zu entdecken, und unterstützt die kontinuierliche Wartung. ⭐

## Präsentations- und Einführungsmaterial

- [Warum CleanText Studio?](docs/showcase.md)
- [GitHub Startkopie](docs/launch/github-launch.md)
- [Open-Source-Launch-Kit](docs/launch/README.md)
- [Übersetzungsglossar](docs/TRANSLATION_GLOSSARY.md)

## Lizenz

CleanText Studio ist unter der [MIT License](LICENSE) verfügbar. Hinweise zu Abhängigkeiten und Schriftarten finden Sie unter [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

> Eine Überprüfung dieser README-Übersetzung durch die Community ist willkommen.
