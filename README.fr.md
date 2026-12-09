<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logo de CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Des documents clairs, prêts pour la suite.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licence MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Essayer l’espace Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Télécharger l’application de bureau</a> · <a href="docs/USER_GUIDE.md">Guide d’utilisation</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Dernière version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Espace de travail de bureau de CleanText Studio](assets/screenshots/current/locale-main-fr.png)

CleanText Studio est un espace de travail open source qui aide à remettre en forme des textes copiés et des documents courants en Markdown, TXT ou Word, avec une structure lisible. Il réunit le nettoyage, la conversion, l’aperçu et le contrôle du document. L’application de bureau convient aux files de fichiers et aux documents Word plus complexes ; la version Web traite un fichier dans le navigateur, sans installation.

[**Essayer l’espace Web**](https://sirizhao.github.io/CleanText-Studio/) · [**Télécharger l’application de bureau**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Lire le guide d’utilisation](docs/USER_GUIDE.md)

Si CleanText Studio vous aide dans vos études, votre travail ou vos projets de développement, vous pouvez [ajouter une étoile sur GitHub](https://github.com/SiriZhao/CleanText-Studio) pour aider d’autres personnes à le découvrir.

<!-- topic:toc -->
## Sommaire

[Pourquoi l’utiliser](#pourquoi-utiliser-cleantext-studio) · [Fonctionnalités](#fonctionnalités) · [Bureau ou Web](#bureau-ou-web) · [Prise en main](#démarrer-en-cinq-minutes) · [Pour qui](#à-qui-sadresse-t-il) · [Formats](#tableau-des-formats) · [Exemples](#exemples-reproductibles) · [Architecture](#architecture-en-bref) · [Confidentialité](#confidentialité-et-maîtrise-des-données) · [FAQ](#questions-fréquentes) · [Contribuer](#participer-au-projet)

<!-- topic:why -->
## Pourquoi utiliser CleanText Studio

Un texte copié depuis une page Web, une conversation ou un outil d’IA peut contenir des retours à la ligne mal placés, des marqueurs Markdown superflus et des listes irrégulières. Dans Word, un titre, une cellule de tableau ou une formule ne sont pas de simples caractères. Une recherche-remplacement ne distingue pas toujours la structure utile du bruit de mise en forme.

CleanText Studio permet de nettoyer et convertir un document, puis d’examiner son aperçu structuré et ses diagnostics avant l’export. Markdown est un format texte léger qui représente titres, listes, liens, code et tableaux ; DOCX est le format de document modifiable de Word. Passer de l’un à l’autre facilite la reprise, le partage ou la préparation de contexte pour un flux de travail avec l’IA.

Vous pouvez essayer la version Web sans installer l’application de bureau. Aucun compte CleanText Studio n’est nécessaire. Le projet est sous licence MIT ; le nettoyage et la conversion de base ne nécessitent ni service d’IA, ni clé API, ni paiement à un fournisseur de modèles.

<!-- topic:features -->
## Fonctionnalités

- **Nettoyage de texte :** choisissez le traitement des marqueurs Markdown, paragraphes, retours à la ligne, URL et libellés d’action fragmentés. Comparez la source au résultat avant de copier ou d’exporter.
- **Structure documentaire :** les titres, paragraphes, listes, liens, blocs de code, tableaux et formules prises en charge restent des éléments du document, plutôt que d’être supprimés sans distinction.
- **Conversion Markdown, TXT et Word :** importez et exportez Markdown, texte UTF-8 et DOCX. Les diagnostics signalent les éléments à contrôler.
- **Tableaux et formules :** la version de bureau traite les tableaux Word natifs, certaines cellules fusionnées et les formules reconnues de type LaTeX ou OMML Word. Les formules prises en charge peuvent devenir des équations Word modifiables ; cela ne signifie pas que tout LaTeX est accepté.
- **Agent-ready Markdown :** un préréglage déterministe structure les étapes et listes reconnues, tout en préservant les blocs de code, chemins et consignes. Il n’appelle, ne contrôle et n’intègre officiellement ni Codex, ni Claude Code, ni aucun autre agent.
- **Amélioration IA facultative :** sur ordinateur, configurez votre fournisseur et votre clé, examinez le texte choisi et les détails de la requête, puis confirmez l’envoi. Vérifiez la suggestion avant de l’accepter.
- **Interface multilingue :** les deux clients proposent douze langues, dont l’arabe RTL, et les thèmes clair, sombre ou selon le système.

<!-- topic:desktop -->
<!-- topic:web -->
## Bureau ou Web

| Capacité | Bureau | Web |
| --- | --- | --- |
| Entrée et sortie Markdown, TXT, DOCX | Oui | Oui |
| Ancien `.doc` binaire | Oui, avec LibreOffice local | Non |
| Plusieurs fichiers | File d’attente | Un fichier à la fois |
| Taille maximale par fichier | Selon les ressources disponibles | 20 Mio |
| Tableaux Word et cellules fusionnées | Tableaux natifs et fusions prises en charge | La structure importée peut être normalisée |
| Équations Word | L’OMML pris en charge peut rester modifiable | Les formules sont représentées en texte |
| Amélioration IA facultative | Oui, avec un fournisseur configuré par vous | Non |
| Langues et thèmes | 12 ; clair, sombre, système | 12 ; clair, sombre, système |

Le client Web est une application statique. Son Web Worker traite localement le fichier choisi dans le navigateur ; le nettoyage et la conversion n’en téléversent pas le contenu. L’ouverture du site hébergé entraîne des requêtes habituelles vers son hébergeur, et le fonctionnement hors ligne n’est pas garanti. Pour un traitement rapide d’un seul fichier, choisissez Web. Pour une file de fichiers, l’ancien format `.doc`, davantage de structures Word ou l’IA facultative, préférez l’application de bureau.

![Espace de conversion de documents de CleanText Studio](assets/screenshots/current/desktop-conversion.png)

<!-- topic:getting-started -->
## Démarrer en cinq minutes

### Essayer la version Web

1. Ouvrez l’[espace Web de CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). Aucun compte ni clé API n’est nécessaire.
2. Dans la barre latérale, sélectionnez **Text Cleaning** ou **Document Conversion**.
3. Collez votre texte dans la zone source, ou choisissez **Open file** pour ouvrir un fichier Markdown, TXT ou DOCX de 20 Mio maximum.
4. Pour une conversion, sélectionnez le format de sortie et, si utile, un préréglage comme **Agent-ready Markdown**.
5. Lancez **Clean text** ou **Convert**, vérifiez l’aperçu et les diagnostics, puis choisissez **Copy** ou **Download**.

Les libellés en gras sont ceux de l’interface anglaise ; l’application propose douze langues. Web ne prend en charge ni le `.doc` binaire, ni le traitement par lots, ni l’amélioration IA. Certains objets Word peuvent être simplifiés et les formules sont exportées en texte, pas en équations Word natives. Consultez le [guide de conversion](docs/DOCUMENT_CONVERSION.md).

### Tutoriel 1 : nettoyer un texte copié depuis un outil d’IA

Ouvrez **Text Cleaning**, collez le brouillon, choisissez les options adaptées à sa source et lancez le nettoyage. Comparez source et résultat dans la vue texte ou l’aperçu du document. Vérifiez titres, listes, liens et formules, puis copiez ou exportez en Markdown, TXT ou DOCX. Gardez le document d’origine tant que l’export n’a pas été contrôlé.

### Tutoriel 2 : convertir Markdown en document Word modifiable

Dans **Document Conversion**, ouvrez un fichier `.md`, choisissez DOCX comme cible et sélectionnez le préréglage structurel adapté. Après la conversion, examinez l’aperçu, les diagnostics, les tableaux et les formules. Téléchargez le DOCX et ouvrez-le dans Word ou un autre éditeur compatible. La pagination et la mise en page peuvent différer.

### Tutoriel 3 : préparer un Markdown pour un agent

Dans **Document Conversion** de la version de bureau, ouvrez un TXT ou DOCX, choisissez Markdown et le préréglage **Agent-ready Markdown**. Vérifiez titres, étapes, listes, code, chemins et diagnostics avant l’export. Ajoutez ensuite le Markdown au contexte ou aux consignes de l’agent que vous utilisez. CleanText Studio prépare le document ; l’agent s’exécute séparément.

<!-- topic:download -->
## Télécharger et installer

Les paquets sont publiés dans la [dernière version GitHub](https://github.com/SiriZhao/CleanText-Studio/releases/latest) :

- **Windows x64 :** installateur Setup ou ZIP portable à extraire et exécuter.
- **macOS Apple Silicon :** ZIP destiné aux Mac Apple Silicon.
- **Linux x86_64 :** archive tar.gz.
- **Web :** ZIP hors ligne ; certaines fonctions du navigateur ou intégrations peuvent toutefois nécessiter le réseau.

Les paquets de bureau comprennent l’environnement d’exécution : Python n’a pas à être installé séparément. La version actuelle de l’application est **2.5.5** ; la révision **v2.5.5-r1** possède des fichiers distincts de ceux de la balise d’origine `v2.5.5`. Utilisez le lien vers la dernière version plutôt que de rechercher un ancien nom de fichier.

Les paquets Windows ne sont pas signés. Le paquet macOS n’est ni signé ni notarié ; le système peut donc afficher un avertissement. Vérifiez la provenance officielle et l’empreinte du fichier, sans désactiver les protections. Désinstallez l’application Windows depuis les paramètres système ; pour la version portable, supprimez le dossier extrait. Sur macOS, suivez les consignes de sécurité habituelles après extraction. Sous Linux, consultez les notes de version si une bibliothèque système manque.

Téléchargez `SHA256SUMS.txt` depuis la même version et comparez l’empreinte calculée du paquet. Exemple PowerShell sous Windows :

```powershell
Get-FileHash .\CleanText-Studio-v2.5.5-r1-Windows-x64-Setup.exe -Algorithm SHA256
```

La comparaison d’empreinte vérifie la concordance avec la valeur publiée ; ce n’est pas une signature de code. Consultez le [guide de compilation et de publication](docs/RELEASE.md).

<!-- topic:privacy -->
## Confidentialité et maîtrise des données

Le nettoyage, l’aperçu et la conversion de base s’exécutent localement. Le Web Worker traite dans le navigateur le fichier choisi ; le flux de nettoyage et conversion n’en téléverse pas le contenu. L’ouverture du site hébergé nécessite des requêtes Web classiques, et une utilisation hors ligne n’est pas garantie.

L’amélioration IA est facultative et réservée au bureau. Après configuration d’un fournisseur, sélection de texte, examen de la requête et confirmation, le texte sélectionné est envoyé au service configuré. Sa conservation et son utilisation dépendent des règles du fournisseur. Lorsque la plateforme le permet, les clés API sont stockées dans le trousseau du système ; elles peuvent aussi rester limitées à la session. Elles ne sont pas écrites dans le JSON de configuration courant. La détection des informations sensibles est une mesure de bonne foi, pas une garantie. Vérifiez le texte et le fournisseur avant l’envoi.

Consultez [confidentialité](docs/PRIVACY.md), [données liées à l’IA](docs/AI_PRIVACY.md), [configuration API](docs/API_CONFIGURATION.md) et la [politique de sécurité](SECURITY.md).

<!-- topic:scenarios -->
## À qui s’adresse-t-il

| Profil | Exemple de tâche | Pour commencer |
| --- | --- | --- |
| Utilisateur débutant | Corriger les retours de ligne copiés d’un site ou d’un chat | Coller, examiner l’aperçu, puis copier ou télécharger |
| Étudiant | Organiser ses notes de cours et révisions | Garder titres et listes, puis exporter en DOCX modifiable |
| Chercheur | Transférer des formules et tableaux compatibles dans Word | Convertir sur ordinateur et vérifier les diagnostics |
| Personnel de bureau | Mettre au propre comptes rendus et rapports | Ouvrir TXT, Markdown ou DOCX, contrôler la structure et exporter |
| Rédacteur | Réutiliser un brouillon dans un autre format | Comparer l’aperçu avant de le partager |
| Utilisateur d’IA | Préparer des consignes ou le contexte d’un projet | Exporter en Agent-ready Markdown et vérifier code et chemins |
| Développeur | Organiser spécifications et notes de dépôt | Garder titres, liens, listes et code lisibles |

<!-- topic:conversion -->
## Tableau des formats

Les formats source listés peuvent être convertis vers les cibles indiquées. Le `.doc` binaire est un ancien format Word, distinct de DOCX.

| Source | Cibles bureau | Cibles Web | Remarques |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Analyse de structure pour l’aperçu et l’export |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | La reconnaissance dépend du contenu et du préréglage |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Web peut simplifier certains objets Word |
| `.doc` binaire | Markdown, TXT, DOCX avec LibreOffice local | Non pris en charge | Installer LibreOffice séparément |

Sur ordinateur, un arbre documentaire traite les éléments pris en charge et peut conserver les tableaux natifs, les cellules fusionnées compatibles et les formules reconnues. En-têtes, pieds de page, zones de texte, commentaires, champs, notes de bas de page, images, tableaux complexes ou formules non prises en charge peuvent ne pas être restitués intégralement. Markdown ne représente pas non plus toutes les mises en page Word. Consultez les diagnostics et ouvrez les documents importants dans l’application cible. Aucune conversion ne garantit l’absence de pertes ni une mise en page identique. Le [guide de conversion](docs/DOCUMENT_CONVERSION.md) détaille ces limites.

<!-- topic:examples -->
## Exemples reproductibles

Le préréglage Agent-ready Markdown structure de manière déterministe les étapes numérotées qu’il reconnaît ; il ne demande pas à un modèle de réécrire le texte.

**Texte d’entrée**

```text
1. Objectif du projet
Décrire le public et le périmètre.
2. Contraintes
Ne pas modifier les fichiers source.
```

**Sortie réelle du convertisseur de bureau**

```markdown
# Objectif du projet
Décrire le public et le périmètre.
## Contraintes
Ne pas modifier les fichiers source.
```

Une liste d’actions ordinaire conserve son contenu :

```text
- Examiner la source
- Vérifier les avertissements
- Exporter le résultat
```
Elle reste une liste en Markdown : le texte ne devient pas des titres et n’est pas réécrit par un modèle.

Dans le parcours DOCX de bureau, une formule prise en charge telle que `$x^2 + y^2 = z^2$` peut devenir une équation Word modifiable. Vérifiez les diagnostics et le fichier obtenu : cet exemple ne signifie pas que tout LaTeX est pris en charge, et Web représente les formules en texte.

<!-- topic:architecture -->
## Architecture en bref

Les clients de bureau et navigateur suivent des chaînes de traitement distinctes. Ils partagent des concepts produit et des ressources de localisation, pas un moteur d’exécution multiplateforme commun.

```mermaid
flowchart LR
  U["Utilisateur"] --> D["Bureau : Python / PySide6"]
  U --> W["Web : TypeScript / Vite"]
  D --> DC["Nettoyage et conversion documentaire"]
  DC --> DT["Arbre / import / export / formules"]
  DT --> DP["Aperçu et diagnostics"]
  D --> AI["Interface de fournisseurs facultative"]
  AI --> EXT["Requête confirmée par l’utilisateur"]
  W --> WW["Web Worker du navigateur"]
  WW --> WC["Nettoyage et conversion dans le navigateur"]
  WC --> WP["Aperçu et téléchargement"]
```

L’application de bureau sépare nettoyeurs, modèles et adaptateurs documentaires, convertisseurs, import/export, gestion des formules, interface PySide6 et fournisseurs IA facultatifs. Le site Web statique possède sa propre chaîne TypeScript et ses bibliothèques de navigateur ; il n’utilise ni le pont LibreOffice ni la couche de fournisseurs IA du bureau.

```text
src/cleantext_studio/  application de bureau et traitement documentaire
web/src/               espace navigateur, Worker, conversion, localisation
tests/                 tests unitaires, documentaires, intégration, régression et UI
docs/                  guides d’utilisation, conversion, confidentialité, architecture, dev
```

<!-- topic:limitations -->
## Limites connues

- Une conversion tenant compte de la structure ne garantit ni l’absence de perte ni un rendu pixel par pixel identique.
- Web traite un fichier à la fois, dans la limite de 20 Mio ; `.doc` et l’amélioration IA ne sont pas pris en charge.
- L’import DOCX dans Web peut simplifier des objets Word. Les formules sont du texte, pas des équations OMML modifiables.
- La conversion de `.doc` binaire sur ordinateur nécessite LibreOffice installé localement.
- Seules les formules compatibles peuvent devenir des équations Word modifiables. Les formules mal formées ou non prises en charge doivent être vérifiées.
- Certains éléments documentaires peuvent être simplifiés ou omis ; consultez les diagnostics et vérifiez les exports importants dans leur application cible.
- L’amélioration IA facultative nécessite votre propre configuration et peut être facturée par le fournisseur. Aucune clé API publique n’est fournie.

<!-- topic:faq -->
## Questions fréquentes

**Est-ce gratuit ? Faut-il créer un compte ?**

Le projet est sous licence MIT. La version Web et l’application de bureau n’exigent pas de compte CleanText Studio.

**Faut-il utiliser l’IA ou fournir une clé API ?**

Non. Le nettoyage et la conversion fonctionnent sans IA. Votre propre clé ne sert que si vous configurez l’amélioration IA sur ordinateur.

**Mes fichiers sont-ils téléversés ?**

Les parcours de nettoyage et de conversion traitent les données localement ; Web utilise un Worker dans le navigateur. Si vous confirmez une requête IA, le texte choisi est envoyé au fournisseur configuré.

**Les documents Word et les formules sont-ils pris en charge ?**

Les deux versions acceptent DOCX, avec des niveaux de conservation différents. Le bureau peut garder les structures prises en charge et exporter les formules reconnues en équations Word modifiables. Web peut simplifier les objets Word et représente les formules en texte. Le `.doc` binaire nécessite le bureau et LibreOffice local.

**Pourquoi la mise en page Word a-t-elle changé ?**

Word contient des mises en page et objets que Markdown ou le convertisseur navigateur ne peuvent pas représenter. Consultez les diagnostics et les [notes de conversion](docs/DOCUMENT_CONVERSION.md), puis vérifiez le résultat dans un éditeur DOCX.

**Pourquoi mon système signale-t-il le téléchargement ?**

Les paquets Windows ne sont pas signés ; celui de macOS n’est ni signé ni notarié. Téléchargez depuis la page officielle des Releases, vérifiez l’empreinte et suivez les consignes du système. Ne désactivez pas ses protections.

**Comment modifier la langue ou le thème ?**

Dans **Settings**, choisissez une langue ou **Light**, **Dark**, **System**. Les deux clients proposent douze langues et ces trois thèmes.

<!-- topic:contribute -->
## Participer au projet

Il n’est pas nécessaire de programmer pour contribuer. Essayez un parcours, partagez un cas concret, signalez un problème reproductible ou une traduction peu naturelle. L’amélioration de la documentation et des traductions est également précieuse.

1. Consultez les [Issues existantes](https://github.com/SiriZhao/CleanText-Studio/issues) et les Pull Requests ; discutez des changements importants avant de les commencer.
2. Pour un bug, indiquez la version, le système d’exploitation, les étapes de reproduction, le résultat attendu et le résultat observé dans le [formulaire de bug](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Les développeurs peuvent forker le dépôt, créer une branche ciblée, ajouter ou mettre à jour les tests et ouvrir une Pull Request.
4. Lisez [CONTRIBUTING.md](CONTRIBUTING.md), le [guide de développement](docs/DEVELOPMENT.md) et le [guide de traduction](docs/TRANSLATION_GUIDE.md).

Ne publiez pas de documents privés, clés API, données personnelles ou journaux non expurgés dans les Issues publics. Signalez les vulnérabilités en privé selon [SECURITY.md](SECURITY.md). Si le projet vous est utile, une [étoile GitHub](https://github.com/SiriZhao/CleanText-Studio) aidera d’autres personnes à le trouver.

<!-- topic:developer -->
## Pour les développeurs

Le client de bureau utilise Python 3.12 et PySide6. Le client Web statique utilise TypeScript, Vite et des Web Workers ; CI fixe Node.js à la version 24.14.0. Commencez par le [développement](docs/DEVELOPMENT.md), l’[architecture](docs/ARCHITECTURE.md), la [conversion documentaire](docs/DOCUMENT_CONVERSION.md) et la [contribution](CONTRIBUTING.md).

Sous Windows, créez l’environnement et lancez l’application :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
$env:PYTHONPATH = "src"
python -m cleantext_studio.main
```

Depuis la racine du dépôt, lancez le serveur Web de développement :

```sh
cd web
npm ci
npm run dev
```

Les vérifications principales sont `ruff check .`, `mypy src` et `python -m pytest`. Dans `web/`, exécutez `npm test`, `npm run build` et `npm run e2e`. CI vérifie aussi les traductions, le comportement de nettoyage figé, les régressions de conversion, la sécurité des dépendances et les paquets des plateformes visées. La matrice et les seuils figurent dans le workflow ; un test local ne valide pas les autres systèmes.

<!-- topic:license -->
## Informations sur le projet

CleanText Studio est distribué sous [licence MIT](LICENSE). L’[historique](CHANGELOG.md) retrace le projet ; [SECURITY.md](SECURITY.md) décrit le signalement des vulnérabilités ; les [licences tierces](THIRD_PARTY_LICENSES.md) et [mentions](THIRD_PARTY_NOTICES.md) attribuent les dépendances ; les paquets publiés se trouvent sur [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases). Mainteneur : SiriZhao. Les rapports ciblés, améliorations documentaires et contributions de localisation sont les bienvenus.
