# CLAUDE.md — site-etude-luna

Conventions pour les sessions qui travaillent sur ce dépôt. À lire avant toute modification.

## Contexte
- Propriétaire : Tom. Il utilise **uniquement** une tablette Android et un smartphone : pas d'ordinateur, pas de terminal.
  Tout doit fonctionner via GitHub (Actions, Pages) et l'interface web. Réponses en **français**, termes techniques expliqués simplement.
- Étude du livre **« Luna »** (Tamara Driessen, éd. Alliance Magique), **complètement à part** du Grimoire.
  Seul lien : les **outils de méthode** acquis avec *100 questions pour bien débuter en magie* (site voisin `Bgtmls/site-etude-magie`).
- **Ne jamais modifier `site-etude-magie` ni les notes du Grimoire (`Etude magie/`) sans l'accord explicite de Tom.**
- Ce dépôt est **public** (obligatoire pour GitHub Pages gratuit) : uniquement du code et des notes d'exemple inventées.
- Site : https://bgtmls.github.io/site-etude-luna/ — **chaque page est chiffrée** (module `encrypted-pages`) avec le secret
  `LUNA_PASSWORD` (différent de celui du Grimoire et d'AELIOS).

## Sources (coffre privé `Bgtmls/coffre-etude-magie`)
- `Etude Luna/` : toutes les notes de l'étude (tableau de bord `00 Tableau de bord Luna`, chapitres, notions, guide…).
- `Etude magie/` : **seules** sont importées (dossier `Méthode/` du site) les notes listées dans
  `Etude Luna/Méthode - Boîte à outils.md` (liens `[[…]]`) **ou** qui portent la propriété `methode: true`.
  Une note `publier: false` n'est jamais importée. Un nom de note Luna identique l'emporte sur le Grimoire.
  Tout le reste du Grimoire va dans `excluded_notes` du manifeste (contrôlé par verify.py).
- Toujours exclus : `Modèles/`, `Bases/`, `Pièces jointes/`, `.obsidian/`, `_fit/`, fichiers non `.md`,
  sections « Privé… » / « Mes résultats », commentaires `<!--SR:...-->`. Liens vers une note non publiée → texte simple.

## Propriétés des notes Luna
- `type` : `chapitre` (badge violet), `notion` (bleu-vert, alimente le Glossaire via `## Définition courte`),
  `pratique`, `source`, `personne`, `référence`, `livre`, `guide`, `méthode`. Outils importés : badge « Outil de méthode ».
- `chapitre` : numéro (progression) ; `phase` : facultatif (badge) ; `date`.
- Tableau de bord : `chapitres_total` (nombre de chapitres du sommaire). Vide → compteur sans barre.
  Marqueur `<!--AUTO-CHAPITRES-->` → tableau des chapitres.
- Cartes : section `## Cartes de révision`, `Question::Réponse`, étiquette `#flashcards/luna` (paquet Spaced Repetition « luna »).
  Page Révision : cartes Luna, puis « Cartes des outils de méthode (Grimoire) ».

## Chaîne de construction — `.github/workflows/deploy.yml`
Secrets `COFFRE_TOKEN` (lecture seule du coffre) et `LUNA_PASSWORD` (≥ 12 caractères). Toutes les 6 h, bouton manuel,
push sur `main`, et robot `mettre-a-jour-site-luna.yml` du coffre (si `SITE_DISPATCH_TOKEN` a accès à ce dépôt).
1. Checkout « sparse » de `Etude Luna` et `Etude magie` → `scripts/prepare.py coffre content manifest.json`.
2. `quartz-community/action@v1`, **Quartz 5.4.2**, `quartz.config.yaml` (thème lunaire), `quartz/styles/custom.scss`, `quartz/static/`.
3. `scripts/finitions.py` (quiz dans l'en-tête de Révision, titres d'onglet masqués, écran de mot de passe en français ;
   **pas d'apostrophe droite** dans les traductions) puis `node --check`.
4. Garde-fous `scripts/verify.py` (exclusions, privé, liens — utile en clair) et `scripts/verify_chiffrement.py`
   (mot de passe absent, tout chiffré, aucun extrait en clair, aucune adresse listée). Puis publication Pages.
`tester.yml` : essais « en clair » (`tests/check_exemple.py`) et « protégé » (`tests/check_protege.py`) sur `tests/exemple`.

## Choix techniques (repris du Grimoire, ne pas défaire sans raison)
- Modules désactivés (titre/extraits hors zone chiffrée) : `article-title`, `breadcrumbs`, `table-of-contents`, `og-image`,
  `note-properties`, `tag-list` ; plan du site et RSS désactivés. Le titre `# …` est mis dans le corps par prepare.py.
- `enableSPA: false` ; `revision.js` démarre au chargement et à l'événement `render` (après déverrouillage).
- `enableCheckbox: false` (cartes), `latex`/`cname` désactivés, `analytics: null`, `stripDiacritics: true`.
- Construction locale hors du dépôt : `LUNA_PASSWORD=<mot de TEST> BUILD_DIR=… scripts/build-local.sh <Quartz 5.4.2 après npm ci> <racine du coffre>`
  (et une fois sans la variable). Puis navigateur 390 px, clair et sombre.
- Icône : croissant de lune dessiné pour ce site. Jamais la couverture ni des pages du livre (droit d'auteur).

## Plusieurs sites protégés sur bgtmls.github.io
Les sites Grimoire, Luna et AELIOS partagent la même adresse de base, donc la même mémoire d’onglet du navigateur.
Le script de finitions renomme les clés `sessionStorage` du module encrypted-pages avec le suffixe `:site-etude-luna`
(sinon un site affiche les pages de l’autre → erreurs 404). Le test vérifie ce suffixe : ne pas le retirer.
