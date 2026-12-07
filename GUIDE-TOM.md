# Guide de Tom — le site « Étude de Luna »

Adresse : **https://bgtmls.github.io/site-etude-luna/** (protégé par mot de passe)

En une phrase : un **robot de GitHub** (une « GitHub Action » : un programme qui tourne tout seul sur les ordinateurs
de GitHub) lit ton dossier `Etude Luna` et **seulement** les outils de méthode du Grimoire que tu as listés,
enlève ce qui est privé, **chiffre** chaque page avec ton mot de passe, vérifie, puis publie.

> 💡 Sur tablette ou téléphone, certains menus de github.com n'apparaissent qu'en **version ordinateur** :
> menu **⋮** du navigateur → **« Version pour ordinateur »**.

---

## Mise en route (une seule fois)

### Étape 0 — Accepter le dossier « Etude Luna » dans le coffre
1. Ouvre https://github.com/Bgtmls/coffre-etude-magie/compare/main...ccr-d2d956ac-3xk8j0
2. **Create pull request** → **Create pull request** → **Merge pull request** → **Confirm merge**.
3. Dans Obsidian, lance une synchro **Fit** : le dossier `Etude Luna` apparaît.

### Étape 1 — Rendre public le dépôt **site-etude-luna** (et lui seul)
https://github.com/Bgtmls/site-etude-luna/settings → tout en bas **Danger Zone** → **Change visibility** →
**Change to public**. ⚠️ Vérifie le nom : ton **coffre** doit rester **privé**.

### Étape 2 — Jeton de lecture du coffre → secret `COFFRE_TOKEN`
1. https://github.com/settings/personal-access-tokens/new
   - **Token name** : `site-etude-luna - lecture coffre` · **Expiration** : Custom, dans 1 an
   - **Repository access** : Only select repositories → **coffre-etude-magie**
   - **Permissions** → Repository permissions → **Contents** → **Read-only**. Rien d'autre.
   - **Generate token** → copie le jeton (`github_pat_…`).
2. https://github.com/Bgtmls/site-etude-luna/settings/secrets/actions → **New repository secret** →
   Name `COFFRE_TOKEN` → colle → **Add secret**.

### Étape 3 — Mot de passe du site → secret `LUNA_PASSWORD`
1. Choisis une **phrase de passe** : 5 mots au hasard (ouvre un livre 5 fois au hasard, premier nom commun de la page),
   en minuscules, sans accent, reliés par des tirets. **Différente** de celles du Grimoire et d'AELIOS.
2. Enregistre-la (passwords.google.com → Ajouter, ou note verrouillée Samsung Notes).
3. Même page de secrets → **New repository secret** → Name `LUNA_PASSWORD` → colle → **Add secret**.

### Étape 4 — Activer GitHub Pages
https://github.com/Bgtmls/site-etude-luna/settings/pages → **Source** : **GitHub Actions**.

### Étape 5 — Première construction
Actions → **Construire et publier le site** → **Run workflow**. 2 à 4 minutes, coche verte ✅,
puis ouvre le site et tape ta phrase de passe.

### Étape bonus — Mise à jour immédiate après une synchro Fit
Ajoute **site-etude-luna** au jeton existant « coffre - déclencher le site » :
https://github.com/settings/personal-access-tokens → ce jeton → **Edit** → Repository access : ajoute
**site-etude-luna** (garde les autres) → Permissions **Actions : Read and write** → **Update**.
Sans cette étape, le site se met quand même à jour toutes les 6 heures.

---

## Étudier un chapitre
1. Crée la note dans `Etude Luna/Chapitres/` avec le modèle **Modèle - Chapitre**
   (voir la note `Guide - Étudier Luna avec la méthode` du coffre pour le réglage des modèles).
2. Remplis **`chapitre:`** (numéro). Une fois : **`chapitres_total:`** dans le tableau de bord (nombre de chapitres du sommaire).
3. Remplis **« Regard méthodologique »** : nature de chaque affirmation, niveau de preuve, réfutable ?
4. Notions → `Etude Luna/Notions/`, modèle **Modèle - Notion** (`type: notion`) : elles vont dans le Glossaire.
5. Cartes : `Question::Réponse` sous `## Cartes de révision` avec `#flashcards/luna` → paquet **luna** dans Spaced Repetition.
6. Synchronise avec **Fit**.

## Choisir les outils de méthode repris du Grimoire
- Ouvre `Etude Luna/Méthode - Boîte à outils` : chaque lien `[[…]]` = un outil repris sur le site Luna.
- Ajouter : un lien vers la note du Grimoire. Retirer : efface la ligne.
- Le reste du Grimoire n'apparaît **jamais** sur le site Luna.

## Garder quelque chose privé
- Une partie : sous un titre qui commence par **« Privé »** (ex. `## Privé — mon journal de pratique`).
- Toute une note : propriété **`publier: false`**.
- Pas de photo du livre (droit d'auteur) : les images ne sont jamais publiées.

## En cas de croix rouge ❌ (Actions)
- « Jeton manquant » / « Mot de passe manquant » → refais l'étape 2 ou 3 (nom exact, majuscules).
- *Bad credentials* / *Not Found* au moment de récupérer le coffre → jeton expiré : refais l'étape 2.
- « publication bloquée » (garde-fou) → copie le message à Claude. L'ancien site reste en ligne.
