#!/usr/bin/env python3
"""Place a Bland AI phone call, wait for it to end, and print the transcript.

Standard library only. Reads BLAND_API_KEY (required), BLAND_PHONE_NUMBER,
BLAND_VOICE and BLAND_LANGUAGE from the environment. The API key is never printed.

Exit codes: 0 = call ended and a human answered, 2 = ended without a human
(voicemail, no answer, failed...), 1 = request or configuration error.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.bland.ai/v1"
POLL_SECONDS = 5
SETTLE_SECONDS = 60  # post-call fields can take up to a minute to settle


def request(method, path, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + key)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        sys.exit(f"Erreur Bland {e.code} sur {method} {path} : {detail}")
    except urllib.error.URLError as e:
        sys.exit(f"Impossible de joindre api.bland.ai : {e.reason}")


def wait_for_end(call_id, key, max_minutes):
    deadline = time.time() + max_minutes * 60 + 120
    while True:
        call = request("GET", f"/calls/{call_id}", key)
        if call.get("completed"):
            break
        if time.time() > deadline:
            print(f"Toujours en cours après {max_minutes} min ; relis plus tard avec --call-id {call_id}",
                  file=sys.stderr)
            return call
        time.sleep(POLL_SECONDS)
    # Let the transcript and summary settle, re-reading until they stop changing.
    end = time.time() + SETTLE_SECONDS
    last = call.get("concatenated_transcript")
    while time.time() < end:
        time.sleep(POLL_SECONDS * 2)
        call = request("GET", f"/calls/{call_id}", key)
        cur = call.get("concatenated_transcript")
        if cur and cur == last and call.get("summary"):
            break
        last = cur
    return call


def report(call, as_json):
    if as_json:
        print(json.dumps(call, ensure_ascii=False, indent=2))
    else:
        for field in ("call_id", "status", "answered_by", "call_ended_by", "call_length", "error_message"):
            if call.get(field) not in (None, ""):
                print(f"{field}: {call[field]}")
        if call.get("summary"):
            print("\nRésumé :\n" + call["summary"])
        transcript = call.get("transcripts") or []
        if transcript:
            print("\nTranscription :")
            for t in transcript:
                who = {"user": "Personne", "assistant": "IA"}.get(t.get("user"), t.get("user"))
                print(f"- {who} : {t.get('text', '').strip()}")
        elif call.get("concatenated_transcript"):
            print("\nTranscription :\n" + call["concatenated_transcript"])
        if call.get("recording_url"):
            print("\nEnregistrement : " + call["recording_url"])
    if not call.get("completed"):
        return 1
    return 0 if call.get("answered_by") == "human" and call.get("status") == "completed" else 2


def main():
    p = argparse.ArgumentParser(description="Appel téléphonique via Bland AI")
    p.add_argument("--to", default=os.environ.get("BLAND_PHONE_NUMBER"), help="numéro E.164, ex. +33612345678")
    p.add_argument("--task", help="consigne complète de l'appel")
    p.add_argument("--first-sentence", help="première phrase dite par l'IA")
    p.add_argument("--max-duration", type=int, default=5, help="durée max en minutes (défaut 5)")
    p.add_argument("--voice", default=os.environ.get("BLAND_VOICE"))
    p.add_argument("--language", default=os.environ.get("BLAND_LANGUAGE", "fr"))
    p.add_argument("--record", action="store_true", help="enregistrer l'appel")
    p.add_argument("--no-wait", action="store_true", help="n'attend pas la fin, affiche le call_id")
    p.add_argument("--call-id", help="relit un appel existant au lieu d'en passer un")
    p.add_argument("--json", action="store_true", help="sortie JSON brute")
    a = p.parse_args()

    key = os.environ.get("BLAND_API_KEY")
    if not key:
        sys.exit("BLAND_API_KEY n'est pas défini (ou mets une valeur factice si le proxy ajoute la clé).")

    if a.call_id:
        sys.exit(report(request("GET", f"/calls/{a.call_id}", key), a.json))

    if not a.task:
        sys.exit("--task est obligatoire.")
    to = re.sub(r"[\s.\-()]", "", a.to or "")
    if not re.fullmatch(r"\+[1-9]\d{6,14}", to):
        sys.exit("Numéro manquant ou invalide : donne --to au format E.164 (ex. +33612345678) ou BLAND_PHONE_NUMBER.")

    body = {"phone_number": to, "task": a.task, "max_duration": a.max_duration, "language": a.language}
    if a.first_sentence:
        body["first_sentence"] = a.first_sentence
    if a.voice:
        body["voice"] = a.voice
    if a.record:
        body["record"] = True

    res = request("POST", "/calls", key, body)
    call_id = res.get("call_id")
    if not call_id:
        sys.exit("Bland n'a pas renvoyé de call_id : " + json.dumps(res, ensure_ascii=False)[:500])
    print(f"Appel lancé vers {to} (call_id {call_id}).", file=sys.stderr)
    if a.no_wait:
        print(call_id)
        return 0
    sys.exit(report(wait_for_end(call_id, key, a.max_duration), a.json))


if __name__ == "__main__":
    sys.exit(main())
