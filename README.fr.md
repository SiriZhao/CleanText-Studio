<p align="center"><img src="assets/logo/cleantext-studio.png" width="88" alt="Logo de CleanText Studio"></p>

<h1 align="center">CleanText Studio</h1>

<p align="center"><strong>Un espace de travail open source pour les documents et Markdown, conçu pour les personnes et les agents IA.</strong></p>

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a> | <a href="README.fr.md">Français</a> | <a href="README.de.md">Deutsch</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.ru.md">Русский</a> | <a href="README.ar.md">العربية</a> | <a href="README.hi.md">हिंदी</a></p>

<p align="center"><a href="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml"><img src="https://github.com/SiriZhao/CleanText-Studio/actions/workflows/ci.yml/badge.svg" alt="CI"></a> · <a href="LICENSE">Licence MIT</a> · Python 3.12 · Windows · macOS · Linux</p>

<p align="center"><a href="https://sirizhao.github.io/CleanText-Studio/">Ouvrir l’espace Web</a> · <a href="https://github.com/SiriZhao/CleanText-Studio/releases/latest">Télécharger la version bureau</a> · <a href="docs/USER_GUIDE.md">Guide utilisateur</a></p>

<!-- release:begin -->
**CleanText Studio 2.5.5** · [v2.5.5-r1](https://github.com/SiriZhao/CleanText-Studio/releases/tag/v2.5.5-r1) · [Dernière version](https://github.com/SiriZhao/CleanText-Studio/releases/latest)
<!-- release:end -->

<!-- topic:product -->
![Espace de travail bureau de CleanText Studio](assets/screenshots/current/locale-main-fr.png)

CleanText Studio transforme les textes copiés et les documents de travail en fichiers Markdown, TXT et Word clairs et structurés. L’application bureau propose le nettoyage et la conversion complets ; la version Web traite et exporte les fichiers localement dans le navigateur.

<!-- topic:why -->
## Pourquoi choisir CleanText Studio

- Nettoyez des textes copiés ou des brouillons générés par IA tout en conservant les titres, listes, tableaux, blocs de code, liens et formules prises en charge.
- Convertissez Markdown, TXT et DOCX, consultez les diagnostics et utilisez le mode Agent-ready Markdown pour préserver les consignes et le code.
- Vérifiez le résultat avant l’export. L’application bureau ouvre aussi les anciens fichiers binaires DOC avec LibreOffice installé localement.

<!-- topic:features -->
## Fonctionnalités

- **Nettoyage de texte :** choisissez le traitement des marqueurs Markdown, des paragraphes, des URL et des libellés d’action fragmentés.
- **Structure documentaire :** un arbre commun conserve titres, listes, tableaux, cellules fusionnées, liens et formules Word prises en charge dans l’aperçu et l’export.
- **Conversion :** entrées et sorties Markdown, TXT et DOCX. Les formules prises en charge peuvent devenir des équations Word modifiables. Les éléments susceptibles d’être simplifiés sont signalés et peuvent nécessiter une vérification.
- **Amélioration IA facultative :** configurez un fournisseur avec votre propre clé et examinez le contenu avant l’envoi. Une suggestion IA ne remplace pas automatiquement le résultat local.
- **Interface :** douze langues, dont l’arabe RTL, et thèmes clair, sombre ou selon le système.

<!-- topic:desktop -->
<!-- topic:web -->
## Bureau et Web

| Fonction | Bureau | Web |
| --- | --- | --- |
| Entrée et sortie | Markdown, TXT, DOCX | Markdown, TXT, DOCX |
| `.doc` binaire | LibreOffice local requis | Non pris en charge |
| Conversion par lots | File de fichiers | Un fichier à la fois |
| Nettoyage | Complet et structuré | Parcours de nettoyage dans le navigateur |
| Limite de fichier | Selon les ressources disponibles | 20 Mio par fichier |
| Structure Word | Tableaux natifs, cellules fusionnées et formules OMML prises en charge | Certains objets Word peuvent être simplifiés ; les formules sont représentées en texte |
| Amélioration IA | Fournisseur BYOK facultatif | Indisponible |
| Langues et thèmes | 12 langues ; clair, sombre, système | 12 langues ; clair, sombre, système |

La version Web traite les documents dans un Web Worker du navigateur et ne les téléverse pas. Consultez le [guide de conversion](docs/DOCUMENT_CONVERSION.md) pour connaître les formats et leurs limites.

<!-- topic:download -->
## Téléchargement et démarrage rapide

Utilisez l’[espace Web](https://sirizhao.github.io/CleanText-Studio/) sans installation. Les versions bureau sont disponibles sur [GitHub Releases](https://github.com/SiriZhao/CleanText-Studio/releases/latest) :

- Installateur Windows x64 et ZIP portable
- ZIP macOS Apple Silicon
- tar.gz Linux x86_64
- ZIP Web utilisable hors ligne

La version **v2.5.5-r1** fournit des paquets révisés ; la version de l’application reste **2.5.5**. Ces fichiers sont distincts de ceux de la balise initiale `v2.5.5`. Téléchargez `SHA256SUMS.txt` depuis la même version et comparez l’empreinte. Les paquets Windows ne sont pas signés ; ceux de macOS ne sont ni signés ni notariés.

Pour développer depuis les sources, utilisez Python 3.12 :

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
## Confidentialité

Le nettoyage et la conversion s’exécutent localement. Les fichiers de la version Web restent dans le navigateur. L’amélioration IA facultative sur ordinateur n’envoie le texte choisi au fournisseur configuré qu’après examen et confirmation de la demande. Le traitement ultérieur dépend des règles de ce fournisseur. Lorsque la plateforme le permet, les clés API sont conservées dans le trousseau de l’OS ; elles peuvent aussi rester limitées à la session. Elles ne sont pas écrites dans le JSON de configuration ordinaire. Consultez [IA et confidentialité](docs/AI_PRIVACY.md).

<!-- topic:developer -->
## Développement et contributions

L’application bureau utilise Python et PySide6 ; le Web statique utilise TypeScript, Vite et des workers du navigateur. Le code principal se trouve dans `src/cleantext_studio/`, celui du Web dans `web/src/`. Consultez le [guide de développement](docs/DEVELOPMENT.md), l’[architecture](docs/ARCHITECTURE.md) et les [consignes de contribution](CONTRIBUTING.md).

Lancez `ruff check .`, `mypy src` et `python -m pytest`. Dans `web/`, lancez `npm ci`, `npm test`, `npm run build` et `npm run e2e`.

<!-- topic:license -->
## Projet

Le projet est distribué sous [licence MIT](LICENSE). Consultez aussi le [journal des modifications](CHANGELOG.md), la [politique de sécurité](SECURITY.md), les [licences tierces](THIRD_PARTY_LICENSES.md) et les [mentions tierces](THIRD_PARTY_NOTICES.md). Les rapports de bogue, corrections ciblées et contributions à la documentation ou aux traductions sont les bienvenus.
