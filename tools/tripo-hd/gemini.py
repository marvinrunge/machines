"""One Gemini (Vertex AI, gemini-3-pro-image) pass over a reference sheet for the Tripo remake.
    python gemini.py <sheet.png> <prompt.txt> <out.png> [extra reference ...]
Run with the Cloud SDK's bundled Python. Writes <out>.png and <out>.json (seconds, tokens, dollars); keeps the bill in
spend.json in renders/prologue/tripo."""
import base64, json, os, subprocess, sys, time, urllib.error, urllib.request, datetime

# The Vertex project: GOOGLE_CLOUD_PROJECT, else renders/prologue/tripo/vertex-project.txt (kept out of git).
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "renders", "prologue", "tripo")
PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT") or (
    open(os.path.join(WORK, "vertex-project.txt")).read().strip() if os.path.exists(os.path.join(WORK, "vertex-project.txt")) else "")
MODEL = "gemini-3-pro-image"
GCLOUD = os.path.expandvars(r"%LOCALAPPDATA%\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd")
URL = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/{MODEL}:generateContent"
SPEND = os.path.join(WORK, "spend.json")
PRICE_IN, PRICE_TEXT, PRICE_IMAGE = 2e-6, 12e-6, 120e-6
SAFETY = [{"category": c, "threshold": "BLOCK_ONLY_HIGH"} for c in
          ("HARM_CATEGORY_HATE_SPEECH", "HARM_CATEGORY_DANGEROUS_CONTENT", "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_SEXUALLY_EXPLICIT")]


def token():
    run = subprocess.run([GCLOUD, "auth", "application-default", "print-access-token"], capture_output=True, text=True)
    if run.returncode:
        sys.exit("no access token, run: gcloud auth application-default login")
    return run.stdout.strip().splitlines()[-1]


def cost(usage):
    usd = usage.get("promptTokenCount", 0) * PRICE_IN + usage.get("thoughtsTokenCount", 0) * PRICE_TEXT
    for d in usage.get("candidatesTokensDetails", []):
        usd += d.get("tokenCount", 0) * (PRICE_IMAGE if d.get("modality") == "IMAGE" else PRICE_TEXT)
    return usd


def main():
    if not PROJECT:
        sys.exit("no Vertex project: set GOOGLE_CLOUD_PROJECT or write renders/prologue/tripo/vertex-project.txt")
    sheet, prompt_path, out = sys.argv[1:4]
    parts = []
    for k, path in enumerate([sheet] + sys.argv[4:], 1):
        mime = "image/jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "image/png"
        if len(sys.argv) > 4:  # with references each picture is named, so the prompt can tell them apart by number
            parts.append({"text": f"Picture {k}:"})
        parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}})
    prompt = open(prompt_path, encoding="utf-8").read()
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "candidateCount": 1,
                                 "imageConfig": {"aspectRatio": os.environ.get("GEMINI_ASPECT", "1:1"), "imageSize": os.environ.get("GEMINI_SIZE", "2K")}},
            "safetySettings": SAFETY}
    start = time.time()
    answer = None
    for attempt in range(5):
        request = urllib.request.Request(URL, json.dumps(body).encode(), method="POST", headers={
            "Authorization": "Bearer " + token(), "x-goog-user-project": PROJECT, "Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                answer = json.load(response)
            break
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")[:500]
            print("HTTP", e.code, text, flush=True)
            if e.code not in (429, 500, 503):
                sys.exit(1)
        except (urllib.error.URLError, TimeoutError) as e:
            print("network", e, flush=True)
        time.sleep(20 * (attempt + 1))
    if answer is None:
        sys.exit("no answer")
    usage = answer.get("usageMetadata", {})
    usd = cost(usage)
    saved, text = False, []
    for c in answer.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p and not p.get("thought") and not saved:
                with open(out, "wb") as f:
                    f.write(base64.b64decode(p["inlineData"]["data"]))
                saved = True
            elif "text" in p and not p.get("thought"):
                text.append(p["text"])
    log = {"model": MODEL, "sheet": sheet, "prompt": prompt, "refs": sys.argv[4:], "seconds": round(time.time() - start, 1),
           "usage": usage, "usd": round(usd, 4), "text": "\n".join(text), "saved": saved,
           "finish": [c.get("finishReason") for c in answer.get("candidates", [])]}
    json.dump(log, open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    bill = json.load(open(SPEND, encoding="utf-8")) if os.path.exists(SPEND) else {"total_usd": 0.0, "entries": []}
    bill["total_usd"] = round(bill["total_usd"] + usd, 4)
    bill["entries"].append({"when": datetime.datetime.now().isoformat(timespec="seconds"), "out": out, "usd": round(usd, 4)})
    json.dump(bill, open(SPEND, "w", encoding="utf-8"), indent=2)
    print(("saved " + out) if saved else "NO IMAGE", f"{usd:.3f} $", log["finish"], log["text"][:300], flush=True)


if __name__ == "__main__":  # judge.py takes the project, the token and the bill from here
    main()
