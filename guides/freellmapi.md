# Claude Code avec des modèles gratuits (FreeLLMAPI)

Objectif : pouvoir ouvrir, **à côté** de votre Claude Code normal, une session qui tourne sur des
modèles gratuits (Gemini, Groq, Mistral…), pour les petites tâches. Votre configuration
habituelle ne change pas.

Projet : [github.com/tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi), licence MIT.
Vérifié sur sa documentation du 29 novembre 2026.

## Ce qu'il faut savoir avant

- **Ce n'est pas Claude.** Dans une session FreeLLMAPI, l'outil Claude Code est le même, mais le
  modèle qui répond est Gemini, Llama, Qwen, Mistral… Moins bon que Claude pour du code sérieux.
- **Pas de mélange automatique** avec votre abonnement Claude : une session est soit « Claude
  normal », soit « gratuite ». Vous choisissez au lancement.
- Entre modèles gratuits, l'outil passe tout seul au suivant quand l'un atteint son quota.
  La qualité baisse en fin de journée, quand les meilleurs modèles gratuits ont épuisé leur quota
  (remise à zéro à minuit UTC, soit 1 h ou 2 h du matin en France).
- **Mode auto** : dans une session gratuite, c'est un modèle gratuit qui juge si une commande est
  sûre, plus le contrôle d'Anthropic. Évitez le mode auto dans ces sessions, ou gardez vos règles
  de permission strictes.
- Usage personnel seulement. Les conditions de chaque fournisseur s'appliquent.
- Ne mettez pas de code ou de données confidentiels dans une session gratuite : ils partent chez
  ces fournisseurs, dont certains peuvent s'en servir pour entraîner leurs modèles.

## Étape 1 : installer FreeLLMAPI (application de bureau)

Le plus simple, sans Docker ni ligne de commande :

- **Windows** : l'application « FreeLLMAPI » du
  [Microsoft Store](https://apps.microsoft.com/detail/9PBN6G8K2B7F) (signée, se met à jour seule).
- **Mac** : le fichier macOS de la page
  [Releases](https://github.com/tashfeenahmed/freellmapi/releases/latest).

Lancez-la : une icône apparaît près de l'horloge. Clic dessus → **Open Dashboard**. Le tableau de
bord s'ouvre sur `http://127.0.0.1:31415`, sans mot de passe.

> Alternative serveur (Docker) : `curl -fsSL https://freellmapi.co/install.sh | bash`, tableau de
> bord sur `http://localhost:3001`. Lisez le script avant de le lancer. Dans la suite, remplacez
> alors `http://127.0.0.1:31415` par `http://localhost:3001`.

## Étape 2 : créer 2 ou 3 clés gratuites

Commencez par ces trois fournisseurs, sans carte bancaire :

| Fournisseur | Où créer la clé | Pourquoi |
|---|---|---|
| Google Gemini | aistudio.google.com → **Get API key** | Les modèles gratuits les plus capables, grand contexte |
| Groq | console.groq.com → **API Keys** | Très rapide |
| Mistral | console.mistral.ai → **API Keys** (offre gratuite « Experiment ») | Modèles français, bon en code |

Ensuite seulement, si vous voulez plus de volume : Cerebras (cloud.cerebras.ai) et OpenRouter
(openrouter.ai, modèles marqués `:free`).

Chaque clé ne s'affiche souvent qu'une fois : collez-la tout de suite à l'étape 3. Ne la collez
jamais dans un chat, ni dans un fichier de projet.

## Étape 3 : ajouter les clés dans le tableau de bord

1. Page **Keys** → ajoutez chaque clé sur la ligne de son fournisseur.
2. Page **Fallback Chain** : l'ordre dans lequel les modèles sont essayés. Laissez l'ordre proposé
   au début.
3. Recopiez la **clé unifiée** (elle commence par `freellmapi-`), affichée en haut de la page
   **Keys**. C'est la seule clé dont Claude Code aura besoin.
4. Facultatif : page **Playground**, posez une question pour vérifier que ça répond.

## Étape 4 : lancer une session gratuite

Il faut Node.js 20 ou plus récent (`node --version`). Dans un terminal, dans le dossier de votre
projet :

```bash
npx freellmapi launch --url http://127.0.0.1:31415
```

La commande demande la clé unifiée (collez-la au prompt), puis ouvre Claude Code branché sur
les modèles gratuits. Elle **n'écrit rien** dans vos fichiers de configuration : quand vous
quittez, c'est fini.

Pour revenir à Claude normal : ouvrez un autre terminal et tapez simplement `claude`.

Pour vérifier que les requêtes passent bien par FreeLLMAPI :

```bash
npx freellmapi doctor --url http://127.0.0.1:31415
```

**À éviter** : `npx freellmapi setup-claude`. Elle modifie `~/.claude/settings.json`, et alors
**toutes** vos sessions Claude Code passeraient par les modèles gratuits.

## Options utiles

- Garder le contexte quand le modèle change (la « note de passation » des vidéos) : elle est
  **éteinte par défaut** et ne se règle que dans le fichier `.env` d'une installation serveur
  (Docker) : `FREELLMAPI_CONTEXT_HANDOFF=on_model_switch`, puis redémarrer. La doc ne prévoit pas
  ce réglage dans l'application de bureau. Le nouveau modèle reçoit alors un résumé de la
  conversation.
- Claude Code résume la conversation trop tôt (vers 105 000 jetons) :
  `npx freellmapi launch --url http://127.0.0.1:31415 --context-window max`.
- Imposer un modèle précis : `--model <id>` (liste sur la page **Models** du tableau de bord).

## Quand l'utiliser

| Plutôt session gratuite | Plutôt Claude normal |
|---|---|
| Petits scripts, pages simples, corrections de texte | Architecture, gros refactoring, bugs difficiles |
| Résumés, traductions, reformulations | Code de production, sécurité |
| Tâches répétitives en volume | Tout ce qui touche des données confidentielles |

## Désinstaller

Supprimez l'application (Corbeille sur Mac, *Paramètres → Applications* sur Windows), puis son
dossier de données : `~/Library/Application Support/FreeLLMAPI/` (Mac) ou
`%APPDATA%\FreeLLMAPI\` (Windows). Révoquez aussi les clés chez chaque fournisseur.
