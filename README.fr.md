<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Un espace de travail open source, fonctionnant d'abord en local, pour le texte, les documents, la rédaction assistée par IA et l'ingénierie de prompts.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिन्दी</a></p>

<p align="center">
  <a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="État de l'intégration continue"></a>
  <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest"><img src="https://img.shields.io/github/v/release/SiriZhao/CleanText-Studio" alt="Dernière version publiée"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/SiriZhao/CleanText-Studio" alt="Licence MIT"></a>
</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Ouvrir l'espace Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Télécharger l'application de bureau</a> · <a href="docs/USER_GUIDE.md">Guide d'utilisation</a></p>

<!-- release:begin -->
**CleanText Studio v3.1.0-rc.1 candidat**

Restaurez les tableaux sans séparateur et exportez les équations prises en charge au format Word modifiable. Le code source ajoute un analyseur Rust/WASM commun, une CLI et un serveur MCP local. Les téléchargements concernent la version v3.0.0.

[CLI / MCP](docs/AUTOMATION.md) · [Showcase](docs/showcase.md) · [Rust / WASM](docs/architecture/structure-core.md)

**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) · [Dernière version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->

![L'espace Nettoyage du texte de la v3.0.0, avec le texte source et un aperçu structuré du document](assets/screenshots/current/v3-cleanup-light.png)

CleanText Studio transforme le texte collé et les documents de travail en fichiers Markdown, TXT et Word propres et structurés, puis va plus loin qu'un simple nettoyeur. Cinq espaces de travail connectés s'exécutent sur votre machine : **Nettoyage du texte** avec contrôle des règles et revue côte à côte, **Conversion de fichiers** qui préserve les tableaux et les équations Word, **Rédaction assistée (AI Writing)** avec relecture, amélioration du style, réécriture et revue des changements par diff, **Atelier de prompts (Prompt Studio)** pour construire, tester et versionner des prompts structurés, et **Paramètres** avec **À propos et aide** pour les modèles, fournisseurs, langues, thèmes, stockage et mises à jour.

Les requêtes cloud n'ont lieu que lorsque vous configurez votre propre fournisseur et confirmez chaque envoi. Les parcours de base n'exigent ni compte, ni clé API, ni téléchargement de modèle.

[**ESSAYER DANS LE NAVIGATEUR**](https://sirizhao.github.io/CleanText-Studio/) · [**TÉLÉCHARGER L'APPLICATION DE BUREAU**](https://github.com/SiriZhao/CleanText-Studio/releases/latest) · [Lire le guide d'utilisation](docs/USER_GUIDE.md)

Si CleanText Studio vous aide dans votre travail, [ajoutez une étoile au projet](https://github.com/SiriZhao/CleanText-Studio) pour que d'autres personnes puissent le découvrir.

<!-- topic:toc -->

## Sur cette page

[Nouveautés](#nouveautés-de-la-v300) · [Espaces de travail](#espaces-de-travail-principaux) · [Visite guidée](#visite-guidée) · [Bureau ou Web](#bureau-ou-web) · [Téléchargement et installation](#téléchargement-et-installation) · [Démarrage rapide](#démarrage-rapide) · [Confidentialité](#confidentialité-et-priorité-au-local) · [Architecture](#architecture) · [Qualité](#qualité-et-ingénierie) · [FAQ](#questions-fréquentes) · [Contribuer](#contribuer) · [Développeurs](#pour-les-développeurs)

<!-- topic:whats-new -->

## Nouveautés de la v3.0.0

La v3.0.0 construit le produit de rédaction assistée par IA et d'ingénierie de prompts sur la coquille d'espaces de travail introduite en 2.5.5. Ajouts vérifiés :

- **AI Writing (Rédaction assistée)** — correction, amélioration du style, raccourcissement, extension, réécriture dans un style, traduction et consignes personnalisées, avec des réglages par outil, des protections de contenu, un traitement limité à la sélection et une revue Diff avant que les changements n'atteignent votre texte.
- **Prompt Studio (Atelier de prompts)** — un atelier de prompts structurés : 90 modèles intégrés dans neuf catégories, sections et variables, pièces jointes avec plages sélectionnées, budget de jetons, revue statique, assertions, comparaison avec un second modèle, révisions, et import/export des ressources.
- **Gestion locale des modèles** — recommandations adaptées au matériel, téléchargements GGUF Qwen3.5-2B et Qwen3.5-4B avec vérification SHA-256 à empreinte épinglée, progression et annulation, répertoire de stockage au choix, et inférence via le moteur llama.cpp inclus.
- **Fournisseurs cloud, BYOK** — OpenAI, DeepSeek, Anthropic, Gemini et tout point de terminaison compatible OpenAI. Les clés résident dans le magasin d'identifiants du système d'exploitation ou dans la session en cours, jamais dans les fichiers de réglages.
- **Un seul interrupteur pour tout l'accès réseau** — couper le réglage réseau arrête les téléchargements de modèles et toutes les requêtes cloud.
- **Canaux de mise à jour** — vérifications stable et bêta auprès de GitHub Releases, avec l'actif correspondant à la plateforme et son empreinte.
- **Une coquille d'espace de travail plus légère** — le séparateur fin partagé entre volets redimensionnables, les brouillons conservés lors des changements d'espace de travail, et la persistance de l'Atelier de prompts qui survit à une réinstallation (vérifiée dans les preuves d'acceptation Windows).
- **Publication sur trois plateformes** — installateur Windows x64, DMG macOS arm64 et DEB Linux x86_64 avec une archive Web hors ligne, chacun portant un manifeste de construction et couvert par l'acceptation native installation/lancement/mise à niveau/désinstallation dans la CI.

<!-- topic:why -->

## Pourquoi cette approche

Un texte copié depuis un navigateur, une conversation ou un outil d'IA arrive avec des retours à la ligne cassés, des marqueurs Markdown parasites et des listes incohérentes. Dans Word, un titre, une cellule de tableau ou une équation est plus qu'une suite de caractères, et un simple rechercher-remplacer ne distingue pas de façon fiable la structure utile du bruit de mise en forme. CleanText Studio modélise le document : titres, listes, tableaux, liens, code et formules prises en charge restent visibles dans l'aperçu, survivent à la conversion quand le format le permet, et ressortent sous forme de tableaux Word natifs et d'équations OMML modifiables.

La même lecture structurelle accompagne le travail avec l'IA. Les requêtes d'écriture montrent ce qui sera envoyé et rendent les résultats sous forme de diffs consultables. Les prompts sont assemblés à partir de sections, de variables et de contexte sélectionné, avec un budget de jetons visible. Rien ne quitte l'appareil tant que vous n'avez pas configuré un fournisseur et confirmé la requête.

<!-- topic:features -->

## Espaces de travail principaux

### Nettoyage du texte

Choisissez le traitement des marqueurs Markdown, des emoji, des libellés d'action fragmentés, des URL isolées, des sauts de paragraphe et des formules. Comparez la source au résultat en vue texte ou en aperçu structuré, puis copiez ou exportez en TXT, Markdown ou DOCX. `Ctrl + Entrée` lance le traitement. Le nettoyage est déterministe et ne demande aucun service d'IA.

### Conversion de fichiers

Markdown, TXT et DOCX se convertissent dans toutes les directions sur les deux clients. Le bureau ajoute la file de fichiers, l'ancien `.doc` binaire via un pont local vers LibreOffice, les tableaux Word natifs avec cellules fusionnées prises en charge, et les équations reconnues de type LaTeX ou OMML exportées comme équations Word modifiables. Les diagnostics signalent le contenu à contrôler ; la conversion ne promet jamais une mise en page identique au pixel près. Détails dans le [guide de conversion](docs/DOCUMENT_CONVERSION.md).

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
- **90 modèles intégrés en neuf catégories :** programmation (implémenter une fonctionnalité, corriger un bogue, architecture et refontes, changements d'API, migrations de base de données, revue de code, revue de sécurité), académique, recherche, assistant, consignes de génération d'images, flux multi-étapes, optimisation de jetons, configuration et personnalisé.
- **Un contexte qui tient :** joignez des fichiers avec plages sélectionnées et résumés, importez le contexte d'un projet, et appliquez profils délégués, règles et nœuds de flux de travail.
- **Budget et optimisation :** estimation de jetons en direct contre un budget par prompt, avec passes d'optimisation déterministes.
- **Tester avant de publier :** revue statique avec constats et correctifs en un clic, règles d'assertion (`contains:`, `json`, `maxLength:`), entrées de test, comparaison avec un second modèle, et température pour les exécutions de modèle.
- **Travaux versionnés :** enregistrez une version, restaurez-la et inspectez les différences champ par champ.
- **Portée honnête :** les modèles préparent des prompts pour Codex, Claude Code ou d'autres agents. CleanText Studio ne les appelle pas, ne les contrôle pas et ne s'intègre pas officiellement à eux.

### Paramètres et gestion des modèles

- **Apparence :** thème système, clair ou sombre ; douze langues d'interface, dont l'arabe de droite à gauche.
- **IA et modèles :** résumé du matériel et niveau recommandé ; téléchargements GGUF Q4_K_M Qwen3.5-2B (environ 1,4 Go) et Qwen3.5-4B (environ 3,0 Go) avec progression, annulation et vérification SHA-256 ; répertoire de modèles au choix ; modèle par défaut.
- **Fournisseurs :** configuration avec votre propre clé pour OpenAI, DeepSeek, Anthropic, Gemini et les points de terminaison compatibles OpenAI, avec URL de base par défaut par fournisseur et restauration des valeurs par défaut.
- **Confidentialité :** un interrupteur réseau qui régit les téléchargements de modèles et toutes les requêtes cloud, plus des repères sur la frontière des données.
- **Stockage :** export et import de la sauvegarde d'espace de travail, vidage du cache.
- **À propos et mises à jour :** version, notes de version, canal de mise à jour (stable ou bêta) et vérification manuelle.

<!-- topic:showcase -->

## Visite guidée

Captures réalisées depuis l'espace de travail v3.0.0 livré (compilation Web ; l'application de bureau utilise la même interface).

| Rédaction assistée | Atelier de prompts |
| --- | --- |
| ![Espace Rédaction assistée (AI Writing) avec les outils de correction, d'amélioration du style, de raccourcissement, d'extension et de réécriture](assets/screenshots/current/v3-ai-writing.png) | ![Bibliothèque de ressources de l'Atelier de prompts (Prompt Studio), avec sections structurées, budget de jetons et température](assets/screenshots/current/v3-prompt-studio.png) |

| Gestion des modèles | Nettoyage du texte, thème sombre |
| --- | --- |
| ![Gestion des modèles avec téléchargements de modèles locaux et réglages des fournisseurs](assets/screenshots/current/v3-model-settings.png) | ![Espace Nettoyage du texte en thème sombre](assets/screenshots/current/v3-cleanup-dark.png) |

<details>
<summary>Autres vues : conversion, réglages, mobile, arabe de droite à gauche</summary>

![Espace Conversion de fichiers, avec la source et l'aperçu du document](assets/screenshots/current/v3-conversion.png)

![Espace Paramètres, avec les réglages d'apparence et de langue](assets/screenshots/current/v3-settings.png)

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
| Plusieurs fichiers | File d'attente de fichiers | Un fichier à la fois |
| Taille maximale par fichier | Selon les ressources du système | 20 MiB |
| Tableaux Word et cellules fusionnées | Tableaux natifs et fusions prises en charge | Les structures importées peuvent être normalisées |
| Équations Word | L'OMML pris en charge reste modifiable dans les exports | 3.1 RC prend en charge un sous-ensemble OMML, sinon texte et avertissement |
| Édition AI Writing, brouillons, revue Diff, export | Oui | Oui |
| Exécutions de modèles pour AI Writing | Oui, avec votre modèle ou votre fournisseur | Non |
| Rédaction et assemblage déterministe dans Prompt Studio | Oui | Oui |
| Tests de prompts avec un second modèle, inférence en direct | Oui | Non |
| Téléchargement et gestion de modèles locaux | Oui | Non |
| Configuration d'un fournisseur cloud (BYOK) | Oui | Non |
| Données d'espace de travail | Stockage local de l'application, survit à une réinstallation (vérifié) | Stockage du navigateur sur cet appareil |
| Presse-papiers et boîtes de dialogue natives | Oui | Les autorisations du navigateur s'appliquent |
| Vérifications de mise à jour et canaux | Oui | Déployé par le mainteneur |
| Langues et thèmes | 12 ; clair, sombre, système | 12 ; clair, sombre, système |

Le client Web est une application statique : son worker traite le fichier sélectionné dans le navigateur, et les parcours de nettoyage et de conversion n'en téléversent pas le contenu. L'ouverture de la page hébergée contacte malgré tout son hébergeur, et le fonctionnement hors ligne n'est pas garanti. Choisissez Web pour une tâche rapide sur un seul fichier ; choisissez le bureau pour les files de fichiers, l'ancien `.doc`, une fidélité Word plus complète, les modèles et l'inférence.

<!-- topic:download -->

## Téléchargement et installation

La [version v3.0.0](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v3.0.0) ne publie que des installateurs standards :

| Plateforme | Actif | Installation |
| --- | --- | --- |
| Windows x64 | `CleanText-Studio-v3.0.0-Windows-x64-Setup.exe` | Lancez Setup ; choisissez par utilisateur ou pour tous les utilisateurs ; désinstallez depuis les paramètres Windows |
| macOS Apple Silicon (arm64) | `CleanText-Studio-v3.0.0-macOS-arm64.dmg` | Ouvrez le DMG et glissez l'application dans Applications ; supprimez-la pour désinstaller |
| Linux x86_64 (Ubuntu 24.04) | `CleanText-Studio-v3.0.0-Linux-x86_64.deb` | `sudo apt install ./CleanText-Studio-v3.0.0-Linux-x86_64.deb` ; retirez-le avec votre gestionnaire de paquets |
| Archive Web hors ligne | `CleanText-Studio-v3.0.0-Web.zip` | Décompressez et servez les fichiers statiques en local |

À partir de la v3.0.0, la distribution de bureau n'inclut plus les paquets portables ZIP, ZIP macOS ni tar.gz Linux ; les versions antérieures restent dans l'[historique des versions](https://github.com/SiriZhao/CleanText-Studio/releases). Chaque paquet contient un `BUILD_MANIFEST.json` avec son commit et son étiquette source exacts.

Les paquets Windows ne sont pas signés. Le paquet macOS est signé ad hoc et non notarié, donc le système peut afficher un avertissement de sécurité. Vérifiez que le téléchargement provient bien de la version officielle et contrôlez son empreinte ; ne désactivez pas les protections du système. Au premier lancement, n'autorisez l'accès réseau que si vous prévoyez de télécharger un modèle ou d'utiliser un fournisseur cloud.

Contrôlez l'intégrité avec `SHA256SUMS.txt` publié dans la même version. Sous Windows PowerShell :

```powershell
Get-FileHash .\CleanText-Studio-v3.0.0-Windows-x64-Setup.exe -Algorithm SHA256
```

L'empreinte confirme que le fichier correspond à la valeur publiée ; ce n'est pas une signature de code. Consultez le [guide de publication](docs/RELEASE.md).

<!-- topic:getting-started -->

## Démarrage rapide

### Essayer dans le navigateur

1. Ouvrez l'[espace Web de CleanText Studio](https://sirizhao.github.io/CleanText-Studio/). Aucun compte ni clé API n'est nécessaire.
2. Dans la barre latérale, choisissez **Nettoyage du texte** ou **Conversion de fichiers**.
3. Collez du texte, ou ouvrez un fichier Markdown, TXT ou DOCX jusqu'à 20 MiB.
4. Lancez **Nettoyer** ou **Convertir le document**, examinez l'aperçu et les diagnostics, puis copiez ou téléchargez.

Les noms en gras sont les libellés français de l'interface ; l'application s'affiche en douze langues.

### Nettoyer un texte copié depuis un outil d'IA

Ouvrez **Nettoyage du texte**, collez le brouillon, choisissez les règles adaptées à sa source et lancez le nettoyage. Vérifiez titres, listes, URL et formules dans l'aperçu, puis copiez ou exportez. Conservez l'original tant que l'export n'a pas été relu.

### Convertir Markdown en fichier Word modifiable

Dans **Conversion de fichiers**, ajoutez un fichier `.md`, réglez la cible sur DOCX, choisissez un préréglage de structure et convertissez. Relisez le résumé et les avertissements, exportez, puis ouvrez le résultat dans Word ; les tableaux et les équations sont signalés par les diagnostics si quelque chose a été simplifié.

### Se relire avec AI Writing

Sélectionnez du texte dans **Rédaction assistée**, activez **Traitement du texte sélectionné**, choisissez **Corriger** et lancez la génération. Sur ordinateur, avec un modèle configuré, l'aperçu de la requête montre ce qui sera envoyé ; confirmez, puis examinez le résultat dans la vue Différences et n'appliquez que ce que vous acceptez.

### Construire un prompt dans Prompt Studio

Choisissez un modèle (par exemple *Corriger un bogue* en programmation), remplissez l'objectif et les variables, joignez la plage de code concernée, comparez l'estimation de jetons au budget, lancez la revue statique, puis exportez le prompt assemblé. Enregistrez des versions à mesure que le prompt évolue.

### Préparer un contexte de flux agent

Utilisez le préréglage **Markdown pour agents IA** de la Conversion de fichiers pour restructurer les étapes numérotées reconnues tout en préservant les blocs de code, les chemins et les consignes, puis collez le résultat dans votre agent. Le préréglage est déterministe ; il n'appelle ni ne contrôle aucun agent.

### Configurer un modèle (bureau)

Ouvrez **Paramètres → IA et modèles** pour télécharger un modèle Qwen3.5 local (recommandation adaptée au matériel incluse), ou **Fournisseurs** pour ajouter votre propre clé OpenAI, DeepSeek, Anthropic, Gemini ou compatible OpenAI. L'interrupteur réseau régit les deux.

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
| Qui fait tourner des modèles locaux | Relire sans envoyer le texte ailleurs | Télécharger Qwen3.5 sur ordinateur et laisser l'interrupteur réseau coupé |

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

Une simple liste d'actions reste une liste. Pour une formule prise en charge comme `$x^2 + y^2 = z^2$`, le parcours DOCX du bureau peut exporter une équation Word modifiable ; la sortie Web représente les formules en texte.

Dans l'Atelier de prompts, un modèle *Corriger un bogue* assemble Objectif, Déroulé, Exigences et Critères d'acceptation à partir de vos variables, joint la plage de code sélectionnée, indique l'estimation de jetons par rapport au budget et exécute des assertions comme `contains:étapes de reproduction` avant la livraison.

<!-- topic:privacy -->

## Confidentialité et priorité au local

- **Fonctionne sur votre appareil par défaut :** nettoyage, aperçu structuré, conversion, assemblage déterministe de prompts, revue statique et exports n'exigent ni compte, ni clé, ni réseau.
- **Le navigateur garde votre fichier dans le navigateur :** le worker Web traite le fichier sélectionné localement ; le parcours n'en téléverse pas le contenu. L'ouverture de la page hébergée contacte malgré tout son hébergeur.
- **Le réseau est un choix explicite :** l'interrupteur réseau du bureau régit les téléchargements de modèles et toutes les requêtes cloud. Une requête vers un fournisseur affiche le texte sélectionné, le fournisseur, le modèle et la taille, et n'envoie rien avant votre confirmation.
- **Les clés restent dans le système :** les clés API vont dans le magasin d'identifiants du système d'exploitation quand il est pris en charge, ou vivent le temps de la session uniquement. Elles ne sont jamais écrites dans les fichiers JSON de réglages.
- **Ce que conservent les fournisseurs cloud** suit leurs conditions et leurs politiques de confidentialité ; la détection de contenu sensible est un effort, pas une garantie, donc relisez le texte avant l'envoi.
- **Les modèles locaux** font l'inférence sur votre machine ; les poids des modèles sont téléchargés séparément, vérifiés par SHA-256 à empreinte épinglée, et restent sous leurs conditions Apache-2.0.
- **Les données vivent en local :** les données d'espace de travail du bureau persistent dans le stockage de l'application (vérifié à travers une réinstallation), celles du Web dans le stockage de ce navigateur. Pas de télémétrie, pas de compte CleanText Studio.

Consultez [confidentialité](docs/PRIVACY.md), [traitement des données par l'IA](docs/AI_PRIVACY.md) et [configuration des API](docs/API_CONFIGURATION.md).

<!-- topic:architecture -->

## Architecture

Une seule interface React d'espace de travail tourne dans les deux coquilles. L'application de bureau l'intègre dans Tauri 2 et rejoint le moteur Python via un hôte Rust et un sidecar JSON Lines. Le client Web exécute le nettoyage et les conversions prises en charge dans des workers TypeScript du navigateur.

```mermaid
flowchart LR
    UI[Interface de l'espace de travail React<br/>TypeScript + Vite] --> SHELL{Coquille d'exécution}
    SHELL -->|bureau| TAURI[Hôte Rust Tauri 2]
    TAURI -->|JSON Lines| SIDECAR[Sidecar Python 3.12<br/>cleaners · document · math · intelligence · llm]
    SHELL -->|web| WORKERS[Web Workers<br/>nettoyage et conversion dans le navigateur]
    SIDECAR --> MODELS[Modèles locaux via llama.cpp<br/>GGUF avec SHA-256 épinglé]
    SIDECAR --> CLOUD[Fournisseurs BYOK<br/>OpenAI · DeepSeek · Anthropic · Gemini · compatibles]
```

```text
web/src/                 Interface React, workers TypeScript, localisation
web/src-tauri/           Hôte Rust/Tauri 2 pour le bureau
web/src-tauri/python/    Pont JSON Lines vers le sidecar Python
src/cleantext_studio/    Moteur Python : cleaners, document, math, intelligence, llm
evaluation/              Cas déterministes de l'Atelier de prompts
```

L'application de bureau historique en PySide6 (`python -m cleantext_studio.main`) est l'application v2.x conservée pour la couverture de régression du noyau. Ce n'est pas le point d'entrée de bureau livré en v3.0.0.

<!-- topic:quality -->

## Qualité et ingénierie

Les chiffres ci-dessous proviennent du pipeline de publication de la v3.0.0 :

- La suite Python passe avec 91,5 % de couverture sur les modules du moteur sous seuil (90 % requis) ; 55 cas Vitest ; tests de bout en bout Playwright sur Chromium, Firefox et WebKit, y compris sur des vues mobiles.
- Évaluation déterministe de l'Atelier de prompts : 152 cas sur 152 (`evaluation/intelligence_cases.json`). Elle mesure le comportement des règles, pas la qualité de sortie d'un vrai modèle.
- Douze catalogues de traduction avec 897 clés, cohérence des langues d'interface, audits de chaînes visibles, contrôles de comportement de nettoyage figé et revue de sécurité des dépendances, exécutés dans la CI.
- Acceptation native sur de vraies machines d'exécution : Windows (installation neuve, chemins personnalisés et avec espaces, récupération sous chemin protégé, mise à niveau depuis une charge 2.5.5 vérifiée par empreinte, lancement et test rapide, désinstallation, réinstallation, persistance IndexedDB), macOS arm64 (installation DMG, contrôles d'architecture, test rapide, conservation des données) et Ubuntu 24.04 (installation DEB, test rapide, conservation des données). Les preuves JSON accompagnent la version publiée.
- Chaque actif publié porte un `BUILD_MANIFEST.json` (commit, étiquette, hôte, état de l'arbre) ; `SHA256SUMS.txt` couvre l'ensemble des actifs et l'archive Web inclut un SBOM CycloneDX.

La couverture et l'évaluation déterministe sont des seuils sur les surfaces testées, pas une affirmation sur la qualité globale du produit ni sur le comportement des modèles.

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

Les modèles GGUF Q4_K_M Qwen3.5-2B/4B fournis fonctionnent sur CPU via llama.cpp ; les Réglages affichent le matériel détecté et recommandent un niveau. Les autres fichiers de modèle ne sont pas gérés par l'application.

**Mes fichiers sont-ils téléversés ?**

Non. Le nettoyage et la conversion s'exécutent localement sur les deux clients. Seule une requête IA confirmée envoie le texte sélectionné au fournisseur que vous avez configuré.

**Peut-il convertir des fichiers Word et des équations ?**

DOCX est pris en charge sur les deux clients avec des fidélités différentes. Le bureau peut préserver la structure prise en charge et exporter les équations reconnues en équations Word modifiables ; Web peut simplifier les objets Word et produit du texte pour les formules. Le `.doc` binaire exige le bureau et LibreOffice local.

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
4. Les développeurs peuvent créer un fork, une branche, ajouter des tests et ouvrir une pull request ; lisez [CONTRIBUTING.md](CONTRIBUTING.md) et le [guide de développement](docs/DEVELOPMENT.md).

Ne joignez pas de documents privés, de clés API, d'informations personnelles ou de journaux non expurgés aux issues publics. Signalez les vulnérabilités en privé via [SECURITY.md](SECURITY.md). Une [étoile GitHub](https://github.com/SiriZhao/CleanText-Studio) aide d'autres personnes à découvrir le projet.

<!-- topic:developer -->

## Pour les développeurs

L'application de bureau livrée est Tauri 2 (Rust) hébergeant l'espace de travail React/TypeScript, avec un sidecar Python 3.12 relié par JSON Lines. Node.js 24.14.0 et Rust stable sont épinglés par la CI.

Développement Web, depuis `web/` :

```sh
rustup target add wasm32-unknown-unknown
npm ci
npm run dev        # serveur de développement Vite, mode web
npm run typecheck && npm test && npm run build
npm run e2e        # Playwright, Chromium/Firefox/WebKit
```

Développement bureau, depuis la racine du dépôt d'abord, puis `web/` :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd web
python src-tauri/build_sidecar.py   # build natif pour votre OS
npm run tauri:dev                    # lancer l'application de bureau
npm run tauri:build                  # empaqueter les installateurs
```

Les constructions Windows du bureau utilisent WebView2 et MSVC ; l'installateur demande Inno Setup. Les vérifications du noyau sont `ruff check .`, `mypy src` et `python -m pytest` ; la CI ajoute les seuils de localisation, de nettoyage figé, de régression de conversion, de sécurité des dépendances et d'empaquetage par plateforme. L'application historique PySide6 (`python -m cleantext_studio.main`) reste disponible pour les tests de régression du noyau, pas comme point d'entrée du produit v3.0.0.

<!-- topic:limitations -->

## Limites connues

- Une conversion sensible à la structure ne garantit ni un aller-retour sans perte ni un rendu identique au pixel près ; relisez les diagnostics et ouvrez les exports importants dans l'application cible.
- Web traite un fichier à la fois dans une limite de 20 MiB, sans `.doc`, sans gestion de modèles et sans inférence.
- L'import DOCX sur Web peut simplifier les objets Word ; la sortie des formules est du texte, pas de l'OMML modifiable.
- La conversion `.doc` sur ordinateur exige une installation locale de LibreOffice.
- Seules les formules compatibles se transforment en équations Word modifiables ; les expressions mal formées ou non prises en charge demandent une relecture.
- L'inférence locale couvre les modèles GGUF Qwen3.5-2B/4B fournis via le moteur llama.cpp épinglé ; les autres fichiers de modèle ne sont pas gérés.
- Les requêtes cloud dépendent de la disponibilité, des conditions et des tarifs de votre fournisseur.
- Les paquets Windows ne sont pas signés ; le paquet macOS est signé ad hoc et non notarié.
- L'évaluation déterministe de l'Atelier de prompts mesure le comportement des règles, pas la qualité de sortie d'un vrai modèle.

<!-- topic:license -->

## Informations sur le projet

CleanText Studio est distribué sous [licence MIT](LICENSE). Consultez le [journal des modifications](CHANGELOG.md) pour l'historique du projet, la [politique de sécurité](SECURITY.md) pour les signalements de vulnérabilités, les [licences tierces](THIRD_PARTY_LICENSES.md) et les [mentions](THIRD_PARTY_NOTICES.md) pour l'attribution des dépendances, et les [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases) pour les constructions publiées. Les poids des modèles sont sous licence Apache-2.0 et téléchargés séparément. Mainteneur : SiriZhao. Les rapports de bogue ciblés, les améliorations de documentation et les contributions de localisation sont bienvenus.
