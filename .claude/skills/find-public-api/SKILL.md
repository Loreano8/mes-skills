---
name: find-public-api
description: Use when the user or a project needs live or external data that you don't have (weather, news, sports results, currency rates, crypto prices, films, books, geocoding, public holidays, test data…) and asks for a free or public API, says "trouve une API pour…", or wants to connect their app to a data source. Searches the public-apis directory (2,600+ APIs in 50+ categories), checks the candidate still responds, then wires it into the project.
---

# Trouver une API publique et la brancher

L'annuaire [public-apis](https://github.com/public-apis/public-apis) (licence MIT) liste plus de
2 600 API classées par catégorie, avec pour chacune : le type d'authentification (`No`, `apiKey`,
`OAuth`…), HTTPS oui/non, et CORS (appel possible depuis une page web ou non).

C'est **une liste**, pas un service : chaque API a ses propres règles, quotas et documentation.
Environ la moitié marchent sans clé. « Gratuit » veut souvent dire « offre gratuite limitée ».
Certains liens sont anciens et ne répondent plus : vérifie toujours avant de coder.

## 1. Chercher

Le script `scripts/search_apis.py` (dans le dossier de cette skill, bibliothèque standard
Python seulement) télécharge l'annuaire, le garde 7 jours en cache dans
`~/.cache/public-apis/`, et filtre.

```bash
python3 scripts/search_apis.py weather --no-auth --https          # mots en anglais
python3 scripts/search_apis.py football soccer --any --check       # --check teste les liens
python3 scripts/search_apis.py --category "Currency" --cors        # appel depuis le navigateur
python3 scripts/search_apis.py --list-categories                   # toutes les catégories
```

Options : `--any` (un seul mot suffit), `--category`, `--no-auth`, `--auth apiKey`, `--https`,
`--cors`, `--check`, `--limit N` (défaut 25), `--json`, `--refresh`.

Les descriptions sont en anglais : traduis la demande de l'utilisateur en mots-clés anglais
(« météo » → `weather`, « foot » → `football soccer`, « taux de change » → `currency exchange`).

## 2. Choisir

Propose 2 ou 3 candidates à l'utilisateur, avec pour chacune : ce qu'elle donne, s'il faut une
clé, et si le lien répond (`--check`). Préfère, dans l'ordre :

1. un lien qui répond (`OK`) ;
2. HTTPS ;
3. sans clé (`auth=No`) si l'utilisateur veut aller vite, sinon `apiKey` ;
4. `cors=yes` si l'appel se fait depuis une page web sans serveur ;
5. une API connue et maintenue plutôt qu'un projet personnel abandonné.

Évite `OAuth` sauf besoin réel : c'est beaucoup plus long à mettre en place.

## 3. Vérifier pour de vrai

Avant d'écrire du code dans le projet :

1. Ouvre la documentation de l'API (le lien de l'annuaire) et lis : l'URL de base, un endpoint
   utile, le format de réponse, les **quotas et conditions** (usage commercial autorisé ?).
2. Fais **un** appel réel avec `curl` et regarde la réponse. Si elle ne correspond pas à la doc,
   ou si l'API est morte, reviens à l'étape 2.
3. Dis à l'utilisateur ce que tu as constaté (quota, limites) avant de continuer.

## 4. Brancher dans le projet

- Suis la structure et le langage du projet (fetch côté serveur, route API, script…).
- **Clés** : jamais dans le code ni dans un commit. Lis-les depuis une variable d'environnement
  (`NOM_API_KEY`) et ajoute la variable, sans valeur, à `.env.example` s'il existe. Ne demande
  jamais à l'utilisateur de coller une clé dans le chat ; dans une session cloud, utilise l'outil
  de credential sécurisé s'il est disponible.
- Gère les erreurs : délai d'attente, code HTTP non 200, quota dépassé (429), réponse vide.
- Mets en cache les réponses si l'API a un petit quota ou des données qui changent peu.
- Une clé `apiKey` appelée depuis le navigateur est visible par tous : si la clé doit rester
  secrète, passe par le serveur même si `cors=yes`.
- **HyperFrames / Remotion** : un rendu vidéo doit être déterministe, sans appel réseau pendant
  le rendu. Récupère les données avant, enregistre-les dans un fichier JSON du projet, et fais
  lire ce fichier par la composition.

## 5. Terminer

Teste l'intégration (un vrai appel via le code du projet), puis résume : l'API choisie, son
lien, s'il faut une clé et où la mettre, les quotas, et le fichier modifié.
