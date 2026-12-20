"""A cheap second look at a redrawn sheet (Vertex AI, gemini-3.8-flash): does it show the same four views as the
sheet it was drawn from, do the views agree with each other, is it in the house style (style/rules.txt), free of eyes,
text and other parts, and does it match the hull it belongs to? Part of part_sheets.py's self-check, beside
check_sheet.py's measuring.
    python judge.py <sheet.png> <redrawn.png> <out.json> <hull|part> [finished hull.png] [--own "<rule>" ...]
--own gives a rule of the machine's own (style/units/<id>.txt); with any, the statements about red armour and small
yellow give way to one about those rules.
Writes {"ok", the single answers, "faults": [sentences for the next prompt], "usd"}; the bill goes into spend.json like
gemini.py's. Run with the Cloud SDK's bundled Python."""
import base64, datetime, json, os, sys, time, urllib.error, urllib.request
from gemini import PROJECT, SAFETY, SPEND, token

MODEL = "gemini-3.8-flash"
URL = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/{MODEL}:generateContent"
# Vertex's list price for the global endpoint, per token (2026-12: 0.75 $ in, 3.75 $ out per million until the end of
# 2026, said to double after).
PRICE_IN, PRICE_OUT = 0.75e-6, 3.75e-6
QUESTIONS = {
    "same_views": "Each of the four cells shows the same view of the piece as the same cell of picture 1 (not turned, "
                  "not mirrored, not swapped with another cell).",
    "views_agree": "The four views show one and the same object: what one view shows (plates, vents, joints, lights) is "
                   "where the other views say it is.",
    "same_outline": "In every cell the piece keeps the outline, size and place it has in picture 1; nothing sticks out "
                    "of the old outline but small things like a bolt or a hose at a joint.",
    # User 2026-12-07: hardly any hydraulics, since they would have to be animated and that cannot be done.
    "no_pistons": "There are no hydraulic pistons, cylinders, pumps or struts on the piece, at the joints or anywhere "
                  "else; joints are plain hinges, pins or sleeves.",
    "armour_red": "All armour plates are painted red, with their rims, frames, edges and tips. None is orange, yellow, "
                  "ochre or brown.",
    "yellow_small": "Yellow appears at most as small or narrow lights and warning stripes, not as large areas.",
    "worn_paint": "The paint is matt and worn (chipped edges, scratches, grime in the recesses), not clean, glossy or "
                  "plastic.",
    "nothing_else": "The picture shows only the piece, four times on plain white: no text, labels, arrows, emblems, "
                    "frames, lines between the cells, shadows on the ground or other parts.",
}
HULL_ONLY = {"no_eyes": "The hull has no eyes, eye box, lenses, visor or face, and no weapons, legs, wheels or tracks."}
WITH_HULL = {"matches_hull": "The piece's paint, metal and wear look like those of the finished hull in picture 3, as "
                             "parts of one machine."}


def picture(path):
    mime = "image/jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "image/png"
    return {"inlineData": {"mimeType": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}}


def main():
    if not PROJECT:
        sys.exit("no Vertex project: set GOOGLE_CLOUD_PROJECT or write renders/prologue/tripo/vertex-project.txt")
    args = sys.argv[1:]
    own = [args[k + 1] for k, word in enumerate(args) if word == "--own"]  # the machine's own rules
    args = [word for k, word in enumerate(args) if word != "--own" and (k == 0 or args[k - 1] != "--own")]
    sheet, redrawn, out, kind = args[:4]
    hull = args[4] if len(args) > 4 else None
    questions = {**QUESTIONS, **(HULL_ONLY if kind == "hull" else {}), **(WITH_HULL if hull else {})}
    if own:  # they replace the two statements about colour, which they overrule
        questions.pop("armour_red"); questions.pop("yellow_small")
        questions["own_rules"] = ("The piece follows this machine's own rules: armour is red but for what these rules "
                                  "say, and yellow or orange appears only where they allow it: " + " ".join(own))
    prompt = (
        "Picture 1 is a reference sheet of one piece of a small combat robot from a 1999 game, taken off the machine: "
        "four orthographic views in a 2x2 grid on white. Picture 2 is a redraw of that sheet for a remake: the same "
        "piece in the same four views with new detail."
        + (" Picture 3 is one view of the finished new hull of the same machine." if hull else "")
        + " You are the inspector of picture 2. Judge what would spoil a 3D model built from it, not small differences: "
          "a piece that is the same on both sides shows two side views that mirror each other, which is right, and a "
          "narrow light strip is not an eye unless lights form a face. Answer each statement with true or false:\n"
        + "\n".join(f"- {key}: {text}" for key, text in questions.items())
        + "\nThen list the faults: for every false statement one short sentence that says what is wrong and where (which "
          "cell, which part of the piece), worded as an order to the artist for the next attempt. No faults: an empty "
          "list.")
    schema = {"type": "OBJECT", "required": [*questions, "faults"],
              "properties": {**{key: {"type": "BOOLEAN"} for key in questions},
                             "faults": {"type": "ARRAY", "items": {"type": "STRING"}}}}
    parts = [picture(sheet), picture(redrawn)] + ([picture(hull)] if hull else []) + [{"text": prompt}]
    body = {"contents": [{"role": "user", "parts": parts}], "safetySettings": SAFETY,
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json", "responseSchema": schema}}
    answer = None
    for attempt in range(4):
        request = urllib.request.Request(URL, json.dumps(body).encode(), method="POST", headers={
            "Authorization": "Bearer " + token(), "x-goog-user-project": PROJECT,
            "Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                answer = json.load(response)
            break
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, e.read().decode(errors="replace")[:500], flush=True)
            if e.code not in (429, 500, 503):
                sys.exit(1)
        except (urllib.error.URLError, TimeoutError) as e:
            print("network", e, flush=True)
        time.sleep(15 * (attempt + 1))
    if answer is None:
        sys.exit("no answer")
    usage = answer.get("usageMetadata", {})
    usd = usage.get("promptTokenCount", 0) * PRICE_IN + (
        usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)) * PRICE_OUT
    text = "".join(p.get("text", "") for c in answer.get("candidates", []) for p in c.get("content", {}).get("parts", [])
                   if not p.get("thought"))
    try:
        verdict = json.loads(text)
    except ValueError:
        sys.exit("no verdict: " + text[:300])
    wrong = [key for key in questions if not verdict.get(key, False)]
    result = {"ok": not wrong, **{key: bool(verdict.get(key, False)) for key in questions},
              "faults": [f.strip() for f in verdict.get("faults", []) if f.strip()] if wrong else [],
              "model": MODEL, "usage": usage, "usd": round(usd, 4)}
    json.dump(result, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    bill = json.load(open(SPEND, encoding="utf-8")) if os.path.exists(SPEND) else {"total_usd": 0.0, "entries": []}
    bill["total_usd"] = round(bill["total_usd"] + usd, 4)
    bill["entries"].append({"when": datetime.datetime.now().isoformat(timespec="seconds"), "out": out, "usd": round(usd, 4)})
    json.dump(bill, open(SPEND, "w", encoding="utf-8"), indent=2)
    print("judged", redrawn, "ok" if not wrong else "faults: " + ", ".join(wrong), f"{usd:.4f} $", flush=True)


if __name__ == "__main__":
    main()
