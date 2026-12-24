<p align="center"><img src="assets/logo/cleantext-studio.png" width="72" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Nettoyez du texte copié, convertissez du Markdown en documents Word modifiables et relisez les corrections de l’IA sur votre appareil.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="État de l'intégration continue"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Dernière version publiée"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-see%20LICENSE-blue.svg" alt="Licence MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/"><strong>Ouvrir l'espace Web</strong></a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Télécharger l'application de bureau</strong></a> · <a href="#démarrage-rapide">Démarrage rapide</a> · <a href="#cli--mcp">CLI &amp; MCP</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0"><strong>Version stable · v3.5.0</strong></a> · <a href="docs/README.md">Guides et exemples</a> · <a href="docs/release/v3.5.1.en.md"><strong>Aperçu de la v3.5.1</strong></a></p>

<!-- topic:product -->

Collez une réponse de chat ou ouvrez un fichier Markdown, TXT ou DOCX. Comparez l’original à l’aperçu, vérifiez les titres, les tableaux et les équations, puis copiez ou exportez le résultat. Le nettoyage et la conversion s’effectuent en local, sans compte, clé d’API ni modèle.

![L'espace Nettoyage du texte de la v3.5.0, avec le texte source et un aperçu structuré du document](assets/screenshots/current/v3-cleanup-light.png)

<!-- topic:toc -->

## Sur cette page

[Nouveautés](#nouveautés-de-la-v350) · [Essayez un tableau sans ligne de séparation](#essayez-un-tableau-sans-ligne-de-séparation) · [Espaces de travail](#espaces-de-travail-principaux) · [Visite guidée](#visite-guidée) · [Bureau ou Web](#bureau-ou-web) · [Téléchargement et installation](#téléchargement-et-installation) · [Démarrage rapide](#démarrage-rapide) · [CLI & MCP](#cli--mcp) · [Confidentialité](#confidentialité-et-priorité-au-local) · [Architecture](#architecture) · [Qualité](#qualité-et-ingénierie) · [FAQ](#questions-fréquentes) · [Contribuer](#contribuer) · [Développeurs](#pour-les-développeurs)

<!-- topic:whats-new -->

**[Aperçu de la v3.5.1](docs/release/v3.5.1.en.md)** · Les mesures avec unités resteront dans la phrase lors de l’export vers Word.

## Nouveautés de la v3.5.0

- L’analyseur de tableaux en Rust rétablit la ligne de séparation dans les cas pris en charge et conserve les barres verticales du code et des formules. La conversion vers Word préserve mieux les cellules fusionnées, les liens et la mise en forme.
- Dans **AI Writing**, travaillez sur un seul volet ou comparez les modifications côte à côte. Dans **Prompt Studio**, partez d’une tâche et d’un modèle de consigne, puis ouvrez les variables et les outils de vérification au besoin.
- Convertissez des fichiers par lots avec `cts` ou connectez un client local avec `cts-mcp`. Ces outils utilisent le même moteur de documents que l’application de bureau.

[v3.5.0 · EN](docs/release/v3.5.0.en.md) · [v3.5.0 · 中文](release-notes.md) · [Journal des modifications](CHANGELOG.md) · [Guide d'utilisation (中文)](docs/USER_GUIDE.md)

<!-- topic:why -->

## Essayez un tableau sans ligne de séparation

Ouvrez [field-notes.md](evaluation/showcase/field-notes.md?plain=1) dans l’espace de conversion, exportez-le en DOCX et comparez-le au [document Word d’exemple](reports/showcase/automation/direct.docx?raw=1). Le tableau compte trois lignes et trois colonnes. Le code `a|b` reste dans une seule cellule. Les deux équations du tableau et la somme qui figure en dessous sont modifiables dans Word.

[Web · DOCX](reports/showcase/web-field-notes.docx?raw=1) · [Desktop · DOCX](reports/showcase/desktop/desktop.docx?raw=1) · [MCP · DOCX](reports/showcase/automation/agent.docx?raw=1) · [Markdown](reports/showcase/web-field-notes.md?plain=1)

<!-- topic:features -->

## Espaces de travail principaux

### Nettoyage du texte

Choisissez le traitement des marqueurs Markdown, des emoji, des libellés d'action fragmentés, des URL isolées, des sauts de paragraphe et des formules. Comparez la source au résultat en vue texte ou en aperçu structuré, puis copiez ou exportez en TXT, Markdown ou DOCX. `Ctrl + Entrée` lance le traitement. Le nettoyage est déterministe et ne demande aucun service d'IA.

### Conversion de fichiers

Dans les deux versions, la file de conversion accepte jusqu’à 100 fichiers. Chaque brouillon est conservé quand vous passez d’un fichier à l’autre. Convertissez entre Markdown, TXT et DOCX, puis consultez l’aperçu et les avertissements. Les anciens fichiers `.doc` nécessitent la version de bureau et LibreOffice installé en local. [Markdown ↔ DOCX](docs/DOCUMENT_CONVERSION.md)

### Rédaction assistée (AI Writing)

- **Outils :** correction, amélioration du style, raccourcissement, extension, réécriture dans un style, traduction, corrections de langue et consigne personnalisée. Les réglages avancés fixent l'intensité, le public, l'objectif, la longueur et la structure de sortie pour chaque outil.
- **Protections :** titres, listes, Markdown, tableaux et noms peuvent être figés pour qu'une réécriture ne les aplatissent pas.
- **Priorité à la sélection :** activez **Traitement du texte sélectionné** pour n'envoyer que ce que vous avez surligné ; l'aperçu de la requête affiche le fournisseur, le modèle et la taille avant confirmation.
- **Revue plutôt qu'écrasement :** les résultats s'affichent dans un volet Résultat distinct, avec les vues Comparer et Différences ; acceptez ou refusez les changements, appliquez-les à la source ou exportez.
- **Un état qui tient :** les brouillons persistent quand vous changez d'espace de travail ; le mode Focus et le séparateur léger partagé gardent les longues sessions lisibles.
- **Web ou bureau :** l'édition, l'organisation et l'export fonctionnent dans le navigateur ; la configuration des modèles et l'inférence sont des fonctions du bureau.

### Atelier de prompts (Prompt Studio)

- **Bibliothèque de ressources :** prompts, modèles, projets, profils, règles, tests et flux de travail, avec recherche, favoris, tri, import et export de packs de ressources.
- **Construction structurée :** partez d'un objectif et laissez l'assistant de démarrage poser les sections Objectif, Déroulé, Exigences et Critères d'acceptation ; 13 types de variables remplissent les espaces réservés à l'assemblage.
- **90 modèles répartis en 9 catégories**

  Agents de programmation (24) · IA générale (8) · Recherche approfondie (10) · Recherche universitaire (10) · Travail multi-agents (10) · Création d’images (8) · Optimisation des jetons et du contexte (7) · Configuration et compétences des agents (9) · Modèles personnalisés (4).

  Par exemple, préparez les étapes de reproduction d’un bogue ou une réponse aux évaluateurs d’un article.
- **Un contexte qui tient :** joignez des fichiers avec plages sélectionnées et résumés, importez le contexte d'un projet, et appliquez profils délégués, règles et nœuds de flux de travail.
- **Budget et optimisation :** estimation de jetons en direct contre un budget par prompt, avec passes d'optimisation déterministes.
- **Tester avant de publier :** revue statique avec constats et correctifs en un clic, règles d'assertion (`contains:`, `json`, `maxLength:`), entrées de test, comparaison avec un second modèle, et température pour les exécutions de modèle.
- **Travaux versionnés :** enregistrez une version, restaurez-la et inspectez les différences champ par champ.
- **Portée honnête :** les modèles préparent des prompts pour Codex, Claude Code ou d'autres agents. CleanText Studio ne les appelle pas, ne les contrôle pas et ne s'intègre pas officiellement à eux.

### Paramètres et gestion des modèles

- **Apparence :** thème système, clair ou sombre ; douze langues d'interface, dont l'arabe de droite à gauche.
- **IA et modèles :** Sur ordinateur, téléchargez séparément Qwen3.5-2B ou Qwen3.5-4B (GGUF) et le moteur llama.cpp. Les modèles fonctionnent sur processeur. Les paramètres indiquent lequel convient à votre matériel.
- **Fournisseurs :** configuration avec votre propre clé pour OpenAI, DeepSeek, Anthropic, Gemini et les points de terminaison compatibles OpenAI, avec URL de base par défaut par fournisseur et restauration des valeurs par défaut.
- Le réglage réseau de l’IA contrôle les téléchargements de modèles et du moteur ainsi que les requêtes aux services distants. La recherche de mises à jour se règle séparément.
- **Stockage :** export et import de la sauvegarde d'espace de travail, vidage du cache.
- **À propos et mises à jour :** version, notes de version, canal de mise à jour (stable ou bêta) et vérification manuelle.

<!-- topic:showcase -->

## Visite guidée

Captures de la version Web en anglais. L’application de bureau utilise la même interface.

| Rédaction assistée | Atelier de prompts |
| --- | --- |
| ![Espace Rédaction assistée (AI Writing) avec les outils de correction, d'amélioration du style, de raccourcissement, d'extension et de réécriture](assets/screenshots/current/v3-ai-writing.png) | ![Tâche, sections et version enregistrée dans Prompt Studio](assets/screenshots/current/v3-prompt-studio.png) |

| Relire un paragraphe avec AI Writing | Nettoyage du texte, thème sombre |
| --- | --- |
| ![Sélection des corrections mot à mot dans AI Writing](assets/screenshots/current/v3-ai-writing-dark.png) | ![Espace Nettoyage du texte en thème sombre](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Autres vues : conversion, réglages, mobile, arabe de droite à gauche</summary>

![Espace Conversion de fichiers, avec la source et l'aperçu du document](assets/screenshots/current/v3-conversion.png)

![Espace Paramètres, avec les réglages d'apparence et de langue](assets/screenshots/current/v3-settings.png)

![Paramètres Web indiquant que les modèles nécessitent l’application de bureau](assets/screenshots/current/v3-model-settings.png)

![CleanText Studio · v3.5.0](assets/screenshots/current/v3-about.png)

![Espace Web dans un navigateur de téléphone](assets/screenshots/current/v3-mobile.png)

![Interface arabe de droite à gauche dans un navigateur de téléphone](assets/screenshots/current/v3-arabic-rtl.png)

</details>

<!-- topic:desktop -->

<!-- topic:web -->

## Bureau ou Web

| Capacité | Bureau | Web |
| --- | --- | --- |
| Nettoyage du texte avec réglages et aperçu | Oui | Oui |
| Entrées et sorties Markdown, TXT, DOCX | Oui | Oui |
| Ancien `.doc` binaire | Oui, avec LibreOffice local | Non |
| Plusieurs fichiers | File d'attente de fichiers (100) | File d'attente de fichiers (100) |
| Taille maximale par fichier | 20 Mio | 20 Mio |
| Tableaux Word et cellules fusionnées | Tableaux natifs et fusions prises en charge | Les structures importées peuvent être normalisées |
| Équations Word | L'OMML pris en charge reste modifiable dans les exports | 3.5 prend en charge un sous-ensemble OMML, sinon texte et avertissement |
| Édition AI Writing, brouillons, revue Diff, export | Oui | Oui |
| Exécutions de modèles pour AI Writing | Oui, avec votre modèle ou votre fournisseur | Non |
| Rédaction et assemblage déterministe dans Prompt Studio | Oui | Oui |
| Tests de prompts avec un second modèle, inférence en direct | Oui | Non |
| Téléchargement et gestion de modèles locaux | Oui | Non |
| Configuration d'un fournisseur cloud (BYOK) | Oui | Non |
| Données d'espace de travail | Stockage local de l'application, survit à une réinstallation (vérifié) | Stockage du navigateur sur cet appareil |
| Presse-papiers et boîtes de dialogue natives | Oui | Les autorisations du navigateur s'appliquent |
| Vérifications de mise à jour et canaux | GitHub Releases · stable / beta | `version.json` |
| Langues et thèmes | 12 ; clair, sombre, système | 12 ; clair, sombre, système |

Le navigateur traite les fichiers en local, dans la limite de 20 Mio par fichier. Vous pouvez modifier vos brouillons, comparer les révisions et rédiger vos consignes. La version de bureau permet d’exécuter un modèle local ou de confirmer l’envoi à votre fournisseur.

<!-- topic:download -->

## Téléchargement et installation

<!-- release:begin -->
**CleanText Studio 3.5.0** · [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.5.0) · [Dernière version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

| Plateforme | Actif | Installation |
| --- | --- | --- |
| Windows x64 | [`CleanText-Studio-v3.5.0-Windows-x64-Setup.exe`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Windows-x64-Setup.exe) | Lancez Setup ; choisissez par utilisateur ou pour tous les utilisateurs ; désinstallez depuis les paramètres Windows |
| macOS Apple Silicon (arm64) | [`CleanText-Studio-v3.5.0-macOS-arm64.dmg`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-macOS-arm64.dmg) | Ouvrez le DMG et glissez l'application dans Applications ; supprimez-la pour désinstaller |
| Linux x86_64 (Ubuntu 24.04) | [`CleanText-Studio-v3.5.0-Linux-x86_64.deb`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Linux-x86_64.deb) | `sudo apt install ./CleanText-Studio-v3.5.0-Linux-x86_64.deb` ; retirez-le avec votre gestionnaire de paquets |
| Archive Web hors ligne | [`CleanText-Studio-v3.5.0-Web.zip`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/CleanText-Studio-v3.5.0-Web.zip) | Décompressez le ZIP et servez les fichiers en HTTP sous `/CleanText-Studio/`. |

**Python 3.12 · CLI & MCP**

[Windows x64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-win_amd64.whl) · [macOS 15+ arm64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-macosx_15_0_arm64.whl) · [Linux x86_64](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/cleantext_studio-3.5.0-py3-none-linux_x86_64.whl)

Les paquets Windows ne sont pas signés. Le paquet macOS est signé ad hoc et non notarié, donc le système peut afficher un avertissement de sécurité. Vérifiez que le téléchargement provient bien de la version officielle et contrôlez son empreinte ; ne désactivez pas les protections du système. Au premier lancement, n'autorisez l'accès réseau que si vous prévoyez de télécharger un modèle ou d'utiliser un fournisseur cloud.

Contrôlez l'intégrité avec [`SHA256SUMS.txt`](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/SHA256SUMS.txt) publié dans la même version. Sous Windows PowerShell :

```powershell
Get-FileHash .\CleanText-Studio-v3.5.0-Windows-x64-Setup.exe -Algorithm SHA256
```

L'empreinte confirme que le fichier correspond à la valeur publiée ; ce n'est pas une signature de code. Consultez le [guide de publication](docs/RELEASE.md).

<!-- topic:getting-started -->

## Démarrage rapide

### Essayer dans le navigateur

1. Ouvrez l'[espace Web de CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). Aucun compte ni clé API n'est nécessaire.
2. Dans la barre latérale, choisissez **Nettoyage du texte** ou **Conversion de fichiers**.
3. Collez du texte, ou ouvrez un fichier Markdown, TXT ou DOCX jusqu'à 20 Mio.
4. Lancez **Nettoyer** ou **Convertir le document**, examinez l'aperçu et les diagnostics, puis copiez ou téléchargez.

Les noms en gras sont les libellés français de l'interface ; l'application s'affiche en douze langues.

### Nettoyer un texte copié depuis un outil d'IA

Ouvrez **Nettoyage du texte**, collez le brouillon, choisissez les règles adaptées à sa source et lancez le nettoyage. Vérifiez titres, listes, URL et formules dans l'aperçu, puis copiez ou exportez. Conservez l'original tant que l'export n'a pas été relu.

### Convertir Markdown en fichier Word modifiable

Dans **Conversion de fichiers**, ajoutez un fichier `.md`, réglez la cible sur DOCX, choisissez un préréglage de structure et convertissez. Relisez le résumé et les avertissements, exportez, puis ouvrez le résultat dans Word ; les tableaux et les équations sont signalés par les diagnostics si quelque chose a été simplifié.

### Relire un paragraphe avec AI Writing

Envoyez le paragraphe sélectionné à AI Writing. Dans le navigateur, partez de l’original et modifiez la copie. Sur ordinateur, vous pouvez aussi demander une correction au modèle. Dans la vue des différences, choisissez les modifications à appliquer au texte source.

### Construire un prompt dans Prompt Studio

Décrivez la tâche, choisissez un modèle de consigne et créez votre prompt. Affichez l’aperçu et lancez l’analyse statique. Enregistrez une version avec `Ctrl+S` ou `⌘S` pour la comparer ou la restaurer depuis l’historique.

### Préparer un contexte de flux agent

Utilisez le préréglage **Markdown pour agents IA** de la Conversion de fichiers pour restructurer les étapes numérotées reconnues tout en préservant les blocs de code, les chemins et les consignes, puis collez le résultat dans votre agent. Le préréglage est déterministe ; il n'appelle ni ne contrôle aucun agent.

### Configurer un modèle (bureau)

Ouvrez **Paramètres → IA et modèles** pour télécharger un modèle Qwen3.5 local (recommandation adaptée au matériel incluse), ou **Fournisseurs** pour ajouter votre propre clé OpenAI, DeepSeek, Anthropic, Gemini ou compatible OpenAI. L'interrupteur réseau régit les deux.

### CLI & MCP

Installez le paquet wheel de votre plateforme dans un environnement virtuel Python 3.12. Ajoutez l’option `mcp` pour le serveur local. L’installeur de bureau n’ajoute pas ces commandes au PATH. Lancez l’exemple à la racine du dépôt avec un nouveau nom de fichier de sortie.

```sh
cts inspect evaluation/showcase/field-notes.md
cts convert evaluation/showcase/field-notes.md -o notes.docx
cts inspect notes.docx
```

[`cts` · `cts-mcp`](docs/AUTOMATION.md) · [`field-notes.md`](evaluation/showcase/field-notes.md) · [`showcase_automation.py`](https://github.com/SiriZhao/CleanText-Studio/blob/v3.5.0/scripts/showcase_automation.py)

<!-- topic:scenarios -->

## Profils et cas d'usage

| Si vous êtes… | Une tâche typique | Un pas utile ensuite |
| --- | --- | --- |
| Nouveau avec les outils de documents | Supprimer les retours à la ligne malvenus d'un copié-collé | Coller le texte, examiner l'aperçu, copier le résultat vérifié |
| Étudiant | Organiser des notes de cours ou de révision | Préserver titres et listes, puis exporter un DOCX modifiable |
| Chercheur | Transférer les équations et tableaux pris en charge vers Word | Convertir sur ordinateur et relire les diagnostics formules/tableaux |
| En bureau | Mettre au propre comptes rendus et rapports | Ouvrir TXT, Markdown ou DOCX et exporter après contrôle de la structure |
| Rédacteur ou éditeur | Faire circuler un brouillon entre formats courants | Comparer l'aperçu du document avant de partager l'export |
| Qui édite avec l'IA | Relire ou réécrire un paragraphe sans risque | Examiner le Diff et accepter les changements sélectivement |
| Ingénieur de prompts | Construire et tester un prompt réutilisable | Lancer la revue statique et les assertions avant la livraison |
| Utilisateur d'agents de code | Préparer consignes de tâche et contexte de projet | Exporter en Markdown pour agents IA et vérifier code et chemins |
| Développeur logiciel | Organiser spécifications et notes de dépôt | Garder titres, liens, listes et blocs de code lisibles |
| Qui fait tourner des modèles locaux | Relire sans envoyer le texte ailleurs | Utiliser Qwen3.5 hors ligne après avoir téléchargé le modèle et son moteur |

<!-- topic:conversion -->

## Matrice des formats

Chaque source prise en charge se convertit vers les cibles listées sur le client indiqué. Le `.doc` binaire est un ancien format Word distinct ; ce n'est pas un autre nom du DOCX.

| Source | Cibles bureau | Cibles Web | Remarques |
| --- | --- | --- | --- |
| Markdown | Markdown, TXT, DOCX | Markdown, TXT, DOCX | Analysé pour l'aperçu structuré et l'export |
| TXT | Markdown, TXT, DOCX | Markdown, TXT, DOCX | La reconnaissance de structure dépend du contenu et du préréglage |
| DOCX | Markdown, TXT, DOCX | Markdown, TXT, DOCX | L'import navigateur peut simplifier les objets propres à Word |
| `.doc` binaire | Markdown, TXT, DOCX avec LibreOffice local | Non pris en charge | Nécessite une installation locale séparée de LibreOffice |

La conversion sur ordinateur s'appuie sur un arbre documentaire structuré. Elle peut préserver les tableaux natifs, les cellules fusionnées compatibles et les équations reconnues ; certains en-têtes, pieds de page, zones de texte, commentaires, champs, notes de bas de page, images, mises en page de tableaux complexes ou formules non prises en charge peuvent ne pas faire l'aller-retour. Aucune paire de formats ne garantit une conversion identique au pixel près.

<!-- topic:examples -->

## Exemples concrets

Le préréglage déterministe Markdown pour agents IA réorganise les étapes numérotées reconnaissables sans réécrire le sens :

```text
1. Objectif du projet
Décrire le public et le périmètre.
2. Contraintes
Ne pas modifier les fichiers source.
```

```markdown
# Objectif du projet
Décrire le public et le périmètre.
## Contraintes
Ne pas modifier les fichiers source.
```

Dans l'Atelier de prompts, un modèle *Corriger un bogue* assemble Objectif, Déroulé, Exigences et Critères d'acceptation à partir de vos variables, joint la plage de code sélectionnée, indique l'estimation de jetons par rapport au budget et exécute des assertions comme `contains:étapes de reproduction` avant la livraison.

<!-- topic:privacy -->

## Confidentialité et priorité au local

- **Fonctionne sur votre appareil par défaut :** nettoyage, aperçu structuré, conversion, assemblage déterministe de prompts, revue statique et exports n'exigent ni compte, ni clé, ni réseau.
- **Le navigateur garde votre fichier dans le navigateur :** le worker Web traite le fichier sélectionné localement ; le parcours n'en téléverse pas le contenu. L'ouverture de la page hébergée contacte malgré tout son hébergeur.
- Vérifiez le fournisseur, le modèle et la sélection avant de confirmer l’envoi. La consigne peut inclure les extraits que vous avez sélectionnés dans les pièces jointes.
- **Les clés restent dans le système :** les clés API vont dans le magasin d'identifiants du système d'exploitation quand il est pris en charge, ou vivent le temps de la session uniquement. Elles ne sont jamais écrites dans les fichiers JSON de réglages.
- **Ce que conservent les fournisseurs cloud** suit leurs conditions et leurs politiques de confidentialité ; la détection de contenu sensible est un effort, pas une garantie, donc relisez le texte avant l'envoi.
- **Les modèles locaux** font l'inférence sur votre machine ; les poids des modèles sont téléchargés séparément, vérifiés par SHA-256 à empreinte épinglée, et restent sous leurs conditions Apache-2.0.
- **Les données vivent en local :** les données d'espace de travail du bureau persistent dans le stockage de l'application (vérifié à travers une réinstallation), celles du Web dans le stockage de ce navigateur. Pas de télémétrie, pas de compte CleanText Studio.

Consultez [confidentialité](docs/PRIVACY.md), [traitement des données par l'IA](docs/AI_PRIVACY.md) et [configuration des API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architecture

Le schéma et les résultats des tests concernent la [v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0).

Les deux versions partagent une interface React et TypeScript. Tauri 2 communique avec le moteur Python via JSON Lines. Dans le navigateur, les workers exécutent l’analyseur de tableaux Rust en WebAssembly. La CLI et le serveur MCP utilisent la bibliothèque native. [Rust · WASM](docs/architecture/structure-core.md)

```mermaid
flowchart LR
    UI[Interface de l'espace de travail React<br/>TypeScript + Vite] --> SHELL{Coquille d'exécution}
    SHELL -->|bureau| TAURI[Hôte Rust Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>nettoyage et conversion dans le navigateur]
    SIDECAR --> MODELS[Modèles locaux via llama.cpp<br/>GGUF avec SHA-256 épinglé]
    SIDECAR --> CLOUD[Fournisseurs BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatibles]
    CLI["cts / cts-mcp"] --> PY["Python"]
    PY --> NATIVE["cts-structure · Rust"]
    SIDECAR --> NATIVE
    WORKERS --> WASM["cts-structure · WebAssembly"]
```

```text
web/src/                 Interface React, workers TypeScript, localisation
web/src-tauri/           Hôte Rust/Tauri 2 pour le bureau
web/src-tauri/python/    Pont JSON Lines vers le sidecar Python
src/cleantext_studio/    Moteur Python : cleaners, document, math, intelligence, llm
engine/                  Rust · cts-structure · WASM
evaluation/              Cas déterministes de l'Atelier de prompts
```

L'application de bureau historique en PySide6 (`python -m cleantext_studio.main`) est l'application v2.x conservée pour la couverture de régression du noyau. Ce n'est pas le point d'entrée de bureau livré en v3.5.0.

<!-- topic:quality -->

## Qualité et ingénierie

[v3.5.0 · CI](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50100053589) · [Web](https://github.com/SiriZhao/CleanText-Studio/actions/runs/50103973285) · [Windows](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-windows-installer-acceptance.json) · [macOS](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-macos-dmg-acceptance.json) · [Linux](https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.5.0/current-linux-deb-acceptance.json)

- Python 3.12 · pytest · Vitest (77) · Playwright (Chromium, Firefox, WebKit, Mobile WebKit)
- Évaluation déterministe de l'Atelier de prompts : 152 cas sur 152 (`evaluation/intelligence_cases.json`). Elle mesure le comportement des règles, pas la qualité de sortie d'un vrai modèle.
- Douze catalogues de traduction avec 929 clés, cohérence des langues d'interface, audits de chaînes visibles, contrôles de comportement de nettoyage figé et revue de sécurité des dépendances, exécutés dans la CI.
- La publication comprend les rapports d’installation pour Windows, macOS et Linux, un manifeste de compilation par plateforme, les sommes SHA-256 et la nomenclature logicielle de la version Web.

<!-- topic:faq -->

## Questions fréquentes

**CleanText Studio est-il gratuit et faut-il un compte ?**

Le projet est sous licence MIT. Ni l'espace Web ni l'application de bureau n'exigent de compte CleanText Studio.

**Faut-il une IA ou une clé API pour nettoyer ou convertir du texte ?**

Non. Le nettoyage, la conversion, l'aperçu et l'assemblage déterministe de prompts fonctionnent sans modèle ni clé.

**Que puis-je exécuter localement sans envoyer le texte nulle part ?**

Tout le nettoyage et toute la conversion, les parcours d'édition et de revue de AI Writing et — sur ordinateur avec un modèle Qwen3.5 téléchargé — la relecture, l'amélioration du style, la réécriture et les exécutions de prompts, interrupteur réseau coupé.

**Quels fournisseurs cloud sont pris en charge ?**

OpenAI, DeepSeek, Anthropic, Gemini et tout point de terminaison compatible OpenAI, chacun avec votre propre clé (BYOK). Le projet ne fournit pas de clés et ne prend pas en charge les factures des fournisseurs.

**Les modèles locaux ont-ils besoin d'un GPU ?**

Sur ordinateur, téléchargez séparément Qwen3.5-2B ou Qwen3.5-4B (GGUF) et le moteur llama.cpp. Les modèles fonctionnent sur processeur. Les paramètres indiquent lequel convient à votre matériel.

**Mes fichiers sont-ils téléversés ?**

Non. Le nettoyage et la conversion s'exécutent localement sur les deux clients. Seule une requête IA confirmée envoie le texte sélectionné au fournisseur que vous avez configuré.

**Peut-il convertir des fichiers Word et des équations ?**

Les deux versions exportent les équations prises en charge sous forme d’objets Word modifiables. La version Web gère une partie du format OMML et conserve les autres expressions en texte avec un avertissement. Vérifiez les documents complexes sur ordinateur.

**Pourquoi le document Word exporté paraît-il différent ?**

Word peut contenir des mises en page et des objets que Markdown ou le convertisseur ne représentent pas. Consultez les diagnostics et les [notes sur les formats](docs/DOCUMENT_CONVERSION.md), puis vérifiez l'export dans un éditeur DOCX.

**Pourquoi mon système avertit-il à propos de l'installateur ?**

Les paquets Windows ne sont pas signés ; le paquet macOS est signé ad hoc et non notarié. Téléchargez depuis la version officielle, vérifiez l'empreinte et suivez les consignes du système, sans désactiver ses protections.

**Comment changer de langue ou de thème, et recevoir les mises à jour ?**

Les **Paramètres** et **À propos et aide** réunissent le thème (système/clair/sombre) et douze langues. Les vérifications de mise à jour du bureau suivent le canal stable ou bêta et pointent vers l'actif correspondant avec son empreinte.

<!-- topic:contribute -->

## Contribuer

Il n'est pas nécessaire d'écrire du code pour aider. Essayez un parcours, partagez un cas d'usage réel, signalez un problème reproductible ou une traduction qui sonne mal — la documentation et la localisation sont aussi des contributions.

1. Consultez les [issues existantes](https://github.com/SiriZhao/CleanText-Studio/issues) et les pull requests ; discutez d'un changement important avant de l'entreprendre.
2. Pour un bogue, indiquez la version de l'application, le système d'exploitation, les étapes de reproduction et le résultat attendu par rapport au résultat observé dans un [rapport de bogue](https://github.com/SiriZhao/CleanText-Studio/issues/new?template=bug_report.yml).
3. Les améliorations de traduction suivent le [guide de traduction](docs/TRANSLATION_GUIDE.md) et le [glossaire](docs/TRANSLATION_GLOSSARY.md) ; laissez inchangés les noms de produit, les formats, les commandes et les URL.
4. Consultez le [guide de contribution](CONTRIBUTING.md) pour corriger un guide, une traduction ou un exemple.

Ne joignez pas de documents privés, de clés API, d'informations personnelles ou de journaux non expurgés aux issues publics. Signalez les vulnérabilités en privé via [SECURITY.md](SECURITY.md). Une [étoile GitHub](https://github.com/SiriZhao/CleanText-Studio) aide d'autres personnes à découvrir le projet.

<!-- topic:developer -->

## Pour les développeurs

> Exécutez les commandes ci-dessous dans [les sources de la v3.5.0](https://github.com/SiriZhao/CleanText-Studio/tree/v3.5.0). Cette branche regroupe les téléchargements, les guides et les exemples. Le développement se poursuit dans un dépôt distinct. Les droits accordés par la licence MIT sont maintenus. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)

L'application de bureau livrée est Tauri 2 (Rust) hébergeant l'espace de travail React/TypeScript, avec un sidecar Python 3.12 relié par JSON Lines. Node.js 24.14.0 et Rust stable sont épinglés par la CI.

Développement Web, depuis `web/` :

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # serveur de développement Vite, mode web
npm run typecheck && npm test && npm run build
npx playwright install chromium firefox webkit
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Développement bureau, depuis la racine du dépôt d'abord, puis `web/` :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]" -c requirements.lock -c requirements-mcp.lock
cd web
rustup target add wasm32-unknown-unknown
npm ci
python src-tauri/build_sidecar.py   # build natif pour votre OS
npm run tauri:dev                    # lancer l'application de bureau
npm run tauri:build                  # empaqueter les installateurs
```

Les constructions Windows du bureau utilisent WebView2 et MSVC ; l'installateur demande Inno Setup. Les vérifications du noyau sont `ruff check .`, `mypy src` et `python -m pytest` ; la CI ajoute les seuils de localisation, de nettoyage figé, de régression de conversion, de sécurité des dépendances et d'empaquetage par plateforme. L'application historique PySide6 (`python -m cleantext_studio.main`) reste disponible pour les tests de régression du noyau, pas comme point d'entrée du produit v3.5.0.

<!-- topic:limitations -->

## Limites connues

- Une conversion sensible à la structure ne garantit ni un aller-retour sans perte ni un rendu identique au pixel près ; relisez les diagnostics et ouvrez les exports importants dans l'application cible.
- La conversion `.doc` sur ordinateur exige une installation locale de LibreOffice.
- Seules les formules compatibles se transforment en équations Word modifiables ; les expressions mal formées ou non prises en charge demandent une relecture.
- Les requêtes cloud dépendent de la disponibilité, des conditions et des tarifs de votre fournisseur.
- Les paquets Windows ne sont pas signés ; le paquet macOS est signé ad hoc et non notarié.
- L'évaluation déterministe de l'Atelier de prompts mesure le comportement des règles, pas la qualité de sortie d'un vrai modèle.

<!-- topic:license -->

## Informations sur le projet

CleanText Studio est distribué sous [licence MIT](LICENSE). Consultez le [journal des modifications](CHANGELOG.md) pour l'historique du projet, la [politique de sécurité](SECURITY.md) pour les signalements de vulnérabilités, les [licences tierces](THIRD_PARTY_LICENSES.md) et les [mentions](THIRD_PARTY_NOTICES.md) pour l'attribution des dépendances, et les [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) pour les constructions publiées. Les poids des modèles sont sous licence Apache-2.0 et téléchargés séparément. Mainteneur : SiriZhao. Les rapports de bogue ciblés, les améliorations de documentation et les contributions de localisation sont bienvenus.
