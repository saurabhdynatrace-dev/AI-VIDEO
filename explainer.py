# ===== "How it works" animated tech explainer Shorts - Learn & Implement by Saurabh =====
# Runs on GitHub Actions (explainer.yml). Each run:
# 1) picks the next topic from TOPICS (no repeats - checked against earlier GitHub Releases)
# 2) the AI writes an analogy story (3 characters + steps + what the narrator says)
# 3) Kokoro voice (free, open-source) makes the teacher's voice
# 4) Manim draws the animation (explainer_scene.py) - characters, captions, flow bar, cards
# 5) soft "Wallpaper" music (Kevin MacLeod) -> YouTube Short + LinkedIn (8 AM run only)
import os, sys, re, json, time, subprocess, getpass, urllib.parse
import requests

ON_GITHUB = bool(os.environ.get("GITHUB_ACTIONS"))
TOPIC = os.environ.get("TOPIC", "").strip()
CHANNEL = "@learnbySaurabhSrivastava"
VOICE_NAME = "af_heart"          # Kokoro voice: af_heart (female), af_bella, am_michael (male), bf_emma (British)
VOICE_SPEED = 1.0
MUSIC_VOL = 0.07                 # same soft level as the old tech Shorts
OUT = "explain_out"; os.makedirs(OUT, exist_ok=True); os.makedirs(f"{OUT}/voice", exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))

TOPICS = [
    # how things work
    "How a REST API works", "What happens when you type a URL in the browser", "How login with JWT works",
    "How UPI payment works", "How caching with Redis works", "How a CDN works", "How a load balancer works",
    "How OAuth 'Login with Google' works", "How DNS works", "How HTTPS keeps data safe", "How webhooks work",
    "How rate limiting works", "How an API gateway works", "How microservices talk to each other",
    "How message queues work", "How database indexing works", "How database replication works",
    "How sharding works", "How cookies and sessions work", "How WebSockets work",
    # tech stacks / real apps
    "How WhatsApp delivers a message", "How YouTube streams a video", "How Netflix recommends a movie",
    "How a food delivery app finds a rider", "How Google search works", "How Uber matches a driver",
    # AI
    "How ChatGPT (an LLM) works", "What are tokens in an LLM", "How RAG (retrieval augmented generation) works",
    "How AI agents work", "How a vector database works", "How attention in transformers works",
    "How ChatGPT was trained", "What is MCP (Model Context Protocol)", "Prompting vs fine-tuning",
    "How AI image generation (diffusion) works",
    # data
    "How a SQL query runs inside a database", "How SQL JOIN works", "How an ETL pipeline works",
    "How Kafka works", "How a data warehouse like Snowflake works", "How Power BI refresh works",
    "OLTP vs OLAP", "How Git works", "How Docker containers work", "How Kubernetes runs apps",
    # comparisons
    "REST vs GraphQL", "SQL vs NoSQL", "Kafka vs RabbitMQ", "CPU vs GPU", "Monolith vs microservices",
]


def key(name, ask, required=False):
    v = os.environ.get(name, "").strip()
    if v: return v
    if ON_GITHUB:
        if required: raise SystemExit(f"Missing secret {name}: add it in repo Settings -> Secrets and variables -> Actions")
        return ""
    v = getpass.getpass(ask).strip()
    if required and not v: raise SystemExit(f"{name} is needed")
    return v


NVIDIA_KEY = key("NVIDIA_KEY", "Paste your NVIDIA API key (nvapi-...): ", required=True)
CF_TOKEN = key("CF_TOKEN", "Cloudflare token (backup AI) or Enter to skip: ")
CF_ID = os.environ.get("CF_ACCOUNT_ID", "").strip() or "31fdd1f22c348a91b6da9d4a4e9c3b64"
NV_MODELS = ["nvidia/nemotron-3-ultra-550b-a55b", "nvidia/nemotron-3.5-lightning-30b-a3b", "nvidia/nemotron-3.5-super-vl-120b-a12b"]
CF_MODELS = ["@cf/meta/llama-3.3-70b-instruct-fp8-fast"]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError(p.stderr[-2000:])
    return p.stdout


# ---------------- 1. AI ----------------
def parse_json(t):
    t = re.sub(r"<think>[\s\S]*?</think>", "", str(t or ""))
    t = re.sub(r"^```(?:json)?|```$", "", t.strip(), flags=re.M)
    return json.loads(t[t.find("{"): t.rfind("}") + 1])


def ask_ai(prompt, ok):
    last = None
    for m in NV_MODELS:
        try:
            r = requests.post("https://integrate.api.nvidia.com/v1/chat/completions", timeout=240,
                              headers={"Authorization": f"Bearer {NVIDIA_KEY}"},
                              json={"model": m, "temperature": 0.5, "max_tokens": 8000, "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status()
            d = parse_json(r.json()["choices"][0]["message"].get("content") or "")
            err = ok(d)
            if not err:
                print(f"  AI: {m}"); return d
            raise ValueError(err)
        except Exception as e:
            last = e; print(f"  {m} failed ({str(e)[:120]})")
    if CF_TOKEN:
        for m in CF_MODELS:
            try:
                r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{CF_ID}/ai/run/{m}", timeout=240,
                                  headers={"Authorization": f"Bearer {CF_TOKEN}"},
                                  json={"messages": [{"role": "user", "content": prompt}], "max_tokens": 3500})
                r.raise_for_status()
                d = parse_json(r.json()["result"]["response"])
                if not ok(d):
                    print(f"  AI: Cloudflare {m}"); return d
            except Exception as e:
                last = e; print(f"  cloudflare {m} failed ({str(e)[:120]})")
    raise RuntimeError(f"No AI model worked: {last}")


EXAMPLE = {
    "title": "How a REST API works", "hook_word": "REST API", "hook_sub": "explained with a restaurant",
    "intro_say": "What is a REST API? Imagine you are sitting in a restaurant.",
    "intro_bubble": "What is a REST API?",
    "place": "A restaurant", "booth": "KITCHEN",
    "characters": [{"id": "customer", "role": "CUSTOMER", "look": "casual", "means": "Your app"},
                   {"id": "waiter", "role": "WAITER", "look": "waiter", "means": "The API"},
                   {"id": "chef", "role": "CHEF", "look": "chef", "means": "The server"}],
    "steps": [
        {"say": "You are the customer. You sit down and say what you want.", "bubble": "Your app wants data",
         "do": [{"enter": ["customer"]}, {"talk": {"who": "customer", "text": "1 pizza, please!"}}]},
        {"say": "The waiter is the API. He takes your order and writes it in a format the kitchen understands.",
         "bubble": "The API takes the request",
         "do": [{"enter": ["waiter"]}, {"walk": {"to": "customer"}}, {"talk": {"who": "waiter", "text": "Noted!"}}]},
        {"say": "He carries your request to the kitchen. The chef is the server. He does the real work.",
         "bubble": "The request goes to the server",
         "do": [{"header": {"title": "REQUEST → RESPONSE", "sub": "The kitchen does the work"}}, {"flow": True},
                {"carry": {"to": "chef", "item": "paper", "text": "ORDER #42", "note": "1x Pizza"}}]},
        {"say": "In real life, that order is an HTTP request. GET, slash orders, slash forty two.",
         "bubble": "The real HTTP request",
         "do": [{"card": {"lines": ["GET /orders/42", "Host: api.foodapp.com", "Accept: application/json"], "color": "yellow"}}]},
        {"say": "The chef cooks the pizza and marks the order as ready.", "bubble": "The server does the work",
         "do": [{"work": {"who": "chef", "result": "READY ✓"}}]},
        {"say": "Then the waiter brings the food back to your table. That is the response.", "bubble": "The response comes back",
         "do": [{"carry": {"to": "customer", "item": "plate", "text": "200 OK"}}, {"flow_back": {"label": "RESPONSE"}}]},
        {"say": "So your app is the customer, the API is the waiter, and the server is the chef.", "bubble": "Who is who",
         "do": [{"map": ["Customer=Your app", "Waiter=The API", "Chef=The server", "Order=Request", "Food=Response"]}]},
        {"say": "And the four request types. GET reads the menu, POST places an order, PUT changes it, DELETE cancels it. Follow for more!",
         "bubble": "GET, POST, PUT, DELETE",
         "do": [{"chips": ["GET:read the menu", "POST:place an order", "PUT:change the order", "DELETE:cancel it"]}, {"cheer": {"text": "That's REST!"}}]}],
    "yt_title": "REST API Explained with a Restaurant 🍕 #shorts",
    "hook_line": "What really happens when an app calls an API?",
    "takeaway": "App = customer, API = waiter, server = chef. Request in, response out.",
}

LOOKS = ["casual", "waiter", "chef", "postman", "guard", "librarian", "teacher", "doctor", "worker", "manager", "student"]
ITEMS = ["paper", "box", "plate", "letter", "book", "key"]
ACTIONS = ["enter", "talk", "walk", "carry", "work", "flow", "flow_back", "header", "card", "map", "chips", "cheer"]


def check_spec(d):
    """returns '' if the story is usable, else the problem (sent back to the AI)"""
    try:
        if not d.get("title") or not d.get("steps") or not d.get("characters"): return "missing title/characters/steps"
        if len(d["characters"]) != 3: return "use exactly 3 characters"
        ids = [c.get("id") for c in d["characters"]]
        if len(set(ids)) != 3 or not all(ids): return "the 3 characters need different ids"
        for c in d["characters"]:
            if c.get("look") not in LOOKS: return f"look must be one of {LOOKS}"
        if not (6 <= len(d["steps"]) <= 9): return "use 6 to 9 steps"
        for s in d["steps"]:
            if not s.get("say") or not s.get("bubble"): return "every step needs say + bubble"
            for act in s.get("do", []):
                if not isinstance(act, dict) or len(act) != 1: return "each item in do must be an object with ONE action"
                name, val = next(iter(act.items()))
                if name not in ACTIONS: return f"unknown action {name}, use only {ACTIONS}"
                if name in ("talk", "work") and isinstance(val, dict) and val.get("who") not in ids: return f"{name}.who must be a character id"
                if name == "carry" and (not isinstance(val, dict) or val.get("to") not in (ids[0], ids[2])):
                    return "carry.to must be the FIRST or the THIRD character id"
        if not any("carry" in a for s in d["steps"] for a in s.get("do", []) if isinstance(a, dict)):
            return "the story needs at least one carry (the request moving)"
        return ""
    except Exception as e:
        return f"bad structure: {e}"


def make_spec(topic):
    prompt = f"""You are the script writer of a 45-60 second animated YouTube Short (vertical) explaining: "{topic}".
Channel: Learn & Implement by Saurabh (tech, data, AI). Audience: students, developers, data analysts in India.
The video explains the tech topic as an EVERYDAY ANALOGY STORY with 3 cartoon characters (like a restaurant: customer, waiter, chef),
then maps the story back to the real tech. Return ONLY valid JSON in EXACTLY this structure
(this is an example for another topic - make yours for "{topic}" with the analogy that fits it best):
{json.dumps(EXAMPLE, ensure_ascii=False)}

Rules:
- Pick ONE simple real-life analogy that fits "{topic}" (restaurant, post office, library, bank, school, hotel reception, courier, shop...).
- place: "A restaurant" style, max 22 chars. booth: the room of the THIRD character, max 12 chars (KITCHEN, VAULT, STOREROOM...).
- characters: EXACTLY 3. The FIRST sits at a table (the one who asks). The SECOND walks between them (the messenger).
  The THIRD works in the booth (the one who does the work). role max 10 chars UPPERCASE. means = the real tech it stands for (max 16 chars).
  look must be one of {LOOKS}.
- steps: 6 to 8 steps. "say" = what the narrator SAYS (natural spoken English, 10-28 words, numbers as words, no symbols like / or {{ }}).
  "bubble" = short summary, max 7 words.
- "do" = 1 to 3 actions per step, each an object with ONE key, only these:
  {{"enter": [character ids]}} | {{"talk": {{"who": id, "text": "max 18 chars"}}}} | {{"walk": {{"to": id}}}} (only the SECOND character walks)
  {{"carry": {{"to": FIRST or THIRD id, "item": one of {ITEMS}, "text": "max 12 chars label", "note": "max 12 chars"}}}} (the SECOND character carries it)
  {{"work": {{"who": id, "result": "max 12 chars e.g. READY ✓"}}}} | {{"flow": true}} (shows FIRST → SECOND → THIRD bar) | {{"flow_back": {{"label": "max 12 chars"}}}}
  {{"header": {{"title": "max 24 chars", "sub": "max 34 chars"}}}} | {{"card": {{"lines": ["max 6 lines, each max 28 chars: real code/request/JSON"], "color": "yellow|blue|green|purple|pink|orange|red"}}}}
  {{"map": ["Story thing=Real tech", "max 5 rows, each side max 14 chars"]}} | {{"chips": ["NAME:meaning", "max 4 items, NAME max 8 chars, meaning max 18 chars"]}}
  {{"cheer": {{"text": "max 18 chars"}}}}
- Story order: who asks -> messenger carries the request -> the worker works -> the result is carried back -> ONE card with the real tech
  -> map (story = tech) -> optional chips -> last step ends with "Follow for more!" and a cheer.
- yt_title: catchy YouTube title max 60 chars ending with #shorts. hook_line: one curiosity question. takeaway: one line summary.
- hook_word: 1-3 words shown big at the start. hook_sub: e.g. "explained with a post office". intro_say: 10-18 words that make people stay.
- Everything must be technically correct."""
    last_err = ""
    for attempt in range(3):
        p = prompt + (f"\nYour previous answer had this problem, fix it: {last_err}" if last_err else "")
        try:
            d = ask_ai(p, check_spec)
        except Exception as e:
            last_err = str(e)[:200]; continue
        last_err = check_spec(d)
        if not last_err: return d
    raise RuntimeError(f"story not usable: {last_err}")


# ---------------- 2. TOPIC (no repeats) ----------------
def previous_titles():
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    if not repo: return []
    names = []
    for page in range(1, 11):
        try:
            rows = requests.get(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}", timeout=30,
                                headers={"Authorization": f"Bearer {tok}"} if tok else {}).json()
        except Exception:
            break
        if not isinstance(rows, list) or not rows: break
        names += [x.get("name", "") for x in rows if x.get("tag_name", "").startswith("explain-")]
        if len(rows) < 100: break
    return names


def pick_topic():
    names = previous_titles()
    done = {n.strip().lower() for n in names}
    for t in TOPICS:
        if t.lower() not in done: return t
    # the fixed list is used up -> the AI suggests a NEW topic that was not made before
    d = ask_ai(f"""Suggest ONE new topic for an animated "how it works" tech explainer video for students, developers and data analysts
(system design, APIs, web, databases, cloud, AI/ML, data engineering, popular apps and how they work behind the scenes).
Format like: "How X works" or "A vs B". It must be different from all of these earlier videos: {json.dumps(names[:300], ensure_ascii=False)}
Return ONLY valid JSON: {{"topic": "max 10 words"}}""", lambda x: "" if str(x.get("topic", "")).strip() else "missing topic")
    return d["topic"].strip()


# ---------------- 3. VOICE (Kokoro, free & open-source) ----------------
def make_voices(spec):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    tts = Kokoro(os.path.join(HERE, "kokoro-v1.0.onnx"), os.path.join(HERE, "voices-v1.0.bin"))
    items = [("intro", spec.get("intro_say") or spec.get("hook_line") or spec["title"])] + \
            [(f"s{i}", s["say"]) for i, s in enumerate(spec["steps"])] + \
            [("outro", "Subscribe to Learn and Implement by Saurabh, for a new tech explainer every day!")]
    voice = {}
    for k, text in items:
        text = re.sub(r"[{}<>/\\|_*#`]", " ", text)
        audio, sr = tts.create(text, voice=VOICE_NAME, speed=VOICE_SPEED, lang="en-gb" if VOICE_NAME.startswith("b") else "en-us")
        p = os.path.abspath(f"{OUT}/voice/{k}.wav"); sf.write(p, audio, sr)
        voice[k] = {"file": p, "dur": len(audio) / sr}
        print(f"  {k}: {voice[k]['dur']:.1f}s")
    return voice


# ---------------- 4. MUSIC ----------------
def get_music():
    for b in ("https://incompetech.com/music/royalty-free/mp3-royaltyfree/",
              "https://aux.incompetech.com/music/royalty-free/mp3-royaltyfree/"):
        try:
            r = requests.get(b + urllib.parse.quote("Wallpaper.mp3"), timeout=60, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200 and len(r.content) > 100000:
                p = f"{OUT}/music.mp3"; open(p, "wb").write(r.content); return p
        except Exception:
            pass
    return None


# ---------------- 5. YOUTUBE ----------------
def upload_youtube(video, title, description, privacy):
    cid, csec, rtok = (os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "TECH_YT_REFRESH_TOKEN"))
    if not (cid and csec and rtok):
        print("YouTube secrets missing -> not uploading"); return None
    tok = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"})
    tok.raise_for_status()
    access = tok.json()["access_token"]
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "categoryId": "27",
                        "tags": ["how it works", "system design", "tech explained", "api", "ai", "data", "programming", "shorts"]},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
    size = os.path.getsize(video)
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {access}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                      data=json.dumps(meta), timeout=60)
    r.raise_for_status()
    with open(video, "rb") as f:
        up = requests.put(r.headers["Location"], data=f, timeout=900,
                          headers={"Authorization": f"Bearer {access}", "Content-Type": "video/mp4"})
    up.raise_for_status()
    vid = up.json()["id"]
    print(f"uploaded to YouTube ({privacy}): https://youtube.com/shorts/{vid}")
    return vid


# ---------------- 6. LINKEDIN (personal profile, secret LINKEDIN_TOKEN) ----------------
LI_VERSIONS = ["202611", "202610", "202609", "202608", "202606", "202604"]


def li_text(t):
    return re.sub(r"([\\|{}@\[\]()<>#*_~])", r"\\\1", t)


def linkedin_wanted():
    mode = os.environ.get("LINKEDIN_POST", "auto").strip().lower()
    if mode in ("yes", "true", "1"): return True
    if mode in ("no", "false", "0"): return False
    ist_hour = (time.gmtime().tm_hour + 5 + (1 if time.gmtime().tm_min >= 30 else 0)) % 24
    return 7 <= ist_hour <= 9          # auto: only the 8 AM run


def linkedin_text(spec):
    """the LinkedIn post: hook, the analogy (who is who), the steps, the takeaway, a question, hashtags"""
    parts = [f"🧠 {spec['title']}", spec.get("hook_line", "")]
    chars = [c for c in spec.get("characters", []) if c.get("role") and c.get("means")]
    if chars:
        parts.append(f"Think of it like {spec.get('place', 'a story').lower()}:\n" +
                     "\n".join(f"🔹 {c['role'].title()} = {c['means']}" for c in chars[:3]))
    steps = [s.get("bubble", "") for s in spec.get("steps", []) if s.get("bubble")]
    if steps:
        nums = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]
        parts.append("How it works:\n" + "\n".join(f"{nums[i]} {b}" for i, b in enumerate(steps[:6])))
    if spec.get("takeaway"): parts.append(f"💡 {spec['takeaway']}")
    parts.append("👇 Which topic should I explain next? Tell me in the comments.")
    body = "\n\n".join(x for x in parts if x) + "\n\n"
    return (li_text(body) + " ".join("{hashtag|\\#|%s}" % t for t in ("tech", "systemdesign", "howitworks", "ai", "learning")))[:2990]


def post_linkedin(video, spec):
    tok = os.environ.get("LINKEDIN_TOKEN", "").strip()
    if not tok:
        print("LINKEDIN_TOKEN missing -> not posting to LinkedIn"); return None
    auth = {"Authorization": f"Bearer {tok}"}
    me = requests.get("https://api.linkedin.com/v2/userinfo", headers=auth, timeout=30)
    if me.status_code == 401:
        print("LinkedIn token expired -> make a new one and update the LINKEDIN_TOKEN secret"); return None
    me.raise_for_status()
    author = "urn:li:person:" + me.json()["sub"]
    data = open(video, "rb").read()
    last = None
    for ver in LI_VERSIONS:
        h = {**auth, "LinkedIn-Version": ver, "X-Restli-Protocol-Version": "2.0.0", "Content-Type": "application/json"}
        r = requests.post("https://api.linkedin.com/rest/videos?action=initializeUpload", headers=h, timeout=60, json={
            "initializeUploadRequest": {"owner": author, "fileSizeBytes": len(data), "uploadCaptions": False, "uploadThumbnail": False}})
        if r.status_code in (400, 426) and "version" in r.text.lower():
            last = r.text[:150]; continue
        r.raise_for_status()
        v = r.json()["value"]
        etags = []
        for part in v["uploadInstructions"]:
            up = requests.put(part["uploadUrl"], data=data[part["firstByte"]: part["lastByte"] + 1], timeout=300,
                              headers={"Content-Type": "application/octet-stream"})
            up.raise_for_status()
            etags.append(up.headers.get("ETag", "").strip('"'))
        requests.post("https://api.linkedin.com/rest/videos?action=finalizeUpload", headers=h, timeout=60, json={
            "finalizeUploadRequest": {"video": v["video"], "uploadToken": v.get("uploadToken", ""), "uploadedPartIds": etags}}).raise_for_status()
        for _ in range(30):
            st = requests.get("https://api.linkedin.com/rest/videos/" + urllib.parse.quote(v["video"], safe=""), headers=h, timeout=30)
            status = st.json().get("status", "") if st.ok else ""
            if status == "AVAILABLE": break
            if status == "PROCESSING_FAILED": raise RuntimeError("LinkedIn could not process the video")
            time.sleep(10)
        text = linkedin_text(spec)
        p = requests.post("https://api.linkedin.com/rest/posts", headers=h, timeout=60, json={
            "author": author, "commentary": text, "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
            "content": {"media": {"title": spec["title"][:200], "id": v["video"]}},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False})
        p.raise_for_status()
        print(f"posted to LinkedIn: {p.headers.get('x-restli-id', 'ok')}")
        return p.headers.get("x-restli-id")
    raise RuntimeError(f"no LinkedIn API version accepted: {last}")


# ---------------- RUN ----------------
if not TOPIC:
    TOPIC = pick_topic()
print("topic:", TOPIC)
print("1/4 AI writes the storyboard...")
SPEC = make_spec(TOPIC)
print(json.dumps(SPEC, indent=1, ensure_ascii=False)[:3000])

print("2/4 teacher's voice (Kokoro)...")
VOICE = make_voices(SPEC)

print("3/4 drawing the animation (Manim)...")
work = os.path.abspath(OUT)
SPEC["channel"] = CHANNEL
json.dump(SPEC, open(f"{work}/spec.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(VOICE, open(f"{work}/voice.json", "w", encoding="utf-8"))
p = subprocess.run(["manim", "-qh", "--disable_caching", "--media_dir", f"{work}/media", "-o", "anim.mp4",
                    os.path.join(HERE, "explainer_scene.py"), "Explainer"], cwd=work, capture_output=True, text=True)
print(p.stdout[-1500:])
if p.returncode != 0:
    raise SystemExit("Manim failed:\n" + p.stderr[-3000:])
anim = subprocess.run(["find", f"{work}/media", "-name", "anim.mp4"], capture_output=True, text=True).stdout.split()[0]

print("4/4 soft music...")
final = f"{OUT}/explainer.mp4"
music = get_music() if MUSIC_VOL > 0 else None
CREDIT = ""
if music:
    run(["ffmpeg", "-y", "-i", anim, "-stream_loop", "-1", "-i", music, "-filter_complex",
         f"[1:a]volume={MUSIC_VOL}[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", final])
    CREDIT = ('Music: "Wallpaper" Kevin MacLeod (incompetech.com)\n'
              "Licensed under Creative Commons: By Attribution 4.0 License\nhttp://creativecommons.org/licenses/by/4.0/")
else:
    run(["ffmpeg", "-y", "-i", anim, "-c", "copy", final])
print("DONE ->", final)

TITLE = SPEC.get("yt_title") or f"{SPEC['title']} #shorts"
if "#shorts" not in TITLE.lower(): TITLE = TITLE[:90] + " #shorts"
DESC = (f"{SPEC.get('hook_line', '')}\n\n" + "\n".join(f"• {s['bubble']}" for s in SPEC["steps"]) +
        f"\n\n{SPEC.get('takeaway', '')}\n\nNew 'how it works' explainer every day - subscribe!\n\n"
        "#tech #systemdesign #howitworks #ai #programming #shorts" + (f"\n\n{CREDIT}" if CREDIT else ""))
open(f"{OUT}/title.txt", "w", encoding="utf-8").write(TOPIC)          # release name = topic (used to avoid repeats)
open(f"{OUT}/release_notes.txt", "w", encoding="utf-8").write(f"{TITLE}\n\n{DESC}")
if os.environ.get("YT_UPLOAD", "").lower() in ("yes", "true", "1"):
    try:
        upload_youtube(final, TITLE, DESC, os.environ.get("YT_PRIVACY", "public") or "public")
    except Exception as e:
        print("YouTube upload failed (video is still saved):", str(e)[:300])
if linkedin_wanted():
    try:
        post_linkedin(final, SPEC)
    except Exception as e:
        print("LinkedIn post failed (the video is still saved):", str(e)[:300])
