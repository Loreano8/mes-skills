# Mes skills Claude

Skills de design, de vidéo et de présentation, utilisables dans n'importe quel projet.

- `.claude/skills/` : ui-ux-pro-max, frontend-design, design, design-system, brand, banner-design, ui-styling,
  slides, et les skills Remotion (vidéo).
- `.claude/skills/` contient aussi les 15 skills de [Superpowers](https://github.com/obra/superpowers)
  (Jesse Vincent, licence MIT, v7.0.2) : brainstorming, writing-plans, executing-plans,
  subagent-driven-development, dispatching-parallel-agents, test-driven-development, systematic-debugging,
  requesting-code-review, receiving-code-review, verification-before-completion, using-git-worktrees,
  finishing-a-development-branch, using-superpowers, writing-skills, diagnosing-superpowers.
  Chaque dossier garde sa licence (`LICENSE-superpowers`).
- `.claude/skills/phone-call-bland/` : Claude peut téléphoner (à vous ou à quelqu'un) avec Bland AI,
  puis lire la transcription. Il faut une clé API Bland (app.bland.ai → Settings → API keys)
  dans `BLAND_API_KEY`, et votre numéro dans `BLAND_PHONE_NUMBER` (format `+33612345678`).
  Ne collez jamais la clé dans le chat.
- `.claude/skills/find-public-api/` : trouve une API publique (météo, sport, actus, devises…) dans l'annuaire
  [public-apis](https://github.com/public-apis/public-apis) (2 600+ API, licence MIT), vérifie qu'elle répond,
  puis la branche dans le projet. Script : `scripts/search_apis.py weather --no-auth --check`.
- `guides/freellmapi.md` : marche à suivre pour ouvrir, à côté de Claude normal, une session Claude Code
  sur des modèles gratuits (FreeLLMAPI), sans toucher à la configuration habituelle.
- `.agents/skills/` : frontend-design (même skill, pour les autres outils).
- `skills-lock.json` : d'où vient chaque skill.

Pour les utiliser partout sur un ordinateur : copier les dossiers de `.claude/skills/` dans `~/.claude/skills/`.
Pour un seul projet : copier `.claude/skills/` à la racine de ce projet.
