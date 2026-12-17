<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Ein lokaler, quelloffener Arbeitsplatz für Texte, Dokumente, KI-Schreibarbeit und Prompt-Engineering.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI-Status"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Neueste Version"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="MIT-Lizenz"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Web-Arbeitsplatz öffnen</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Desktop-Version herunterladen</a> · <a href="docs/USER_GUIDE.md">Benutzerhandbuch</a></p>

<!-- release:begin -->
**CleanText Studio v3.1.0-rc.1 Kandidat**

Tabellen ohne Trennzeile wiederherstellen und unterstützte Formeln in Word bearbeiten. Der Quellcode enthält einen gemeinsamen Rust/WASM-Scanner, eine CLI und einen lokalen MCP-Server. Die Downloads gelten für v3.0.0.

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md)

**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [Neueste Version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![Der Textbereinigungs-Arbeitsbereich in v3.0.0 mit Ausgangstext und strukturierter Dokumentvorschau](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio verwandelt eingefügten Text und Arbeitsdokumente in sauberes, strukturiertes Markdown, TXT und Word – und arbeitet dort weiter, wo ein reiner Bereiniger aufhört. Fünf verbundene Arbeitsbereiche laufen auf deinem Gerät: **Textbereinigung** mit Regelkontrolle und Seiten-an-Seiten-Vergleich, **Dateikonvertierung**, die Word-Tabellen und Formeln erhält, **AI Writing (KI-Schreibwerkstatt)** mit Korrektur, Glättung, Umschreibung und Diff-Prüfung, **Prompt Studio** zum Aufbau, Testen und Versionieren strukturierter Prompts sowie **Einstellungen und Info** für Modelle, Anbieter, Sprachen, Themen, Speicher und Updates.

Cloud-Anfragen entstehen nur, wenn du selbst einen Anbieter einrichtest und jede Anfrage bestätigst. Die Kernabläufe brauchen kein Konto, keinen API-Schlüssel und kein Modell-Download.

[**IM BROWSER AUSPROBIEREN**](https://sirizhao.github.io/CleanText-Studio/) · [**DESKTOP-APP LADEN**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Benutzerhandbuch lesen](docs/USER_GUIDE.md)

Wenn CleanText Studio dir hilft, [gib dem Projekt einen Stern](https://github.com/SiriZhao/CleanText-Studio), damit andere es finden.

<!-- topic:toc -->

## Auf dieser Seite

[Neu in v3.0.0](#neu-in-v300) · [Arbeitsbereiche](#arbeitsbereiche) · [Produkt-Rundgang](#produkt-rundgang) · [Desktop vs. Web](#desktop-vs-web) · [Download & Installation](#download--installation) · [Schnellstart](#schnellstart) · [Privatsphäre](#privatsphäre-und-lokaler-betrieb) · [Architektur](#architektur) · [Qualität](#qualität--engineering) · [FAQ](#häufige-fragen) · [Mitwirken](#mitwirken) · [Entwicklung](#für-entwickler)

<!-- topic:whats-new -->

## Neu in v3.0.0

v3.0.0 baut das KI-Schreib- und Prompt-Engineering-Produkt auf dem in 2.5.5 eingeführten Arbeitsplatzgerüst auf. Verifizierte Erweiterungen:

- **AI Writing (KI-Schreibwerkstatt)** — Korrekturlesen, Glätten, Kürzen, Erweitern, stilistisches Umschreiben, Übersetzen und eigene Anweisungen mit Werkzeug-Reglern, Inhaltsschutz, Verarbeitung nur von Auswahlbereichen und Diff-Prüfung, bevor Änderungen in deinen Text gelangen.
- **Prompt Studio** — ein strukturierter Prompt-Arbeitsbereich: 90 Vorlagen in neun Kategorien, Abschnitte und Variablen, Anhänge mit ausgewählten Bereichen, Token-Budget, statische Prüfung, Assertions, Vergleich mit einem zweiten Modell, Revisionen sowie Import/Export von Assets.
- **Lokale Modellverwaltung** — hardware-aware Empfehlungen, Download von Qwen3.5-2B und Qwen3.5-4B als GGUF mit festen SHA-256-Prüfungen, Fortschritt und Abbruch, wählbarer Speicherordner und Inferenz über die mitgelieferte llama.cpp-Laufzeit.
- **Cloud-Anbieter, BYOK** — OpenAI, DeepSeek, Anthropic, Gemini und jeder OpenAI-kompatible Endpunkt. Schlüssel liegen im Betriebssystem-Schlüsselbund oder nur in der laufenden Sitzung, niemals in Einstellungsdateien.
- **Ein Schalter für alle Netzwerkvorgänge** — wer die Netzwerkoption abschaltet, stoppt Modell-Downloads und sämtliche Cloud-Anfragen.
- **Update-Kanäle** — stable und Beta prüfen gegen GitHub Releases mit passendem Plattform-Asset und Prüfsumme.
- **Ein leichteres Arbeitsplatzgerüst** — die gemeinsame schlanke Breitenleiste über allen teilbaren Bereichen, erhaltene Entwürfe beim Wechsel und eine Neuinstallation überstehende Prompt-Studio-Daten (im Windows-Akzeptanznachweis verifiziert).
- **Veröffentlichung für drei Plattformen** — Windows-x64-Setup, macOS-arm64-DMG und Linux-x86_64-DEB plus Offline-Web-ZIP, jedes Paket mit Build-Manifest und von nativen Installation-/Start-/Upgrade-/Deinstallations-Tests in der CI abgedeckt.

<!-- topic:why -->

## Warum so aufgebaut

Text aus Browser, Chat oder KI-Werkzeug kommt mit zerrissenen Zeilenumbrüchen, fremden Markdown-Resten und uneinheitlichen Listen. In Word ist eine Überschrift, eine Tabellenzelle oder eine Formel mehr als eine Zeichenkette, und einfache Suche/Ersetzen kann nutzenbringende Struktur nicht zuverlässig von Formatierungsrauschen trennen. CleanText Studio modelliert deshalb das Dokument: Überschriften, Listen, Tabellen, Links, Code und unterstützte Formeln bleiben in der Vorschau sichtbar, überleben Konvertierungen, soweit das Format es zulässt, und werden beim Export zu nativen Word-Tabellen und editierbaren OMML-Formeln.

Dieselbe strukturierte Sicht trägt die KI-Arbeit: Schreib-Anfragen zeigen, was gesendet wird, und liefern Ergebnisse als prüfbare Diffs. Prompts werden aus Abschnitten, Variablen und ausgewähltem Kontext mit sichtbarigem Token-Budget zusammengesetzt. Nichts verlässt das Gerät, solange du keinen Anbieter einrichtest und die Anfrage bestätigst.

<!-- topic:features -->

## Arbeitsbereiche

### Textbereinigung

Lege fest, wie Markdown-Reste, Emojis, zerrissene Aktionslabels, Einzel-URLs, Absatzumbrüche und Mathematik behandelt werden. Vergleiche Ausgangs- und Ergebnisversion in Text- oder strukturierter Vorschau, dann kopieren oder als TXT, Markdown, DOCX exportieren. `Strg + Enter` startet die Verarbeitung. Die Bereinigung ist deterministisch und benötigt keinen KI-Dienst.

### Dateikonvertierung

Markdown, TXT und DOCX konvertieren in beide Richtungen – auf beiden Clients. Der Desktop ergänzt die Datei-Warteschlange, das klassische binäre `.doc` über eine lokale LibreOffice-Brücke, native Word-Tabellen mit unterstützten zusammengeführten Zellen sowie erkannte LaTeX-ähnliche oder OMML-Formeln als editierbare Word-Formeln im Export. Diagnosen markieren Inhalte, die Nacharbeit brauchen; Konvertierung verspricht niemals pixelidentische Layouts. Details im [Konvertierungshandbuch](docs/DOCUMENT_CONVERSION.md).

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
- **90 Vorlagen in neun Kategorien:** Codierung (Feature umsetzen, Fehler beheben, Architektur, Refactoring, Tests, Code-Review), Forschung (Literaturübersicht, Thesenpapier, Begutachtungsantwort, Methodenprüfung), Multi-Agenten-Delegation, Codex- und Claude-Code-artige Entwicklungsaufgaben, Bildgenerierung, Token-Optimierung, allgemeine Assistenten und eigene Vorlagen. Die Vorlagen bereiten Anweisungen für externe Coding-Agenten auf; die App ruft keinen Agenten auf, steuert ihn nicht und ist offiziell mit Codex, Claude Code oder anderen Agenten nicht integriert.
- **Anhänge und Kontext:** Hänge Text oder Dateien an, wähle Zeilenbereiche und Projekt-Kontext, um exakt zu bestimmen, was ins Modell geht.
- **Token-Budget:** Standard 8192, Schätzung während der Montage, Aufschlüsselung pro Abschnitt und gestufte Warnungen über dem Budget.
- **Qualitätstore:** Statische Prüfung mit Findings und Ein-Klick-Fix; Assertions (`contains:`, `json`, `maxLength:`) plus Testeingabe, Temperatur und Modellvergleich für die Montageprüfung.
- **Versionen und Wiederverwendung:** Revisionsprotokoll mit Feld-Diff und Wiederherstellung; Profile, Richtlinien und Workflow-Knoten halten Teamkonventionen fest.
- **Deterministische Montage überall:** Aufbau, Export und Assertions laufen in Web und Desktop; Modellvergleich und Live-Inferenz brauchen den Desktop.

### Einstellungen und Modellverwaltung

- **Darstellung:** System/hell/dunkles Thema, zwölf Oberflächensprachen (Arabisch mit RTL-Layout).
- **KI und Modelle (Desktop):** Katalog und Download lokaler Modelle, Abbruch und Fortschritt, Speicherordner, Standardmodell; Inferenz über die mitgelieferte llama.cpp-Laufzeit.
- **Anbieter (Desktop):** BYOK-Einrichtung für OpenAI, DeepSeek, Anthropic, Gemini oder OpenAI-kompatible Endpunkte; Schlüssel in den Betriebssystem-Referenzen.
- **Datenschutz:** Netzwerk-Hauptschalter und Hinweise zu Datengrenzen.
- **Speicher:** Sicherung des Arbeitsplatzes exportieren/importieren, Cache leeren.
- **Info und Updates:** Version, Hinweise, Update-Kanal (stable/Beta), manuelle Prüfung.

<!-- topic:showcase -->

## Produkt-Rundgang

Aufnahmen aus dem ausgelieferten v3.0.0-Arbeitsplatz (Web-Build; die Desktop-App nutzt dieselbe Oberfläche).

| AI Writing | Prompt Studio |
| --- | --- |
| ![AI-Writing-Arbeitsbereich mit Korrektur-, Glätt-, Kürz-, Erweiter- und Umschreibwerkzeugen](assets/screenshots/current/v3-ai-writing.png) | ![Prompt-Studio-Asset-Bibliothek mit strukturierten Abschnitten, Token-Budget und Temperatur](assets/screenshots/current/v3-prompt-studio.png) |

| Modellverwaltung | Textbereinigung, dunkles Thema |
| --- | --- |
| ![Modellverwaltung mit lokalem Modell-Download und Anbieter-Einstellungen](assets/screenshots/current/v3-model-settings.png) | ![Textbereinigung im dunklen Design](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Weitere Ansichten: Konvertierung, Einstellungen, Mobil, Rechts-nach-links</summary>

![Dateikonvertierung mit Quelldatei und Dokumentvorschau](assets/screenshots/current/v3-conversion.png)

![Einstellungsbereich mit Darstellung und Sprache](assets/screenshots/current/v3-settings.png)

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
| Mehrere Dateien | Datei-Warteschlange | Eine Datei nach der anderen |
| Größenlimit pro Datei | Abhängig von den Systemressourcen | 20 MiB |
| Word-Tabellen und zusammengeführte Zellen | Native Tabellen und unterstützte Merges | Importierte Strukturen können normalisiert werden |
| Word-Formeln | Unterstützte OMML bleiben im Export editierbar | 3.1 RC unterstützt eine OMML-Teilmenge, sonst Text mit Hinweis |
| AI Writing: Bearbeiten, Entwürfe, Diff-Prüfung, Export | Ja | Ja |
| AI Writing: Modelläufe | Ja, mit eigenem Modell oder Anbieter | Nein |
| Prompt Studio: Aufbau und deterministische Montage | Ja | Ja |
| Prompt-Tests mit zweitem Modell, Live-Inferenz | Ja | Nein |
| Lokale Modell-Downloads und -Verwaltung | Ja | Nein |
| Cloud-Anbieter (BYOK) einrichten | Ja | Nein |
| Arbeitsplatzdaten | Lokaler App-Speicher, übersteht Neuinstallation (verifiziert) | Browser-Speicher auf diesem Gerät |
| Zwischenablage und native Dateidialoge | Ja | Browser-Berechtigungen gelten |
| Update-Prüfung und Kanäle | Ja | Vom Maintainer bereitgestellt |
| Sprachen und Themen | 12; hell, dunkel, System | 12; hell, dunkel, System |

Der Web-Client ist eine statische App: Sein Worker verarbeitet die gewählte Datei im Browser, und der Bereinigungs- und Konvertierungsablauf lädt keine Inhalte hoch. Das Laden der gehosteten Seite kontaktiert weiterhin deren Host,Offline-Betrieb ist nicht garantiert. Nimm Web für die schnelle Einzeldatei, Desktop für Warteschlangen, klassisches `.doc`, höhere Word-Treue, Modelle und Inferenz.

<!-- topic:download -->

## Download & Installation

Die [v3.0.0-Veröffentlichung](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) liefert nur Standard-Installer aus:

| Plattform | Asset | Installation |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` | Setup ausführen; pro Benutzer oder alle Benutzer wählen; über die Windows-Einstellungen deinstallieren |
| macOS Apple Silicon (arm64) | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` | DMG öffnen und die App nach „Programme“ ziehen; zum Entfernen in den Papierkorb |
| Linux x86_64 (Ubuntu 24.04) | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.0.0-Linux-x86_64.deb`; über den Paketmanager entfernen |
| Offline-Web-Archiv | `CleanText-Studio-v3.0.0-Web.zip` | Entpacken und die statischen Dateien lokal ausliefern |

Ab v3.0.0 enthält der Desktop-Vertrieb keine Portable-ZIP-, macOS-ZIP- oder Linux-tar.gz-Pakete mehr; ältere Build stehen in der [Release-Geschichte](https://github.com/SiriZhao/CleanText-Studio/releases). Jedes Paket trägt ein `BUILD_MANIFEST.json` mit exaktem Quell-Commit und Tag.

Windows-Pakete sind nicht signiert. Das macOS-Paket ist nur ad-hoc signiert und nicht notifiziert, das System kann also warnen. Prüfe, dass der Download von der offiziellen Seite stammt, und verifiziere die Prüfsumme; schalte Systemschutz nicht aus. Erlaube der App beim ersten Start nur dann Netzwerkzugriff, wenn du ein Modell laden oder einen Cloud-Anbieter nutzen willst.

Prüfe die Integrität mit der `SHA256SUMS.txt` derselben Veröffentlichung. Windows PowerShell:

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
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

### Mit AI Writing korrigieren

Markiere Text in **AI Writing (KI-Schreibwerkstatt)**, aktiviere *Auswahl verarbeiten*, wähle **Korrekturlesen** und starte **Generieren**. Mit eingerichtetem Modell zeigt die Desktop-Version vorher, was gesendet wird; bestätige, prüfe das Ergebnis im Diff und übernimm nur Angenommenes.

### Ein Prompt im Prompt Studio bauen

Wähle eine Vorlage (zum Beispiel *Fehler beheben* unter Codierung), fülle Ziel und Variablen, hänge den relevanten Codebereich an, vergleiche die Token-Schätzung mit dem Budget, starte die statische Prüfung und exportiere den montierten Prompt. Speichere Versionen, während der Prompt wächst.

### Agent-Kontext vorbereiten

Nutze das Preset **Für KI-Agenten** (Agent-ready) in der Dateikonvertierung, um nummerierte Schritte neu zu ordnen und dabei Codezäune, Pfade und Anweisungen zu erhalten, und füge das Ergebnis in deinen Coding-Agenten ein. Das Preset ist deterministisch; es ruft keinen Agenten auf und steuert ihn nicht.

### Modell einrichten (Desktop)

Öffne **Einstellungen und Info → KI und Modelle**, um ein lokales Qwen3.5-Modell zu laden (inkl. Hardware-Empfehlung), oder **Anbieter**, um einen eigenen OpenAI-, DeepSeek-, Anthropic-, Gemini- oder OpenAI-kompatiblen Schlüssel hinzuzufügen. Der Netzschalter begrenzt beides.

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
| lokale Modelle betreibst | Korrigieren, ohne Texte zu senden | Qwen3.5 auf dem Desktop laden und den Netzschalter aus lassen |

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

Eine einfache Aktionsliste bleibt Liste. Für eine unterstützte Formel wie `$x^2 + y^2 = z^2$` kann der Desktop-DOCX-Pfad eine editierbare Word-Formel exportieren; Web stellt Formeln als Text dar.

Im Prompt Studio montiert die Vorlage *Fehler beheben* Ziel, Ablauf, Anforderungen und Abnahmekriterien aus deinen Variablen, hängt den gewählten Codebereich an, meldet die Token-Schätzung gegen das Budget und läuft Assertions wie `contains:Schritte zur Reproduktion`, bevor du Versand gibst.

<!-- topic:privacy -->

## Privatsphäre und lokaler Betrieb

- **Standardmäßig auf deinem Gerät:** Bereinigung, strukturierte Vorschau, Konvertierung, deterministische Prompt-Montage, statische Prüfung und Exporte brauchen kein Konto, keinen Schlüssel, kein Netzwerk.
- **Der Browser behält die Datei im Browser:** Der Web-Worker verarbeitet die gewählte Datei lokal; der Ablauf lädt keine Inhalte hoch. Das Laden der gehosteten Seite kontaktiert weiterhin deren Host.
- **Netz ist optional und explizit:** Der Desktop-Netzschalter begrenzt Modell-Downloads und jede Cloud-Anfrage. Eine Anbieter-Anfrage zeigt ausgewählten Text, Anbieter, Modell und Größe und sendet erst nach deiner Bestätigung.
- **Schlüssel bleiben im System:** API-Schlüssel wandern – wo unterstützt – in den Betriebssystem-Schlüsselbund oder leben nur in der laufenden Sitzung. Sie landen nie in Einstellungs-JSON.
- **Was Cloud-Anbieter speichern**, regeln deren Nutzungsbedingungen und Datenschutzerklärungen; die Suche nach sensiblen Inhalten ist best effort, prüfe Texte vor dem Senden selbst.
- **Lokale Modelle** rechnen auf deinem Rechner; Modellgewichte werden separat geladen, per festgelegtem SHA-256 verifiziert und bleiben unter ihren Apache-2.0-Bedingungen.
- **Daten bleiben lokal:** Desktop-Arbeitsplatzdaten liegen im App-Speicher (Neuinstallations-Festigkeit verifiziert), Web-Daten im Browser-Speicher. Keine Telemetrie, kein CleanText-Studio-Konto.

Weiterlesen: [Datenschutz](docs/PRIVACY.md), [KI-Datenverarbeitung](docs/AI_PRIVACY.md), [API-Konfiguration](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architektur

Eine React-Oberfläche läuft in beiden Hüllen. Die Desktop-App bettet sie in Tauri 2 und erreicht die Python-Engine über einen Rust-Host und ein JSON-Lines-Sidecar. Der Web-Client führt Bereinigung und unterstützte Konvertierung in TypeScript-Workern aus.

```mermaid
flowchart LR
    UI[React-Arbeitsplatzoberfläche<br/>TypeScript + Vite] --> SHELL{Laufzeit-Hülle}
    SHELL -->|Desktop| TAURI[Tauri-2-Rust-Host]
    TAURI -->|JSON Lines| SIDECAR[Python-3.12-Sidecar<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|Web| WORKERS[Web Worker<br/>Bereinigung und Konvertierung im Browser]
    SIDECAR --> MODELS[Lokale Modelle via llama.cpp<br/>GGUF mit festem SHA-256]
    SIDECAR --> CLOUD[BYOK-Anbieter<br/>OpenAI · DeepSeek · Anthropic · Gemini · kompatibel]
```

```text
web/src/                 React-Oberfläche, TypeScript-Worker, Lokalisierung
web/src-tauri/           Rust/Tauri-2-Desktop-Host
web/src-tauri/python/    JSON-Lines-Brücke zum Python-Sidecar
src/cleantext_studio/    Python-Engine: cleaners, document, math, intelligence, llm
evaluation/              Deterministische Prompt-Studio-Fälle
```

Das klassische PySide6-Desktop-Programm (`python -m cleantext_studio.main`) ist die v2.x-Anwendung aus Projekthistorie, erhalten für Kern-Regressionstests. Es ist nicht der ausgelieferte v3.0.0-Desktop-Einstieg.

<!-- topic:quality -->

## Qualität & Engineering

Die folgenden Zahlen belegen die v3.0.0-Veröffentlichungspipeline:

- Die Python-Suite besteht mit 91,5 % Abdeckung der geprüften Engine-Module (Pflegegrenze 90 %); 55 Vitest-Fälle; Playwright-End-to-End über Chromium, Firefox und WebKit inklusive Handy-Viewports.
- Deterministische Prompt-Studio-Auswertung: 152 von 152 Fällen (`evaluation/intelligence_cases.json`). Sie misst regelhaftes Verhalten, nicht die Ausgabequalität realer Modelle.
- Zwölf Übersetzungskataloge mit 897 Schlüsseln; Konsistenz der Oberflächensprache, Audits sichtbarer Texte, eingefrorene Bereinigungs-Regressionen und Abhängigkeits-Sicherheitsprüfung laufen in der CI.
- Veröffentlichungsgrenzen: native Installations-Abnahme auf drei Plattformen (Installieren, Starten, Upgrade, Deinstallation), Release-Manifest, SHA256SUMS, SBOM und Build-Herkunft.

<!-- topic:faq -->

## Häufige Fragen

**Brauche ich zwingend ein Modell oder einen API-Schlüssel?**

Nein. Bereinigung, Konvertierung, Vorschau und Export laufen lokal und deterministisch; nur KI-Inferenz braucht ein lokales Modell oder deinen Cloud-Schlüssel.

**Lädt die Web-Version meine Dokumente hoch?**

Der Dokumentinhalt wird nicht hochgeladen – die Verarbeitung geschieht im Browser-Worker. Der Abruf der gehosteten Seite kontaktiert weiterhin GitHub Pages; für vollständig offline nutze die Desktop-Version oder das Web-ZIP.

**Konvertieren Web und Desktop gleich?**

Beide parsen strukturiert, mit unterschiedlicher Treue. Desktop erhält unterstützte Struktur und exportiert erkannte Formeln als editierbare Word-Formeln; Web vereinfacht Word-Objekte und gibt Formeln als Text. Binäres `.doc` braucht Desktop plus lokales LibreOffice.

**Warum sieht ein exportiertes Word-Dokument anders aus?**

Word kann Layouts und Objekte enthalten, die Markdown oder der Konverter nicht abbilden. Prüfe Diagnosen und [Formathinweise](docs/DOCUMENT_CONVERSION.md) und öffne den Export in einem DOCX-Editor.

**Warum warnt mein System vor dem Installer?**

Windows-Pakete sind nicht signiert; das macOS-Paket ist ad hoc signiert und nicht notifiziert. Lade von der offiziellen Seite, verifiziere die Prüfsumme und folge den Systemhinweisen, ohne Schutzmechanismen abzuschalten.

**Wie wechsle ich Sprache, Thema und Update-Kanal?**

In **Einstellungen und Info** liegen Thema (System/hell/dunkel) und zwölf Sprachen; Desktop-Update-Prüfungen folgen dem stable- oder Beta-Kanal und verlinken das passende Asset samt Prüfsumme.

<!-- topic:contribute -->

## Mitwirken

Dafür musst du keinen Code schreiben. Probiere einen Ablauf, teile einen echten Anwendungsfall, melde ein reproduzierbares Problem oder weise auf eine unnatürliche Übersetzung hin – Dokumentation und Lokalisierung sind ebenfalls Beiträge.

1. Prüfe bestehende [Issues](https://github.com/SiriZhao/CleanText-Studio/issues) und Pull Requests; bespriche größere Änderungen vor dem Start.
2. Füge für Fehlermeldungen App-Version, Betriebssystem, Reproduktionsschritte sowie erwartetes und tatsächliches Ergebnis im [Bug-Report-Formular](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml) bei.
3. Übersetzungsverbesserungen folgen dem [Übersetzungsleitfaden](docs/TRANSLATION_GUIDE.md) und dem [Glossar](docs/TRANSLATION_GLOSSARY.md); Produktnamen, Formate, Befehle und URLs bleiben unverändert.
4. Entwickler können forken, Branches anlegen, Tests ergänzen und einen Pull Request öffnen; lies [CONTRIBUTING.md](CONTRIBUTING.md) und den [Entwicklerleitfaden](docs/DEVELOPMENT.md).

Hänge keine privaten Dokumente, API-Schlüssel, persönlichen Daten oder ungeschwärzte Protokolle an öffentliche Issues. Melde Sicherheitslücken privat über [SECURITY.md](SECURITY.md). Ein [GitHub-Stern](https://github.com/SiriZhao/CleanText-Studio) hilft anderen, das Projekt zu finden.

<!-- topic:developer -->

## Für Entwickler

Die ausgelieferte Desktop-App ist Tauri 2 (Rust) mit der React/TypeScript-Oberfläche und einem Python-3.12-Sidecar über JSON Lines. Node.js 24.14.0 und Rust stable sind in der CI festgelegt.

Web-Entwicklung, aus `web/`:

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # Vite-Dev-Server, Web-Modus
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Desktop-Entwicklung, zuerst im Repository-Stamm, dann in `web/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # nativer Build für dein Betriebssystem
npm run tauri:dev                    # Desktop-App starten
npm run tauri:build                  # Installer verpacken
```

Windows-Desktop-Builds brauchen WebView2 und MSVC; für den Installer ist Inno Setup nötig. Kernprüfungen sind `ruff check .`, `mypy src` und `python -m pytest`; die CI ergänzt Lokalisierungs-, Frozen-Cleanup-, Konvertierungsregressions-, Abhängigkeits-Sicherheits- und Plattform-Packaging-Gates. Die klassische PySide6-App (`python -m cleantext_studio.main`) bleibt für Kern-Regressionen verfügbar, nicht als v3.0.0-Produkteinstieg.

<!-- topic:limitations -->

## Bekannte Grenzen

- Strukturgetreue Konvertierung garantiert keinen verlustfreien oder pixelidentischen Rundlauf; prüfe Diagnosen und öffne wichtige Exporte in der Zielanwendung.
- Web verarbeitet eine Datei nach der anderen mit 20 MiB Limit, ohne `.doc`, Modellverwaltung und Inferenz.
- DOCX-Import im Browser kann Word-Objekte vereinfachen; Formelausgabe ist Text, kein editierbares OMML.
- Desktop-`.doc`-Konvertierung erfordert eine lokale LibreOffice-Installation.
- Nur unterstützte Formeln werden zu editierbaren Word-Formeln; fehlerhafte oder nicht unterstützte Ausdrücke brauchen Nachschau.
- Lokale Inferenz deckt die mitgelieferten Qwen3.5-2B/4B-GGUF-Modelle über die feste llama.cpp-Laufzeit ab; andere Modelldateien werden nicht verwaltet.
- Cloud-Anfragen hängen von Verfügbarkeit, Bedingungen und Kosten deines Anbieters ab.
- Windows-Pakete sind nicht signiert; das macOS-Paket ist ad hoc signiert und nicht notifiziert.
- Die deterministische Prompt-Studio-Auswertung misst Regelverhalten, nicht reale Modellausgabe.

<!-- topic:license -->

## Projektinformationen

CleanText Studio erscheint unter der [MIT-Lizenz](LICENSE). Projektgeschichte im [Changelog](CHANGELOG.md), Schwachstellenmeldungen über die [Sicherheitsrichtlinie](SECURITY.md), Drittanbieter-Zuschriften in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) und [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), veröffentlichte Build auf [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Modellgewichte sind Apache-2.0-lizenziert und werden separat geladen. Maintainer: SiriZhao. Fokussierte Fehlermeldungen, Dokumentations- und Übersetzungsbeiträge sind willkommen.
