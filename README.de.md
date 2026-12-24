<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Kopierten Text bereinigen, Markdown in bearbeitbare Word-Dokumente umwandeln und KI-Änderungen lokal prüfen.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI-Status"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Neueste Version"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="MIT-Lizenz"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Web-Arbeitsplatz öffnen</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Desktop-Version herunterladen</strong></a> · <a href="#schnellstart">Schnellstart</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Stabile Version · v3.5.0</strong></a> · <a href="docs/README.md">Anleitungen und Beispiele</a> · <a href="docs/release/v3.5.1.en.md"><strong>Ausblick auf v3.5.1</strong></a></p>

<!-- topic:product -->

Füge eine Chatantwort ein oder öffne eine Markdown-, TXT- oder DOCX-Datei. Vergleiche die Vorschau mit dem Original und prüfe Überschriften, Tabellen und Formeln. Anschließend kannst du das Ergebnis kopieren oder exportieren. Bereinigung und Konvertierung laufen auf deinem Gerät, ohne Konto, API-Schlüssel oder Modell.

![Der Textbereinigungs-Arbeitsbereich in v3.5.0 mit Ausgangstext und strukturierter Dokumentvorschau](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## Auf dieser Seite

[Neu in v3.5.0](#neu-in-v350) · [Eine Tabelle ohne Trennzeile ausprobieren](#eine-tabelle-ohne-trennzeile-ausprobieren) · [Arbeitsbereiche](#arbeitsbereiche) · [Produkt-Rundgang](#produkt-rundgang) · [Desktop vs. Web](#desktop-vs-web) · [Download & Installation](#download--installation) · [Schnellstart](#schnellstart) · [CLI & MCP](#cli--mcp) · [Privatsphäre](#privatsphäre-und-lokaler-betrieb) · [Architektur](#architektur) · [Qualität](#qualität--engineering) · [FAQ](#häufige-fragen) · [Mitwirken](#mitwirken) · [Entwicklung](#für-entwickler)

<!-- topic:whats-new -->

**[Ausblick auf v3.5.1](docs/release/v3.5.1.en.md)** · Messwerte mit Einheiten bleiben beim Word-Export im Satz.

## Neu in v3.5.0

- Der gemeinsame Rust-Parser ergänzt bei geeigneten Tabellen fehlende Trennzeilen und erhält senkrechte Striche in Code und Formeln. Beim Word-Export bleiben verbundene Zellen, Links und Textformatierungen besser erhalten.
- In **AI Writing** kannst du dich auf einen Bereich konzentrieren oder Änderungen nebeneinander prüfen. In **Prompt Studio** beginnst du mit einer Aufgabe und einer Vorlage. Variablen und Prüfwerkzeuge öffnest du bei Bedarf.
- Mit `cts` konvertierst du Dateien im Stapel. Über `cts-mcp` bindest du einen lokalen Client an. Beide nutzen dieselbe Dokumentverarbeitung wie die Desktop-App.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [Änderungsprotokoll](CHANGELOG.md) · [Benutzerhandbuch (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## Eine Tabelle ohne Trennzeile ausprobieren

Öffne [field-notes.md](evaluation/showcase/field-notes.md?plain=1) in der Dateikonvertierung und exportiere die Datei als DOCX. Vergleiche sie mit dem [Word-Beispieldokument](reports/showcase/automation/direct.docx?raw=1). Die Tabelle hat drei Zeilen und drei Spalten. Der Code `a|b` bleibt in einer Zelle. Beide Formeln in der Tabelle und die Summe darunter lassen sich in Word bearbeiten.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## Arbeitsbereiche

### Textbereinigung

Lege fest, wie Markdown-Reste, Emojis, zerrissene Aktionslabels, Einzel-URLs, Absatzumbrüche und Mathematik behandelt werden. Vergleiche Ausgangs- und Ergebnisversion in Text- oder strukturierter Vorschau, dann kopieren oder als TXT, Markdown, DOCX exportieren. `Strg + Enter` startet die Verarbeitung. Die Bereinigung ist deterministisch und benötigt keinen KI-Dienst.

### Dateikonvertierung

Beide Versionen nehmen bis zu 100 Dateien in die Warteschlange auf. Beim Wechsel bleiben die Entwürfe erhalten. Konvertiere zwischen Markdown, TXT und DOCX und prüfe Vorschau und Hinweise. Ältere `.doc`-Dateien benötigen die Desktop-App und eine lokale LibreOffice-Installation. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### AI Writing (KI-Schreibwerkstatt)

- **Werkzeuge:** Korrekturlesen, Glätten, Kürzen, Erweitern, stilistisches Umschreiben, Übersetzen, Sprachkorrekturen und freie Anweisung. Erweiterte Regler setzen Intensität, Publikum, Ziel, Länge und Ausgabestruktur je Werkzeug.
- **Inhaltsschutz:** Überschriften, Listen, Markdown, Tabellen und Namen lassen sich fixieren, damit eine Umschreibung sie nicht plattwalzt.
- **Auswahl zuerst:** Mit *Auswahl verarbeiten* geht nur der markierte Text hinaus; die Anfrage-Vorschau zeigt Anbieter, Modell und Größe vor der Bestätigung.
- **Prüfen statt überschreiben:** Ergebnisse landen im separaten Ergebnisbereich mit Vergleich und Diff-Ansicht; Änderungen einzeln annehmen oder ablehnen, auf den Quelltext anwenden oder exportieren.
- **Zuverlässiger Zustand:** Entwürfe bleiben beim Arbeitsbereichswechsel erhalten; Fokus-Modus und die schlanke gemeinsame Breitenleiste halten lange Sitzungen lesbar.
- **Web vs. Desktop:** Bearbeiten, Ordnen und Exportieren läuft im Browser; Modelleinrichtung und Inferenz sind Desktop-Funktionen.

### Prompt Studio

- **Asset-Bibliothek:** Prompts, Vorlagen, Projekte, Profile, Richtlinien, Tests und Workflows mit Suche, Favoriten, Sortierung, Import und Asset-Pack-Export.
- **Strukturierter Aufbau:** Starte mit einem Ziel, und der Schnellbauer legt Ziel, Ablauf, Anforderungen und Abnahmekriterien als Abschnitte an; 13 Variablentypen füllen die Platzhalter bei der Montage.
- **90 integrierte Vorlagen in 9 Kategorien**

  Programmieragenten (24) · Allgemeine KI (8) · Vertiefte Recherche (10) · Wissenschaftliches Arbeiten (10) · Mehrere Agenten (10) · Bilderstellung (8) · Token- und Kontextoptimierung (7) · Agentenkonfiguration und Fähigkeiten (9) · Eigene Vorlagen (4).

  Damit kannst du etwa Schritte zur Reproduktion eines Fehlers oder Antworten auf ein Gutachten schreiben. Du kannst die Anweisungen in Codex oder Claude Code einfügen. Die Ausführung in diesen Werkzeugen bleibt dir überlassen.
- **Anhänge und Kontext:** Hänge Text oder Dateien an, wähle Zeilenbereiche und Projekt-Kontext, um exakt zu bestimmen, was ins Modell geht.
- **Token-Budget:** Standard 8192, Schätzung während der Montage, Aufschlüsselung pro Abschnitt und gestufte Warnungen über dem Budget.
- **Qualitätstore:** Statische Prüfung mit Findings und Ein-Klick-Fix; Assertions (`contains:`, `json`, `maxLength:`) plus Testeingabe, Temperatur und Modellvergleich für die Montageprüfung.
- **Versionen und Wiederverwendung:** Revisionsprotokoll mit Feld-Diff und Wiederherstellung; Profile, Richtlinien und Workflow-Knoten halten Teamkonventionen fest.
- **Deterministische Montage überall:** Aufbau, Export und Assertions laufen in Web und Desktop; Modellvergleich und Live-Inferenz brauchen den Desktop.

### Einstellungen und Modellverwaltung

- **Darstellung:** System/hell/dunkles Thema, zwölf Oberflächensprachen (Arabisch mit RTL-Layout).
- **KI und Modelle (Desktop):** Lade auf dem Desktop Qwen3.5-2B oder Qwen3.5-4B (GGUF) und die Laufzeitumgebung llama.cpp separat herunter. Die Modelle laufen auf der CPU. Die Einstellungen empfehlen ein Modell für deine Hardware.
- **Anbieter (Desktop):** BYOK-Einrichtung für OpenAI, DeepSeek, Anthropic, Gemini oder OpenAI-kompatible Endpunkte; Schlüssel in den Betriebssystem-Referenzen.
- Die KI-Netzwerkeinstellung regelt Modell- und Laufzeitdownloads sowie Cloud-Anfragen. Die Suche nach Updates lässt sich getrennt einstellen.
- **Speicher:** Sicherung des Arbeitsplatzes exportieren/importieren, Cache leeren.
- **Info und Updates:** Version, Hinweise, Update-Kanal (stable/Beta), manuelle Prüfung.

<!-- topic:showcase -->

## Produkt-Rundgang

Die Bilder zeigen die Webversion auf Englisch. Die Desktop-App nutzt dieselbe Oberfläche.

| AI Writing | Prompt Studio |
| --- | --- |
| ![AI-Writing-Arbeitsbereich mit Korrektur-, Glätt-, Kürz-, Erweiter- und Umschreibwerkzeugen](assets/screenshots/current/v3-ai-writing.png) | ![Aufgabe, Abschnitte und gespeicherte Version in Prompt Studio](assets/screenshots/current/v3-prompt-studio.png) |

| Einen Absatz mit AI Writing prüfen | Textbereinigung, dunkles Thema |
| --- | --- |
| ![Änderungen in AI Writing Wort für Wort prüfen und auswählen](assets/screenshots/current/v3-ai-writing-dark.png) | ![Textbereinigung im dunklen Design](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Weitere Ansichten: Konvertierung, Einstellungen, Mobil, Rechts-nach-links</summary>

![Dateikonvertierung mit Quelldatei und Dokumentvorschau](assets/screenshots/current/v3-conversion.png)

![Einstellungsbereich mit Darstellung und Sprache](assets/screenshots/current/v3-settings.png)

![Hinweis in den Webeinstellungen zur Ausführung von Modellen in der Desktop-App](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![Web-Arbeitsplatz im Handy-Viewport](assets/screenshots/current/v3-mobile.png)

![Arabisch rechts-nach-links-Oberfläche im Handy-Viewport](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## Desktop vs. Web

| Fähigkeit | Desktop | Web |
| --- | --- | --- |
| Textbereinigung mit Regelkontrolle und Vorschau | Ja | Ja |
| Markdown, TXT, DOCX Ein- und Ausgabe | Ja | Ja |
| Klassisches binäres `.doc` | Ja, mit lokalem LibreOffice | Nein |
| Mehrere Dateien | Datei-Warteschlange (100) | Datei-Warteschlange (100) |
| Größenlimit pro Datei | 20 MiB | 20 MiB |
| Word-Tabellen und zusammengeführte Zellen | Native Tabellen und unterstützte Merges | Importierte Strukturen können normalisiert werden |
| Word-Formeln | Unterstützte OMML bleiben im Export editierbar | 3.5 unterstützt eine OMML-Teilmenge, sonst Text mit Hinweis |
| AI Writing: Bearbeiten, Entwürfe, Diff-Prüfung, Export | Ja | Ja |
| AI Writing: Modelläufe | Ja, mit eigenem Modell oder Anbieter | Nein |
| Prompt Studio: Aufbau und deterministische Montage | Ja | Ja |
| Prompt-Tests mit zweitem Modell, Live-Inferenz | Ja | Nein |
| Lokale Modell-Downloads und -Verwaltung | Ja | Nein |
| Cloud-Anbieter (BYOK) einrichten | Ja | Nein |
| Arbeitsplatzdaten | Lokaler App-Speicher, übersteht Neuinstallation (verifiziert) | Browser-Speicher auf diesem Gerät |
| Zwischenablage und native Dateidialoge | Ja | Browser-Berechtigungen gelten |
| Update-Prüfung und Kanäle | GitHub Releases · stable / beta | `version.json` |
| Sprachen und Themen | 12; hell, dunkel, System | 12; hell, dunkel, System |

Der Browser verarbeitet Dateien bis 20 MiB pro Datei lokal. Du kannst Entwürfe bearbeiten, Änderungen vergleichen und Prompts zusammenstellen. Für lokale Modelle oder bestätigte Anfragen an deinen Anbieter brauchst du die Desktop-App.

<!-- topic:download -->

## Download & Installation

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [Neueste Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| Plattform | Asset | Installation |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Setup ausführen; pro Benutzer oder alle Benutzer wählen; über die Windows-Einstellungen deinstallieren |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | DMG öffnen und die App nach „Programme“ ziehen; zum Entfernen in den Papierkorb |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb`; über den Paketmanager entfernen |
| Offline-Web-Archiv | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | Entpacke die ZIP-Datei und stelle die Dateien lokal über HTTP unter `/CleanText-Studio/` bereit. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Windows-Pakete sind nicht signiert. Das macOS-Paket ist nur ad-hoc signiert und nicht notarisiert, das System kann also warnen. Prüfe, dass der Download von der offiziellen Seite stammt, und verifiziere die Prüfsumme; schalte Systemschutz nicht aus. Erlaube der App beim ersten Start nur dann Netzwerkzugriff, wenn du ein Modell laden oder einen Cloud-Anbieter nutzen willst.

Prüfe die Integrität mit der [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) derselben Veröffentlichung. Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

Der Hash bestätigt die Übereinstimmung mit der veröffentlichten Prüfsumme; er ist keine Code-Signatur. Siehe [Release- und Build-Leitfaden](docs/RELEASE.md).

<!-- topic:getting-started -->

## Schnellstart

### Im Browser ausprobieren

1. Öffne den [CleanText Studio Web-Arbeitsplatz](https://sirizhao.github.io/CleanText-Studio/). Kein Konto, kein API-Schlüssel nötig.
2. Wähle in der Seitenleiste **Textbereinigung** oder **Dateikonvertierung**.
3. Füge Text ein oder öffne eine Markdown-, TXT- oder DOCX-Datei bis 20 MiB.
4. Starte **Bereinigen** oder **Dokument konvertieren**, prüfe Vorschau und Diagnosen, kopiere oder lade herunter.

Fettgedruckte Namen sind die deutschen Beschriftungen der Oberfläche; die App kennt zwölf Sprachen.

### Aus einer KI kopierten Text bereinigen

Öffne **Textbereinigung**, füge den Entwurf ein, wähle passende Regeln und starte die Bereinigung. Kontrolliere Überschriften, Listen, URLs und Formeln in der Vorschau, dann kopieren oder exportieren. Behalte das Original, bis der Export geprüft ist.

### Aus Markdown ein bearbeitbares Word-Dokument machen

Füge in **Dateikonvertierung** eine `.md`-Datei hinzu, setze das Ziel auf DOCX, wähle ein Struktur-Preset und konvertiere. Prüfe Zusammenfassung und Warnungen, exportiere und öffne das Ergebnis in Word; Tabellen und Formeln werden in den Diagnosen gemeldet, falls etwas vereinfacht wurde.

### Einen Absatz mit AI Writing prüfen

Sende einen markierten Absatz an AI Writing. Im Browser bearbeitest du eine Kopie des Originals. Auf dem Desktop kannst du zusätzlich ein Modell Korrektur lesen lassen. Wähle in der Differenzansicht aus, welche Änderungen du übernimmst.

### Ein Prompt im Prompt Studio bauen

Beschreibe die Aufgabe, wähle eine Vorlage und erstelle den Prompt. Prüfe den zusammengesetzten Text in der Vorschau und starte die statische Prüfung. Speichere mit `Strg+S` oder `⌘S` eine Version, um sie später zu vergleichen oder wiederherzustellen.

### Agent-Kontext vorbereiten

Nutze das Preset **Für KI-Agenten** (Agent-ready) in der Dateikonvertierung, um nummerierte Schritte neu zu ordnen und dabei Codezäune, Pfade und Anweisungen zu erhalten, und füge das Ergebnis in deinen Coding-Agenten ein. Das Preset ist deterministisch; es ruft keinen Agenten auf und steuert ihn nicht.

### Modell einrichten (Desktop)

Öffne **Einstellungen und Info → KI und Modelle**, um ein lokales Qwen3.5-Modell zu laden (inkl. Hardware-Empfehlung), oder **Anbieter**, um einen eigenen OpenAI-, DeepSeek-, Anthropic-, Gemini- oder OpenAI-kompatiblen Schlüssel hinzuzufügen. Der Netzschalter begrenzt beides.

### CLI & MCP

Installiere das Wheel für deine Plattform in einer virtuellen Python-3.12-Umgebung. Für den lokalen Server brauchst du das Extra `mcp`. Das Desktop-Installationsprogramm fügt die Befehle nicht zum PATH hinzu. Führe das Beispiel im Stammverzeichnis des Repositorys mit einem neuen Ausgabedateinamen aus.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## Für wen sich das lohnt

| Wenn du … | Typische Aufgabe | Nächster Schritt |
| --- | --- | --- |
| neu bei Dokumenttools | Zerrissene Umbrüche aus Copypaste entfernen | Text einfügen, Vorschau prüfen, kontrolliertes Ergebnis kopieren |
| Student:in bist | Mitschriften und Lernmaterial ordnen | Überschriften und Listen erhalten, dann DOCX exportieren |
| forschst | Unterstützte Formeln und Tabellen in Word bringen | Auf dem Desktop konvertieren und Formel-/Tabellen-Diagnosen prüfen |
| im Büro arbeitest | Meetingnotizen und Berichte säubern | TXT, Markdown oder DOCX öffnen, Struktur prüfen, exportieren |
| schreibst oder publizierst | Entwürfe zwischen Formaten migrieren | Dokumentvorschau vergleichen, bevor du teilst |
| mit KI redigierst | Absätze sicher korrigieren oder umschreiben | Diff prüfen und Änderungen selektiv annehmen |
| Prompts baust | Wiederverwendbare Aufgaben-Prompts erstellen | Statische Prüfung und Assertions vor dem Versand |
| Coding-Agenten nutzt | Anweisungen und Projektkontext vorbereiten | Agent-ready-Markdown exportieren, Code und Pfade prüfen |
| Software entwickelst | Spezifikationen und Repos-Notizen ordnen | Überschriften, Links, Listen und Codeblöcke lesbar halten |
| lokale Modelle betreibst | Korrigieren, ohne Texte zu senden | Qwen3.5 nach dem Download von Modell und Laufzeitumgebung offline nutzen |

<!-- topic:conversion -->

## Formatmatrix

Jede unterstützte Quelle konvertiert auf dem genannten Client in die aufgelisteten Ziele. Binäres `.doc` ist ein älteres Word-Format und kein anderer Name für DOCX.

| Quelle | Desktop-Ziele | Web-Ziele | Hinweis |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Für strukturierte Vorschau und Export geparst |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Strukturerkennung hängt von Inhalt und Preset ab |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Browser-Import kann Word-Objekte vereinfachen |
| Binäres `.doc` | Markdown, TXT, DOCX mit lokalem LibreOffice | Nicht unterstützt | Setzt eine eigene lokale LibreOffice-Installation voraus |

Die Desktop-Konvertierung nutzt einen strukturierten Dokumentbaum. Sie kann native Tabellen, unterstützte Merges und erkannte Formeln erhalten; manche Kopf-/Fußzeilen, Textfelder, Kommentare, Felder, Fußnoten, Bilder, komplexe Tabellenlayouts oder nicht unterstützte Formeln überstehen den Rundlauf nicht. Kein Formatpaar garantiert pixelidentische Konvertierung.

<!-- topic:examples -->

## Beispiele in Aktion

Das deterministische Agent-ready-Preset ordnet erkennbare nummerierte Schritte neu, ohne die Bedeutung umzuschreiben:

```text
1. Projektziel
Beschreibe Publikum und Umfang.
2. Randbedingungen
Quelldateien unverändert lassen.
```

```markdown
# Projektziel
Beschreibe Publikum und Umfang.
## Randbedingungen
Quelldateien unverändert lassen.
```

Im Prompt Studio erstellt die Vorlage *Fehler beheben* aus deinen Angaben einen Entwurf mit Ziel, Ablauf, Anforderungen und Abnahmekriterien. Füge den ausgewählten Codeabschnitt hinzu, vergleiche die geschätzte Tokenzahl mit deinem Budget und prüfe den Entwurf mit Regeln wie `contains:Schritte zur Reproduktion`, bevor du ihn versendest.

<!-- topic:privacy -->

## Privatsphäre und lokaler Betrieb

- **Standardmäßig auf deinem Gerät:** Bereinigung, strukturierte Vorschau, Konvertierung, deterministische Prompt-Montage, statische Prüfung und Exporte brauchen kein Konto, keinen Schlüssel, kein Netzwerk.
- **Der Browser behält die Datei im Browser:** Der Web-Worker verarbeitet die gewählte Datei lokal; der Ablauf lädt keine Inhalte hoch. Das Laden der gehosteten Seite kontaktiert weiterhin deren Host.
- Prüfe vor dem Bestätigen einer Cloud-Anfrage Anbieter, Modell und Inhalt. Der Prompt kann ausgewählte Abschnitte deiner Anhänge enthalten.
- **Schlüssel bleiben im System:** API-Schlüssel wandern – wo unterstützt – in den Betriebssystem-Schlüsselbund oder leben nur in der laufenden Sitzung. Sie landen nie in Einstellungs-JSON.
- **Was Cloud-Anbieter speichern**, regeln deren Nutzungsbedingungen und Datenschutzerklärungen; die Suche nach sensiblen Inhalten ist best effort, prüfe Texte vor dem Senden selbst.
- **Lokale Modelle** rechnen auf deinem Rechner; Modellgewichte werden separat geladen, per festgelegtem SHA-256 verifiziert und bleiben unter ihren Apache-2.0-Bedingungen.
- **Daten bleiben lokal:** Desktop-Arbeitsplatzdaten liegen im App-Speicher (Neuinstallations-Festigkeit verifiziert), Web-Daten im Browser-Speicher. Keine Telemetrie, kein CleanText-Studio-Konto.

Weiterlesen: [Datenschutz](docs/PRIVACY.md), [KI-Datenverarbeitung](docs/AI_PRIVACY.md), [API-Konfiguration](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architektur

Das Diagramm und die Testergebnisse beziehen sich auf [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0).

Beide Versionen nutzen React und TypeScript. Tauri 2 kommuniziert über JSON Lines mit der Python-Engine. Im Browser führen Worker den Rust-Tabellenparser als WebAssembly aus. CLI und MCP-Server verwenden die native Bibliothek. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[React-Arbeitsplatzoberfläche<br/>TypeScript + Vite] --> SHELL{Laufzeit-Hülle}
    SHELL -->|Desktop| TAURI[Tauri-2-Rust-Host]
    TAURI -->|JSON Lines| SIDECAR[Python-3.12-Sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|Web| WORKERS[Web Worker<br/>Bereinigung und Konvertierung im Browser]
    SIDECAR --> MODELS[Lokale Modelle via llama.cpp<br/>GGUF mit festem SHA-256]
    SIDECAR --> CLOUD[BYOK-Anbieter<br/>OpenAI · DeepSeek · Anthropic · Gemini · kompatibel]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 React-Oberfläche, TypeScript-Worker, Lokalisierung
web/src-tauri/           Rust/Tauri-2-Desktop-Host
web/src-tauri/python/    JSON-Lines-Brücke zum Python-Sidecar
src/cleantext_studio/    Python-Engine: cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              Deterministische Prompt-Studio-Fälle
```

Das klassische PySide6-Desktop-Programm (`python -m cleantext_studio.main`) ist die v2.x-Anwendung aus Projekthistorie, erhalten für Kern-Regressionstests. Es ist nicht der ausgelieferte v3.5.0-Desktop-Einstieg.

<!-- topic:quality -->

## Qualität & Engineering

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Deterministische Prompt-Studio-Auswertung: 152 von 152 Fällen (`evaluation/intelligence_cases.json`). Sie misst regelhaftes Verhalten, nicht die Ausgabequalität realer Modelle.
- Zwölf Übersetzungskataloge mit 929 Schlüsseln; Konsistenz der Oberflächensprache, Audits sichtbarer Texte, eingefrorene Bereinigungs-Regressionen und Abhängigkeits-Sicherheitsprüfung laufen in der CI.
- Zum Release gehören Installationsberichte für Windows, macOS und Linux, ein Build-Manifest je Plattform, SHA-256-Prüfsummen und eine Softwarestückliste für die Webversion.

<!-- topic:faq -->

## Häufige Fragen

**Brauche ich zwingend ein Modell oder einen API-Schlüssel?**

Nein. Bereinigung, Konvertierung, Vorschau und Export laufen lokal und deterministisch; nur KI-Inferenz braucht ein lokales Modell oder deinen Cloud-Schlüssel.

**Lädt die Web-Version meine Dokumente hoch?**

Der Dokumentinhalt wird nicht hochgeladen – die Verarbeitung geschieht im Browser-Worker. Der Abruf der gehosteten Seite kontaktiert weiterhin GitHub Pages; für vollständig offline nutze die Desktop-Version oder das Web-ZIP.

**Konvertieren Web und Desktop gleich?**

Beide Versionen exportieren unterstützte Formeln als bearbeitbare Word-Objekte. Die Webversion unterstützt einen Teil von OMML und gibt andere Ausdrücke mit einem Hinweis als Text aus. Prüfe komplexe Word-Dokumente in der Desktop-App.

**Warum sieht ein exportiertes Word-Dokument anders aus?**

Word kann Layouts und Objekte enthalten, die Markdown oder der Konverter nicht abbilden. Prüfe Diagnosen und [Formathinweise](docs/DOCUMENT_CONVERSION.md) und öffne den Export in einem DOCX-Editor.

**Warum warnt mein System vor dem Installer?**

Windows-Pakete sind nicht signiert; das macOS-Paket ist ad hoc signiert und nicht notarisiert. Lade von der offiziellen Seite, verifiziere die Prüfsumme und folge den Systemhinweisen, ohne Schutzmechanismen abzuschalten.

**Wie wechsle ich Sprache, Thema und Update-Kanal?**

In **Einstellungen und Info** liegen Thema (System/hell/dunkel) und zwölf Sprachen; Desktop-Update-Prüfungen folgen dem stable- oder Beta-Kanal und verlinken das passende Asset samt Prüfsumme.

<!-- topic:contribute -->

## Mitwirken

Dafür musst du keinen Code schreiben. Probiere einen Ablauf, teile einen echten Anwendungsfall, melde ein reproduzierbares Problem oder weise auf eine unnatürliche Übersetzung hin – Dokumentation und Lokalisierung sind ebenfalls Beiträge.

1. Prüfe bestehende [Issues](https://github.com/SiriZhao/CleanText-Studio/issues) und Pull Requests; bespriche größere Änderungen vor dem Start.
2. Füge für Fehlermeldungen App-Version, Betriebssystem, Reproduktionsschritte sowie erwartetes und tatsächliches Ergebnis im [Bug-Report-Formular](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml) bei.
3. Übersetzungsverbesserungen folgen dem [Übersetzungsleitfaden](docs/TRANSLATION_GUIDE.md) und dem [Glossar](docs/TRANSLATION_GLOSSARY.md); Produktnamen, Formate, Befehle und URLs bleiben unverändert.
4. Hinweise zu Korrekturen an Dokumentation, Übersetzungen und Beispielen findest du im [Leitfaden für Beiträge](CONTRIBUTING.md).

Hänge keine privaten Dokumente, API-Schlüssel, persönlichen Daten oder ungeschwärzte Protokolle an öffentliche Issues. Melde Sicherheitslücken privat über [SECURITY.md](SECURITY.md). Ein [GitHub-Stern](https://github.com/SiriZhao/CleanText-Studio) hilft anderen, das Projekt zu finden.

<!-- topic:developer -->

## Für Entwickler

> Führe die folgenden Befehle im [Quellcode von v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0) aus. Dieser Branch enthält Downloads, Anleitungen und Beispiele. Die Entwicklung läuft in einem separaten Repository weiter. Die Rechte aus der MIT-Lizenz bleiben bestehen. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

Die ausgelieferte Desktop-App ist Tauri 2 (Rust) mit der React/TypeScript-Oberfläche und einem Python-3.12-Sidecar über JSON Lines. Node.js 24.14.0 und Rust stable sind in der CI festgelegt.

Web-Entwicklung, aus `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite-Dev-Server, Web-Modus
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desktop-Entwicklung, zuerst im Repository-Stamm, dann in `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # nativer Build für dein Betriebssystem
npm run tauri:dev                    # Desktop-App starten
npm run tauri:build                  # Installer verpacken
```

Windows-Desktop-Builds brauchen WebView2 und MSVC; für den Installer ist Inno Setup nötig. Kernprüfungen sind `ruff check .`, `mypy src` und `python -m pytest`; die CI ergänzt Lokalisierungs-, Frozen-Cleanup-, Konvertierungsregressions-, Abhängigkeits-Sicherheits- und Plattform-Packaging-Gates. Die klassische PySide6-App (`python -m cleantext_studio.main`) bleibt für Kern-Regressionen verfügbar, nicht als v3.5.0-Produkteinstieg.

<!-- topic:limitations -->

## Bekannte Grenzen

- Strukturgetreue Konvertierung garantiert keinen verlustfreien oder pixelidentischen Rundlauf; prüfe Diagnosen und öffne wichtige Exporte in der Zielanwendung.
- Desktop-`.doc`-Konvertierung erfordert eine lokale LibreOffice-Installation.
- Nur unterstützte Formeln werden zu editierbaren Word-Formeln; fehlerhafte oder nicht unterstützte Ausdrücke brauchen Nachschau.
- Cloud-Anfragen hängen von Verfügbarkeit, Bedingungen und Kosten deines Anbieters ab.
- Windows-Pakete sind nicht signiert; das macOS-Paket ist ad hoc signiert und nicht notarisiert.
- Die deterministische Prompt-Studio-Auswertung misst Regelverhalten, nicht reale Modellausgabe.

<!-- topic:license -->

## Projektinformationen

CleanText Studio erscheint unter der [MIT-Lizenz](LICENSE). Projektgeschichte im [Changelog](CHANGELOG.md), Schwachstellenmeldungen über die [Sicherheitsrichtlinie](SECURITY.md), Drittanbieter-Zuschriften in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) und [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), veröffentlichte Build auf [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Modellgewichte sind Apache-2.0-lizenziert und werden separat geladen. Maintainer: SiriZhao. Fokussierte Fehlermeldungen, Dokumentations- und Übersetzungsbeiträge sind willkommen.
