<p align="center">
  <img src="assets/icon.png" width="96" alt="CleanText Studio logo">
</p>

<h1 align="center">CleanText Studio</h1>

> **CleanText Studio v2.5.5, version stable** · [Utiliser Web en ligne](https://sirizhao.github.io/CleanText-Studio/) · [Télécharger les packages bureau](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Exécuter localement](web/README.md)
>
> CleanText Studio is an open-source Document & Markdown Studio for humans and AI agents. Text Cleaning removes presentation residue. Document Conversion preserves structure across Markdown, TXT, DOCX, and real binary DOC input through the desktop LibreOffice bridge.


<p align="center"><strong>Transformez le texte désordonné généré et copié par l'IA en documents propres, structurés et professionnels.</strong></p>

<p align="center">
  Une application de nettoyage de texte et de formatage de documents basée sur l'IA et axée sur la confidentialité pour Windows, macOS et Linux.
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
  <a href="#download"><strong>Télécharger pour Windows, macOS et Linux</strong></a> ·
  <a href="#quick-start">Démarrage rapide</a> ·
  <a href="#contributing">Contribuer</a>
</p>

<div align="center">
  <img src="assets/screenshots/v2.5.5/locale-main-fr.png" alt="CleanText Studio showing source text, cleanup controls, and a structured result" width="100%">
</div>

Dans l’application de bureau, passez du nettoyage à la conversion depuis la barre latérale sans perdre le document ni les résultats. Dans les paramètres, la langue et le thème suivent le système par défaut et conservent vos choix. La version web propose les mêmes 12 langues et exporte en TXT UTF-8, Word DOCX ou Markdown structuré. Les fichiers restent dans le navigateur. Les objets propres à Word peuvent être simplifiés ; les formules restent du texte.

>  [v2.5.5 ? Version d?origine](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5).**Publié :** v2.5.5 · **Téléchargements bureau :** [GitHub Release](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · **Espace Web :** [ouvrir en ligne](https://sirizhao.github.io/CleanText-Studio/)

CleanText Studio permet de transformer les pages copiées, les notes et les brouillons assistés par l'IA en documents modifiables sans aplatir leur structure utile. Il nettoie les résidus de présentation, récupère les titres, les listes, les tableaux et les expressions mathématiques prises en charge, puis exporte les fichiers DOCX ou UTF-8 TXT raffinés.

- **Conserver la structure :** récupérez les titres, les citations, les listes, les tableaux, les liens et les paragraphes au lieu de traiter le document comme un flux de caractères.
- **Gardez les formules modifiables :** détectez les LaTeX pris en charge, importez les Word OMML pris en charge et émettez des équations natives Word OMML.
- **Conserver la structure DOCX native :** ouvrez les documents Word via une arborescence canonique, conservez les cellules du tableau fusionnées et nettoyez sans aplatir la source en texte.
- **Gardez le contrôle local :** nettoyage de base, aperçu et exportation du travail sur l'appareil ; Le raffinement facultatif de l’IA est explicitement initié par l’utilisateur.
- **Gardez la révision au courant :** inspectez le mode Texte ou le mode Aperçu avant d'exporter.

### Conversion de documents dans v2.5.0

La version stable v2.5.0 sépare le nettoyage du texte de la conversion qui préserve la structure. Le préréglage Agent-ready Markdown conserve les instructions, les blocs de code et les chemins sans réécrire le contenu ni l'envoyer à un service d'IA. L'espace Web traite localement dans le navigateur les fichiers Markdown, TXT et DOCX jusqu'à 20 Mio. [Utilisez-le en ligne](https://sirizhao.github.io/CleanText-Studio/) ou consultez les [instructions pour lancer Web localement](web/README.md). La conversion des fichiers DOC binaires, le nettoyage complet et OMML pris en charge restent réservés à l'application de bureau. Consultez la [matrice de conversion](docs/DOCUMENT_CONVERSION.md).

## ✨ Caractéristiques

### Nettoyage de texte IA pour la qualité des documents

CleanText Studio est un outil de productivité d'écriture et de formatage de documents. Il supprime les résidus de formatage inutiles du texte copié et assisté par l’IA tout en préservant le sens. Son objectif est la qualité des documents, la récupération de la structure et l'exportation.

- Supprimez les marqueurs Markdown, les résidus d'accentuation, les règles horizontales, les fragments HTML copiés, les emoji décoratifs et les étiquettes d'instructions fragmentées.
- Restaurez des paragraphes naturels avec les modes compact, section intelligente ou préservation de tous les sauts de ligne.
- Choisissez la manière dont le texte à afficher, les liens et les URL autonomes doivent être conservés.

### Markdown nettoyage

Supprimez Markdown de présentation uniquement tout en conservant le contenu dont un document a besoin : les titres, la signification de l'accentuation, les liens, le code et les tableaux peuvent être gérés indépendamment plutôt que par un remplacement global destructeur.

### Affinement du paragraphe

Choisissez si les courts résumés de sources doivent devenir une prose compacte, rester séparés selon des limites significatives ou conserver chaque saut de paragraphe pour une révision éditoriale.

## Moteur de récupération de structure de document

La version 2.1.0 transforme la sortie protégée du nettoyage en une sortie tapée `DocumentTree`.
Le mode texte, l'aperçu du document, la création de rapports sur la structure et l'exportation DOCX consomment cela
même arbre, donc les tableaux et les formules ne sont pas re-détectés indépendamment par chacun
chemin de sortie.- Rubriques et hiérarchie
- Listes ordonnées et non ordonnées
- Citations et blocs de code
- Markdown tables et cellules nettoyées
- Paragraphes, liens et exécutions en ligne sensibles à la source
- ID de nœud stables, plages sources, avertissements de validation et métadonnées de secours explicites

Pour l'entrée native DOCX, l'adaptateur source lit les paragraphes, les listes, les hyperliens,
tableaux, cellules fusionnées, formules et ordre du corps directement dans le canonique
arbre. Le texte DOCX non modifié reste sensible à la structure pendant le nettoyage ; éditer le
la projection de texte invalide l'arborescence source et revient à la normale
chemin de récupération de texte. Word OMML est importé dans la même formule AST utilisée par
Aperçu et exportation DOCX, afin que les équations prises en charge puissent faire un aller-retour
`Formula AST -> OMML -> Formula AST` sans être traité comme du texte brut.

Les tableaux fusionnés sont représentés par des étendues de lignes, des étendues de colonnes, des ancres de fusion et
cellules de continuation dans l’AST canonique et l’aperçu. DOCX `w:gridSpan` et
`w:vMerge`, plus HTML `rowspan` et `colspan`, correspondent à ce modèle partagé et sont
restauré lors de l'exportation Word.

Le dispositif de régression complexe contient 33 rubriques, 20 tables Markdown, 160
lignes de données, 1 221 cellules de tableau y compris les en-têtes et 39 nœuds de formule. Le
La porte de parité v2.1.0 vérifie les mêmes 20 tables, 180 lignes de table, 1 221 cellules et
39 équations OMML modifiables dans le DOCX généré, avec zéro pris en charge LaTeX
résidu. Les expressions personnalisées non prises en charge ou mal formées restent révisables et sont
signalé ; CleanText Studio ne revendique pas une couverture complète LaTeX.

### Titres et listes

Utilisez les modes de préservation ou de naturalisation pour conserver une hiérarchie utile sans introduire de marqueurs Markdown accidentels dans un document professionnel.

### Tableaux et citations

Les cellules du tableau Markdown bénéficient de la même protection contre le nettoyage que la prose normale, et les citations/blocs de code restent des blocs distincts plutôt que d'être fusionnés dans le texte environnant.

La v2.1.0 ajoute la prise en charge canonique des cellules fusionnées. L'aperçu utilise des étendues de lignes/colonnes réelles,
et l'exportation DOCX écrit des fusions horizontales et verticales à partir de la même arborescence.
Les tableaux HTML fusionnés sont acceptés en entrée et convertis au même format canonique
représentation.

### Prise en charge des formules avancées

La gestion des formules est délibérément structurelle plutôt que d'être un ensemble de remplacements de texte affiché.

- Détectez `$...$`, `$$...$$`, `\(...\)`, `\[...]` et les candidats à formule nue délimitée dans la prose, les listes et les cellules de tableau.
- Analyser un sous-ensemble LaTeX sécurisé en un AST partagé par Preview et l'exportation DOCX.
- Prise en charge des fractions, des racines indexées, des scripts, des délimiteurs, des accents, des styles communs, des symboles grecs, des fonctions, des intégrales, des sommes, des produits, des limites et des matrices prises en charge.
- Exportez les formules prises en charge sous forme de Word OMML modifiable au lieu de la source LaTeX visible.
- Importez Word OMML pris en charge dans la formule AST au lieu de perdre les équations natives à cause de l'aplatissement du texte.

** Limites de détection. **

Les formules candidates sont protégées avant le nettoyage ordinaire. Le détecteur rejette les URL évidentes, les chemins Windows, les textes de type code et les valeurs en dollars de type devise pour éviter de transformer le texte normal en équations.

**Normalisation de la formule.**

Les problèmes d’espacement et de délimiteurs évidents peuvent être normalisés au sein de l’exécution de formule protégée. Le texte source autour d'une formule en ligne reste du texte ordinaire et conserve sa ponctuation.

**Word OMML.**

Les formules prises en charge deviennent des éléments Office Math natifs tels que des fractions, des racines, des scripts, des accents, des délimiteurs, des matrices et des opérateurs n-aires. Ils sont destinés à rester modifiables dans Word.

**OMML importation.**Lorsqu'un DOCX contient déjà Office Math natif, l'adaptateur conserve la formule
les limites et analyse les structures prises en charge dans l’AST partagé. Non pris en charge
OMML reste visible dans la projection de texte, marqué d'un avertissement, et jamais
silencieusement remplacé par une équation partielle.

### Exporter et réviser

| Capacité | Ce que vous obtenez |
| --- | --- |
| **DOCX exportation** | En-têtes, listes, tableaux et équations modifiables prises en charge natifs Word. |
| **TXT exportation** | Un transfert de texte UTF-8 propre sans objets de document riches. |
| **Markdown entrée** | Nettoyer la source Markdown/MD tout en préservant une structure significative. |
| **Modes Texte et Aperçu** | Vérifiez le texte normalisé ou un aperçu orienté document avant l'exportation. |

### DOCX exportation

Utilisez DOCX lorsqu'un destinataire a besoin d'un document modifiable avec des titres, des listes, des tableaux natifs et des équations prises en charge. L’exportateur signale des limitations structurelles plutôt que d’aplatir silencieusement un objet reconnu.

### TXT exportation

Utilisez TXT pour un transfert UTF-8 portable. Il conserve la sémantique de texte normalisée mais ne peut intentionnellement pas encoder les tables Word natives ou les objets OMML.

**Aperçu avant livraison.**

Le mode Aperçu restitue le même modèle de bloc et de formule que celui utilisé par l'exportation. Il s'agit d'une surface de révision et non d'un moteur de réécriture distinct.

### La confidentialité d'abord

- Le nettoyage de base, l'aperçu et l'exportation DOCX/TXT sont effectués localement.
- Le texte n'est pas téléchargé simplement parce qu'il est collé, nettoyé, prévisualisé ou exporté.
- L'amélioration de l'IA est facultative et utilise un fournisseur, un point de terminaison, un modèle et une clé API choisis par vous.
- Les clés API ne sont jamais incluses dans la configuration du document exporté.

**Traitement local.**

Le nettoyage local ne nécessite pas de compte. L'application n'a pas de clé publique partagée et ne télécharge pas de document dans le cadre d'un collage, d'un aperçu, d'un nettoyage ou d'une exportation ordinaire.

**Accès à l'IA appartenant à l'utilisateur.**

Lorsque le raffinement de l'IA est utilisé, le fournisseur sélectionné reçoit uniquement le matériel requis par cette demande initiée par l'utilisateur. Les conditions du fournisseur et la politique de partage de votre organisation s’appliquent toujours.

## Captures d'écran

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

Toutes les captures d'écran sont capturées à partir de la véritable application Qt avec un exemple de contenu public. Ils ne contiennent aucune clé API, chemin privé, fenêtre de navigateur ou maquette générée.

<a id="download"></a>

## Télécharger pour Windows, macOS et Linux

CleanText Studio v2.5.5 propose des packages Windows x64, macOS arm64 et Linux x86_64. Retrouvez les téléchargements, les notes et les sommes SHA256 dans la [GitHub Release v2.5.5](https://github.com/SiriZhao/CleanText-Studio/releases/latest).

**[Dernière version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)**

| Forfait | Idéal pour | Remarques |
| --- | --- | --- |
| **Windows Installateur** | Utilisation quotidienne | Installation par utilisateur, entrée du menu Démarrer et prise en charge de la désinstallation. |
| **ZIP portable** | Un dossier autonome | Extrayez d'abord, puis exécutez l'exécutable ; pas d'installation Python distincte. |
| **SHA256SUMS.txt** | Télécharger la vérification | Comparez votre package téléchargé avant l'installation. |

> v2.5.5 est la version stable officielle. Téléchargez le package correspondant à votre plateforme depuis GitHub Releases et vérifiez-le avec le fichier SHA256SUMS.txt fourni.

### Installateur

Choisissez le programme d'installation lorsque vous souhaitez une intégration normale de Windows, une entrée du menu Démarrer et une désinstallation via Windows.

### Version portableChoisissez le ZIP portable lorsque vous souhaitez un dossier autonome. Extrayez-le dans un emplacement accessible en écriture et conservez les fichiers extraits ensemble.


Noms de fichiers des versions publiées :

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

### Vérifier un téléchargement

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-Windows-x64-Setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

## Démarrage rapide

1. **Collez ou ouvrez le texte.** Ajoutez le texte copié, Markdown, TXT ou un document pris en charge.
2. **Choisissez les règles de nettoyage.** Sélectionnez un préréglage, puis ajustez Markdown, les liens, les paragraphes, les titres/listes, les tableaux et les options de formule.
3. **Traitement et révision.** Cliquez sur **Nettoyer**, basculez entre les modes Texte et Aperçu et inspectez le résultat.
4. **Exporter.** Choisissez Word pour la structure du document récupéré ou TXT pour un fichier texte normalisé portable.

### Importer du texte

Collez directement dans le panneau source ou ouvrez la saisie de texte/document prise en charge. Conservez la source originale lorsque vous travaillez avec du matériel d’archives, contractuel ou de publication.

### Sélectionnez les règles

Commencez avec un préréglage, puis modifiez uniquement les paramètres nécessaires au document actuel. Les sélections de nettoyage sont des valeurs stables plutôt que des étiquettes traduites.

### Examiner le résultat

Utilisez le mode Texte pour inspecter le texte normalisé et le mode Aperçu pour inspecter les titres, les listes, les tableaux et les formules avant de vous lancer dans une exportation.

## Un court exemple avant-après

**Entrée**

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

**Résultat**

```text
Research notes

Read the draft first.

• Keep the main conclusion
• Remove decorative labels

The table and supported formula remain structured in Preview and DOCX export.
```

## Tableaux, formules et export Word

Les tables Markdown deviennent des blocs de tables structurés. Le mode Aperçu affiche un tableau et l'exportation DOCX écrit un tableau Word natif avec une ligne d'en-tête et des largeurs sensibles au contenu.

Pour les formules, CleanText Studio protège les mathématiques prises en charge tandis que la prose environnante est nettoyée. La version 2.1.0 améliore spécifiquement les expressions intégrées dans la prose, les listes et les cellules de tableau. La régression de la dynamique d'opinion mappe 172 nœuds mathématiques sources à 172 nœuds Preview et DOCX sans nœuds supprimés, dupliqués, déplacés, marqueurs d'échec ou pris en charge brut-LaTeX.

<div align="center">
  <img src="assets/screenshots/v2.5.5/web-conversion.png" alt="Browser conversion result" width="72%">
</div>

### Flux de travail des tableaux

Examinez les en-têtes, les cellules et la disposition du tableau en mode Aperçu. Le résultat DOCX est une table native plutôt qu'une grille de séparation Markdown collée.

### Workflow de formule

Conservez les formules dans leur contexte textuel. Pour connaître la syntaxe prise en charge, exportez les équations Word au format OMML ; pour les macros inconnues, consultez l’avertissement de secours de la formule entière avant la livraison.

## Affinement facultatif de l'IA (BYOK)

Le raffinement de l’IA est facultatif. Le nettoyage local ne nécessite pas de compte, de connexion réseau ou de clé API. Lorsque vous utilisez délibérément le raffinement de l'IA, vous fournissez votre propre configuration de fournisseur et votre clé API. DeepSeek et les autres fournisseurs exposés par la configuration installée sont présentés dans la boîte de dialogue des paramètres AI ; examinez les conditions de données du fournisseur sélectionné avant d’envoyer du matériel sensible.

### Configuration du fournisseur

Le fournisseur, le point de terminaison, le modèle, le style API et le stockage des clés sont configurés dans l'application. Les identifiants techniques restent indépendants des étiquettes d’affichage localisées.

### Flux de données

L'application n'exploite pas de proxy partagé API. Une requête est transmise uniquement au point de terminaison du fournisseur que vous configurez lorsque vous demandez explicitement le raffinement de l'IA.

## Localisation et thèmes

L'interface utilisateur de bureau prend en charge le chinois simplifié, le chinois traditionnel, l'anglais, le japonais, le coréen, l'espagnol, le français, l'allemand, le portugais brésilien, le russe, l'arabe et l'hindi. Les changements de langue se produisent au moment de l'exécution et conservent la source, le résultat, les sélections et l'état d'annulation. L'arabe utilise la mise en page RTL tandis que les URL, le code et les valeurs techniques restent lisibles.

Les thèmes clairs et sombres partagent un système de composants arrondis. Le projet ne redistribue pas les polices Apple PingFang.

### Langues

Douze catalogues officiels d'interface utilisateur sont vérifiés pour l'exhaustivité des clés et la cohérence du texte d'exécution. La révision communautaire des traductions est la bienvenue.

### Thèmes

Les palettes claires et sombres utilisent les mêmes règles de carte, de focus, de case à cocher et de surface de défilement afin que la hiérarchie visuelle reste cohérente.

## Configuration système requise

- Windows / macOS / Linux
- Un environnement de bureau Windows, macOS ou Linux actuellement pris en charge
- Pas de runtime Python séparé pour les packages de version
- Internet uniquement pour les téléchargements GitHub, les liens externes ou une demande d'IA que vous faites explicitement

Windows SmartScreen peut avertir d'une nouvelle version non signée ou de faible réputation. Téléchargez à partir de la page des versions du référentiel, vérifiez la somme de contrôle SHA256 et suivez la politique d'installation de votre organisation.

### Utilisation hors ligne

Aucune connexion réseau n'est nécessaire pour le nettoyage local, la prévisualisation ou l'exportation DOCX/TXT après l'installation.

## Exécuter à partir des sources

```powershell
git clone https://github.com/SiriZhao/CleanText-Studio.git
cd CleanText-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
$env:PYTHONPATH = "src"
.\.venv\Scripts\python -m cleantext_studio.main
```

### Environnement de développement

Utilisez Python 3.12 et les extras de développement. L’outillage de toutes les plateformes du projet est exercé par CI sur de vrais coureurs Windows, macOS et Linux.

## Tester et construire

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

La version écrit des artefacts portables et d'installation, des sommes de contrôle, un SBOM et
notes de version à `dist/`. La sortie de build n’est intentionnellement pas validée.

### Portes de qualité

Ruff, mypy, pytest, portes de couverture de paquets, contrôles de traduction,
audits de chaînes visibles par l'utilisateur, audits de dépendances, vérifications de captures d'écran et
nettoyage du garde-gel exécuté localement et en CI. Un changement qui affecte la stabilité
Le résultat du nettoyage doit expliquer et tester cet impact sur la compatibilité.

## Architecture du projet

```text
src/cleantext_studio/
├── cleaners/    stable cleanup pipeline and document blocks
├── math/        detection, parsing, preview, and Word OMML rendering
├── exporters/   DOCX and TXT export
├── i18n/        runtime locale service and catalogs
├── ui/          themes, cards, and desktop widgets
└── llm/         optional user-configured AI providers
```

### Couche de présentation

L'interface utilisateur de bureau, le système de thèmes et le service i18n fournissent des données et des identifiants de message stables. Changer de langue ou de thème ne doit pas réexécuter le nettoyage ni modifier l’état du document.

### Couche principale

Les nettoyeurs, l'analyse de formules, la gestion des tables et les exportateurs consomment des blocs de documents structurés. Cette séparation empêche le travail de l’interface utilisateur de modifier silencieusement la sémantique du contenu.

## Feuille de route

### v1.5 — terminé

- Interface utilisateur multilingue d'exécution
- Détection de formule et export Word OMML
- Tables Word natives, export DOCX et packaging Windows

### Exploration future

- Prise en charge de Linux
- Prise en charge de macOS
- Système de plugins
- Plus de fournisseurs d'IA facultatifs

Les éléments de la feuille de route ne sont pas des promesses ou des plateformes actuellement publiées.

### Priorités de la communauté

Des rapports de bogues de haute qualité, une révision des traductions, des améliorations de la documentation et des outils d'exportation reproductibles sont des contributions particulièrement utiles.

## Limites connues

- Les macros LaTeX personnalisées inconnues peuvent nécessiter une formule de secours lisible au lieu des équations Word natives.
- L'importation DOCX préserve la structure prise en charge, les cellules fusionnées et OMML, mais elle ne peut pas conserver chaque mise en page, objet incorporé, paramètre de page ou style Word d'origine.
- Word OMML non pris en charge reste visible et révisable, mais il n'est pas converti silencieusement en une formule devinée.
- TXT ne peut pas contenir de tables Word natives ou d'équations modifiables.
- La conversion entre Markdown, TXT et DOCX est prise en charge. Les fichiers DOC binaires sont réservés à l’application de bureau avec LibreOffice local ; la version Web traite des fichiers Markdown, TXT et DOCX jusqu’à 20 Mio.
- Le package Windows x64 n’est pas signé. Le ZIP macOS arm64 n’est ni signé ni notarié ; le système peut demander une confirmation au premier lancement.

##FAQ

**Dois-je être en ligne ?** Non. Le nettoyage local, la prévisualisation et l'exportation locale fonctionnent hors ligne. La mise en réseau n'est nécessaire que pour les actions que vous choisissez, telles que le raffinement de l'IA ou l'ouverture de liens externes.

### Mon texte est-il téléchargé automatiquement ?

**Mon document sera-t-il téléchargé ?** Pas pour un traitement local normal. Une demande tierce se produit uniquement lorsque vous invoquez explicitement le raffinement de l'IA auprès de votre propre fournisseur.

### Une clé API est-elle requise ?

**Ai-je besoin d'une clé API ?** Non. Une clé n'est nécessaire que pour le raffinement facultatif de l'IA.

### Quels documents sont pris en charge ?

**Pourquoi l'exportation Word est-elle recommandée ?** DOCX préserve plus fidèlement la hiérarchie récupérée, les tables natives et les équations modifiables prises en charge que TXT.

### Les équations sont-elles modifiables ?

**Les formules sont-elles modifiables ?** Les formules prises en charge sont exportées sous forme d'équations Word OMML. Vérifiez les macros personnalisées inconnues avant de publier un document.

### Comment changer de langue ou de thème ?

Utilisez les commandes de langue et de thème dans l’interface utilisateur du bureau. Le changement d'exécution conserve les choix actuels de document et de nettoyage.

### Comment puis-je contribuer ?

**Comment puis-je signaler un problème ?** Utilisez les modèles de problème et incluez un échantillon minimal et non sensible ainsi que le résultat attendu.

## Contribuer

Les contributions sont les bienvenues : rapports de bugs, correctifs ciblés, tests, documentation, traductions et recherche sur la plateforme. Lisez [CONTRIBUTING.md](CONTRIBUTING.md) avant d'ouvrir une pull request et [SECURITY.md](SECURITY.md) avant de signaler une vulnérabilité.

Si CleanText Studio vous fait gagner du temps, une **Étoile** aide les autres développeurs à le découvrir et prend en charge la maintenance continue. ⭐

## Présentation et matériel de lancement

- [Pourquoi CleanText Studio ?](docs/showcase.md)
- [Copie de lancement GitHub](docs/launch/github-launch.md)
- [Kit de lancement open source](docs/launch/README.md)
- [Glossaire de traduction](docs/TRANSLATION_GLOSSARY.md)

## Licence

CleanText Studio est disponible sous la [MIT License](LICENSE). Voir [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) pour les avis de dépendance et de police.

> Les contributions de la communauté pour relire cette traduction sont bienvenues.
