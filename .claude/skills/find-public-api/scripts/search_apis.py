#!/usr/bin/env python3
"""Search the public-apis directory (github.com/public-apis/public-apis, MIT).

Standard library only. Downloads the directory's README.md, caches it for 7 days
in ~/.cache/public-apis/README.md, parses its tables and filters them.

Examples:
  search_apis.py weather --no-auth --https
  search_apis.py football soccer --category "Sports & Fitness" --check
  search_apis.py --list-categories
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

SOURCE = "https://raw.githubusercontent.com/public-apis/public-apis/master/README.md"
CACHE = os.path.expanduser("~/.cache/public-apis/README.md")
MAX_AGE = 7 * 24 * 3600
UA = "find-public-api-skill/1.0"


def load(refresh=False):
    fresh = os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < MAX_AGE
    if fresh and not refresh:
        return open(CACHE, encoding="utf-8").read()
    try:
        req = urllib.request.Request(SOURCE, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8")
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f:
            f.write(text)
        return text
    except (urllib.error.URLError, OSError) as e:
        if os.path.exists(CACHE):
            print(f"(téléchargement impossible : {e} ; copie en cache utilisée)", file=sys.stderr)
            return open(CACHE, encoding="utf-8").read()
        sys.exit(f"Impossible de télécharger l'annuaire : {e}")


def parse(text):
    apis, category = [], None
    for line in text.splitlines():
        if line.startswith("### "):
            category = line[4:].strip()
            continue
        if not line.startswith("| [") or category is None:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = re.match(r"\[(.+?)\]\((.+?)\)", cells[0])
        if not m:
            continue
        apis.append({
            "name": m.group(1),
            "url": m.group(2),
            "description": cells[1],
            "auth": cells[2].strip("`") or "No",
            "https": cells[3].lower() == "yes",
            "cors": cells[4].lower(),
            "category": category,
        })
    return apis


def check(url):
    """Return a short status string for the API's link (HEAD, then GET)."""
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=10) as r:
                return f"OK {r.status}"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return f"HTTP {e.code}"
        except Exception as e:  # DNS, timeout, TLS...
            return "injoignable (" + type(e).__name__ + ")"
    return "inconnu"


def main():
    p = argparse.ArgumentParser(description="Cherche une API dans l'annuaire public-apis")
    p.add_argument("words", nargs="*", help="mots à chercher (nom, description, catégorie) ; tous doivent être présents sauf --any")
    p.add_argument("--any", action="store_true", help="un seul mot suffit")
    p.add_argument("--category", help="filtre sur la catégorie (sous-chaîne, insensible à la casse)")
    p.add_argument("--no-auth", action="store_true", help="seulement les API sans clé")
    p.add_argument("--auth", help="type d'auth exact : No, apiKey, OAuth…")
    p.add_argument("--https", action="store_true", help="seulement HTTPS")
    p.add_argument("--cors", action="store_true", help="seulement CORS = yes (appel possible depuis une page web)")
    p.add_argument("--check", action="store_true", help="vérifie que le lien répond encore")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--json", action="store_true")
    p.add_argument("--list-categories", action="store_true")
    p.add_argument("--refresh", action="store_true", help="retélécharge l'annuaire")
    a = p.parse_args()

    apis = parse(load(a.refresh))
    if not apis:
        sys.exit("Annuaire vide ou format changé : vérifie " + SOURCE)

    if a.list_categories:
        counts = {}
        for x in apis:
            counts[x["category"]] = counts.get(x["category"], 0) + 1
        for c, n in counts.items():
            print(f"{n:4d}  {c}")
        print(f"{len(apis)} API au total")
        return

    words = [w.lower() for w in a.words]
    res = []
    for x in apis:
        hay = f"{x['name']} {x['description']} {x['category']}".lower()
        if words and not (any if a.any else all)(w in hay for w in words):
            continue
        if a.category and a.category.lower() not in x["category"].lower():
            continue
        if a.no_auth and x["auth"] != "No":
            continue
        if a.auth and x["auth"].lower() != a.auth.lower():
            continue
        if a.https and not x["https"]:
            continue
        if a.cors and x["cors"] != "yes":
            continue
        res.append(x)

    total = len(res)
    res = res[: a.limit]
    if a.check:
        for x in res:
            x["status"] = check(x["url"])

    if a.json:
        print(json.dumps({"total": total, "results": res}, ensure_ascii=False, indent=2))
        return
    if not res:
        print("Aucune API trouvée. Essaie --any, d'autres mots (en anglais) ou --list-categories.")
        return
    for x in res:
        flags = f"auth={x['auth']}  https={'oui' if x['https'] else 'non'}  cors={x['cors']}"
        status = f"  [{x['status']}]" if "status" in x else ""
        print(f"- {x['name']} ({x['category']}){status}\n  {x['description']}\n  {flags}\n  {x['url']}")
    if total > len(res):
        print(f"\n… {total - len(res)} autres résultats (augmente --limit).")


if __name__ == "__main__":
    main()
