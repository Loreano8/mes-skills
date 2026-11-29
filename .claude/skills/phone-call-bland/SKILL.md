---
name: phone-call-bland
description: Use when the user asks you to phone them or someone else ("appelle-moi", "call me", "téléphone à…"), when you are blocked on a decision only the user can make and they said you may call them, when a scheduled routine should call the user to report, or when the user wants to set up their phone number and Bland AI key so you can call them. Places an AI phone call through Bland AI, waits for it to end, and reads the transcript.
---

# Appel téléphonique avec Bland AI

Bland AI (bland.ai) passe un vrai appel téléphonique : une voix IA suit une consigne
(`task`), parle avec la personne, puis Bland renvoie la transcription. Pas besoin de
Twilio ni de numéro à soi : sans abonnement, Bland appelle depuis un numéro partagé.

Doc officielle : https://docs.bland.ai/platform/agent-quickstart.md (index : https://docs.bland.ai/llms.txt).

## Ce qu'il faut

| Élément | Où le trouver |
|---|---|
| Une clé API Bland | app.bland.ai → Settings → API keys. Affichée une seule fois. |
| Un peu de crédit Bland | app.bland.ai → Billing. Un nouveau compte reçoit quelques crédits gratuits. |
| Le numéro de l'utilisateur | Format E.164 : `+33612345678` (France, sans le 0). |

Variables d'environnement lues par le script :

- `BLAND_API_KEY` (obligatoire) : la clé. **Secret.**
- `BLAND_PHONE_NUMBER` : le numéro de l'utilisateur, utilisé quand aucun numéro n'est donné.
- `BLAND_VOICE` (facultatif) : une voix Bland. Sinon la voix par défaut de Bland.
- `BLAND_LANGUAGE` (facultatif, défaut `fr`) : langue de l'appel (`fr`, `en`, `babel-fr`…).

## Règles de sécurité

- **Ne demande jamais la clé dans le chat** et ne l'écris jamais dans un fichier versionné,
  un commit, un log ou une réponse. Si tu as l'outil `request_credential` (session cloud),
  utilise-le pour l'hôte `api.bland.ai` : le proxy ajoute alors la clé tout seul et le script
  peut tourner avec `BLAND_API_KEY=dummy`. Sinon, demande à l'utilisateur de la mettre
  lui-même dans son trousseau ou dans `BLAND_API_KEY` (`read -s BLAND_API_KEY && export BLAND_API_KEY`).
- N'appelle **que** des numéros que l'utilisateur t'a donnés pour cet usage. Un appel coûte
  de l'argent et sonne chez une vraie personne : pas d'appel en boucle, pas de nouvel essai
  automatique après un échec sans le dire.
- Ne passe pas un deuxième appel pour « vérifier » un appel qui a réussi.

## Première mise en place

Quand l'utilisateur dit « je veux que tu puisses m'appeler, mon numéro est … » :

1. Vérifie que la clé est disponible (variable `BLAND_API_KEY` ou credential du proxy),
   sans jamais l'afficher.
2. Note son numéro au format E.164 et propose de le garder dans `BLAND_PHONE_NUMBER`.
3. Passe un appel de test court :
   ```bash
   python3 scripts/call.py --task "Tu es l'assistant de code de l'utilisateur. Dis bonjour, confirme que l'appel de test fonctionne, demande s'il entend bien, puis raccroche poliment." --max-duration 2
   ```
4. Rapporte le résultat (`answered_by`, résumé). Si `answered_by` vaut `voicemail` ou
   `no-answer`, dis-le : l'installation marche, mais la personne n'a pas décroché.

## Passer un appel

Le script `scripts/call.py` (dans le dossier de cette skill) envoie l'appel, attend la fin
en interrogeant Bland toutes les 5 s, puis affiche le statut, le résumé et la transcription.
Il n'utilise que la bibliothèque standard de Python.

```bash
python3 scripts/call.py \
  --to +33612345678 \
  --task "…consigne complète…" \
  --first-sentence "Allô, c'est Claude, ton assistant de code." \
  --max-duration 5
```

Options : `--to` (sinon `BLAND_PHONE_NUMBER`), `--task` (obligatoire), `--first-sentence`,
`--max-duration` en minutes (défaut 5), `--voice`, `--language`, `--record`, `--no-wait`
(affiche seulement le `call_id`), `--call-id ID` (relit un appel déjà passé), `--json`
(sortie brute).

Codes de sortie : `0` appel terminé et décroché par un humain, `2` terminé sans humain
(messagerie, pas de réponse, échec), `1` erreur de requête ou de configuration.

## Écrire une bonne consigne (`task`)

La voix ne sait rien de ton contexte : mets tout dans `task`, en français si l'appel est
en français.

Pour **poser une question bloquante à l'utilisateur** :

```text
Tu es l'assistant de code de [prénom]. Tu l'appelles parce que tu as besoin d'une décision
pour continuer ton travail sur [projet / tâche, en une phrase].
Question : [la question, simple].
Options possibles : 1) … 2) … 3) …
Lis la question et les options, laisse-le répondre librement. Reformule sa réponse et
demande-lui de confirmer. S'il donne d'autres consignes, note-les et répète-les.
Ne prends aucune décision à sa place. Quand il a confirmé, remercie-le et raccroche.
```

Pour **recevoir des consignes à l'oral** (« appelle-moi, je te dis quoi changer ») :

```text
Tu es l'assistant de code de [prénom]. Il veut te dicter des changements pour [page / projet].
Demande-lui ce qu'il veut changer, laisse-le parler, pose des questions courtes si c'est
ambigu, puis récapitule la liste des changements et demande s'il a oublié quelque chose.
Quand il a fini, dis que tu t'y mets et raccroche.
```

Pour un **rapport de routine** (ex. chaque matin à 9 h) : mets dans `task` le résumé de ce
que tu as vérifié, les problèmes trouvés, et demande ce qu'il veut que tu fasses pour chacun.

## Après l'appel

1. Lis `concatenated_transcript` (et `summary`). Les champs peuvent se compléter jusqu'à une
   minute après la fin : si la transcription paraît coupée, relis avec `--call-id`.
2. Un statut `completed` ne veut pas dire que quelqu'un a répondu : vérifie `answered_by`.
3. Extrais les décisions et consignes de l'utilisateur, redis-les en une ou deux lignes dans
   le chat, puis reprends le travail. Si la réponse est floue, dis-le au lieu de deviner.

## Planifier un appel régulier

Pour « chaque matin à 9 h, vérifie mon GitHub, mon Slack et mes mails et appelle-moi s'il y
a un souci » : crée une tâche planifiée (outil de planification de la session, ou
`/loop`/cron selon l'environnement) dont la consigne fait les vérifications puis utilise
cette skill **seulement** s'il y a quelque chose à signaler, sauf si l'utilisateur veut un
appel tous les jours.

## Erreurs fréquentes

| Symptôme | Cause probable |
|---|---|
| `401` / `403` | Clé absente ou invalide, ou proxy pas encore à jour (réessaie une fois après une minute). |
| `request blocked: no rule allows host` | Le réseau de la session bloque `api.bland.ai`. |
| `status: failed` + `error_message` | Lis le message : crédit épuisé, numéro invalide, appel bloqué comme spam… |
| `answered_by: voicemail` | Personne n'a décroché. Ne rappelle pas en boucle. |
| Voix anglaise sur un appel en français | Passe `--language fr` et une voix française avec `--voice`. |
