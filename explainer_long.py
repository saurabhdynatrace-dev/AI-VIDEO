# ===== LONG "How it works" explainer videos (16:9, 5-8 minutes, chapters) - Learn & Implement by Saurabh =====
# Runs on GitHub Actions (explainer-long.yml). Each run:
# 1) picks the next topic from TOPICS (no repeats - checked against earlier "long-" GitHub Releases)
# 2) the AI writes a chaptered analogy story (3 characters + steps + what the narrator says per chapter)
# 3) Kokoro voice (free, open-source) makes the teacher's voice
# 4) Manim draws the animation (long_scene.py) - characters, chapter screens, captions, code cards, bar charts, recap
# 5) the same soft "Wallpaper" music as the Shorts -> YouTube (normal video, with chapter timestamps + thumbnail)
import os, sys, re, json, time, subprocess, getpass, urllib.parse
import requests

ON_GITHUB = bool(os.environ.get("GITHUB_ACTIONS"))
TOPIC = os.environ.get("TOPIC", "").strip()
CHANNEL = "@learnbySaurabhSrivastava"
VOICE_NAME = "af_heart"          # Kokoro voice: af_heart (female), af_bella, am_michael (male), bf_emma (British)
VOICE_SPEED = 1.0
MUSIC_VOL = 0.07                 # same soft level as the old tech Shorts
OUT = "long_out"; os.makedirs(OUT, exist_ok=True); os.makedirs(f"{OUT}/voice", exist_ok=True)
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
    t = t[t.find("{"): t.rfind("}") + 1]
    if not t: raise ValueError("empty reply")
    try:
        return json.loads(t)
    except Exception:
        # small repairs for common AI mistakes: trailing commas, missing commas between items
        fx = re.sub(r",\s*([}\]])", r"\1", t)
        fx = re.sub(r'(["}\]0-9el])\s*\n\s*(["{\[])', r"\1,\n\2", fx)
        fx = re.sub(r"}\s*{", "},{", fx)
        return json.loads(fx)


def ask_ai(prompt, ok):
    last = None
    for m in NV_MODELS:
        try:
            r = requests.post("https://integrate.api.nvidia.com/v1/chat/completions", timeout=240,
                              headers={"Authorization": f"Bearer {NVIDIA_KEY}"},
                              json={"model": m, "temperature": 0.5, "max_tokens": 16000,
                                    "messages": [{"role": "system", "content": "detailed thinking off. Reply with valid JSON only."},
                                                 {"role": "user", "content": prompt}]})
            r.raise_for_status()
            msg = r.json()["choices"][0]["message"]
            d = parse_json(msg.get("content") or msg.get("reasoning_content") or "")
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
    "title": "How Caching with Redis Works (Complete Guide)", "hook_word": "REDIS CACHE", "hook_sub": "explained with a library",
    "intro_say": "Why does Instagram load your feed in a blink, while some apps make you wait? The secret is caching. Let's understand it with a simple library story, step by step.",
    "intro_bubble": "Why are some apps instant?",
    "place": "A library", "booth": "ARCHIVE",
    "characters": [{"id": "student", "role": "STUDENT", "look": "student", "means": "Your app"},
                   {"id": "librarian", "role": "LIBRARIAN", "look": "librarian", "means": "Server + cache"},
                   {"id": "keeper", "role": "ARCHIVIST", "look": "worker", "means": "The database"}],
    "agenda": ["The slow archive problem", "What a cache is", "Cache hit vs cache miss", "Expiry and eviction", "Best practices"],
    "chapters": [
        {"name": "The slow archive problem",
         "steps": [
             {"say": "Imagine a student in a big library. She asks the librarian for a popular book. That is your app sending a request.",
              "bubble": "The app asks for data",
              "do": [{"enter": ["student", "librarian", "keeper"]}, {"talk": {"who": "student", "text": "Book 7, please!"}}, {"flow": True}]},
             {"say": "The librarian walks all the way to the archive in the basement. The archivist searches the shelves. This is the database reading from disk.",
              "bubble": "The database is slow",
              "do": [{"carry": {"to": "keeper", "item": "paper", "text": "GET book 7", "note": "find it"}}, {"work": {"who": "keeper", "result": "FOUND ✓"}}]},
             {"say": "Then she carries the book back. It works, but every request takes a long walk. In real apps that can be two hundred milliseconds or more.",
              "bubble": "Every request = long walk",
              "do": [{"carry": {"to": "student", "item": "book", "text": "200 ms"}}, {"flow_back": {"label": "SLOW"}}]}]},
        {"name": "What a cache is",
         "steps": [
             {"say": "So the librarian gets smart. She keeps copies of the most asked books on her own desk. That desk is the cache, and Redis keeps it in memory.",
              "bubble": "Cache = fast copy in memory",
              "do": [{"talk": {"who": "librarian", "text": "I'll keep a copy!"}}, {"map": ["Desk copy=Redis cache", "Archive=Database", "Long walk=Disk read"]}]},
             {"say": "Memory is thousands of times faster than disk. Look at the difference.",
              "bubble": "Memory beats disk", "do": [{"compare": [{"label": "Database", "value": 200}, {"label": "Redis", "value": 1}], "unit": "ms"}]},
             {"say": "This pattern is called cache aside. Here is what it looks like in code.", "bubble": "The cache-aside pattern",
              "do": [{"card": {"lines": ["data = redis.get(key)", "if data is None:", "    data = db.query(...)", "    redis.set(key, data, ex=300)", "return data"], "color": "purple"}}]}]}],
    "recap_say": "Quick recap. A cache keeps hot data in memory. On a miss, read the database and save a copy. On a hit, answer in a millisecond.",
    "recap_bubble": "Quick recap",
    "recap": ["Cache = fast copy in memory", "Miss: read DB, save a copy", "Hit: answer in about 1 ms"],
    "yt_title": "How Caching with Redis Works - Explained Simply (Complete Guide)",
    "hook_line": "Why do some apps load instantly while others make you wait?",
    "takeaway": "A cache keeps hot data in memory, so most requests never touch the slow database.",
    "tags": ["redis", "caching", "system design", "backend", "database"],
}

LOOKS = ["casual", "waiter", "chef", "postman", "guard", "librarian", "teacher", "doctor", "worker", "manager", "student"]
ITEMS = ["paper", "box", "plate", "letter", "book", "key"]
ACTIONS = ["enter", "talk", "walk", "carry", "work", "flow", "flow_back", "header", "card", "map", "chips", "list", "compare", "cheer"]


def check_plan(d):
    try:
        if not d.get("title") or not isinstance(d.get("agenda"), list) or len(d["agenda"]) < 4: return "need title + agenda with 5 chapter names"
        chars = d.get("characters") or []
        if len(chars) != 3: return "use exactly 3 characters"
        ids = [c.get("id") for c in chars]
        if len(set(ids)) != 3 or not all(ids): return "the 3 characters need different ids"
        for c in chars:
            if c.get("look") not in LOOKS: return f"look must be one of {LOOKS}"
        if not d.get("place") or not d.get("booth"): return "need place + booth"
        return ""
    except Exception as e:
        return f"bad structure: {e}"


def check_chapter_for(ids):
    def check(ch):
        try:
            if not ch.get("name") or not ch.get("steps"): return "chapter needs name + steps"
            if not (2 <= len(ch["steps"]) <= 6): return "use 3 to 5 steps"
            for s in ch["steps"]:
                if not s.get("say") or not s.get("bubble"): return "every step needs say + bubble"
                for act in s.get("do", []):
                    if not isinstance(act, dict) or not act: return "each item in do must be an object with ONE action"
                    name = next(iter(act))
                    val = act[name]
                    if name not in ACTIONS: return f"unknown action {name}, use only {ACTIONS}"
                    if name in ("talk", "work") and isinstance(val, dict) and val.get("who") not in ids: return f"{name}.who must be one of {ids}"
                    if name == "carry" and (not isinstance(val, dict) or val.get("to") not in (ids[0], ids[2])):
                        return f"carry.to must be {ids[0]} or {ids[2]}"
            return ""
        except Exception as e:
            return f"bad structure: {e}"
    return check


def check_spec(d):
    """final check of the whole story - only prints a note, never stops the run"""
    try:
        words = len((d.get("intro_say") or "").split()) + len((d.get("recap_say") or "").split()) + \
                sum(len(s["say"].split()) for ch in d["chapters"] for s in ch["steps"])
        return "" if words >= 650 else f"short script ({words} spoken words)"
    except Exception as e:
        return f"bad structure: {e}"


ANIM_RULES = f"""- "say" = what the narrator SAYS: natural spoken English, 25-45 words, numbers written as words, no symbols like / or {{ }}.
- "bubble" = short summary, max 7 words.
- "do" = 1 to 3 actions per step, each an object with ONE key, only these:
  {{"enter": [character ids]}} | {{"talk": {{"who": id, "text": "max 18 chars"}}}} | {{"walk": {{"to": id}}}} (only the SECOND character walks)
  {{"carry": {{"to": FIRST or THIRD character id, "item": one of {ITEMS}, "text": "max 12 chars label", "note": "max 12 chars"}}}} (the SECOND character carries it)
  {{"work": {{"who": id, "result": "max 12 chars e.g. READY ✓"}}}} | {{"flow": true}} | {{"flow_back": {{"label": "max 12 chars"}}}}
  {{"header": {{"title": "max 34 chars", "sub": "max 44 chars"}}}}
  {{"card": {{"lines": ["max 7 lines, each max 32 chars: real code, request, JSON or key facts"], "color": "yellow|blue|green|purple|pink|orange|red"}}}}
  {{"map": ["Story thing=Real tech", "max 5 rows, each side max 16 chars"]}} | {{"chips": ["NAME:meaning", "max 4, NAME max 8 chars, meaning max 22 chars"]}}
  {{"list": ["max 5 short items, each max 38 chars"]}} | {{"compare": [{{"label": "max 14 chars", "value": number}}, "max 4"], "unit": "ms|%|GB|..."}} (only real, typical numbers)
  {{"cheer": {{"text": "max 20 chars"}}}}
- Mix the STORY (talk/carry/work - the characters acting out the analogy) with the REAL TECH (card/map/list/compare/chips).
  Every chapter must have at least one story action AND at least one real-tech action.
- Everything must be technically correct. No made-up statistics: use only well-known typical numbers."""


def make_spec(topic):
    # step 1: the plan (titles, intro, analogy + 3 characters, chapter names, recap) - small JSON, rarely broken
    plan_example = {k: v for k, v in EXAMPLE.items() if k != "chapters"}
    plan = None; last = ""
    for attempt in range(3):
        try:
            plan = ask_ai(f"""You plan a 6-8 minute animated YouTube video (16:9) explaining: "{topic}".
Channel: Learn & Implement by Saurabh (tech, data, AI). Audience: students, developers and data analysts in India.
The whole video explains the tech as ONE EVERYDAY ANALOGY STORY with 3 cartoon characters (like a restaurant: customer, waiter, chef),
and maps the story back to the real tech in every chapter.
Return ONLY valid JSON with exactly these keys (example for another topic - make yours for "{topic}"):
{json.dumps(plan_example, ensure_ascii=False)}
Rules: pick ONE simple analogy that fits "{topic}" (restaurant, post office, library, bank, school, hotel reception, courier, shop...).
place: "A library" style, max 22 chars. booth: the room of the THIRD character, max 12 chars.
characters: EXACTLY 3. The FIRST sits at a table (the one who asks). The SECOND walks between them (the messenger).
The THIRD works in the booth (the one who does the work). role max 10 chars UPPERCASE. means = the real tech (max 16 chars).
look must be one of {LOOKS}.
"agenda" = 5 chapter names that build like a story (the problem, the core idea, how it works step by step,
a real example, pitfalls / best practices), each max 34 chars. intro_say 30-45 words (hook question first). recap: 5 short points.
recap_say 30-50 words. yt_title: searchable, max 80 chars, e.g. "How X Works - Explained Simply". tags: 5-8 search tags.
hook_word: 1-3 words shown big. hook_sub: e.g. "explained with a post office". Everything technically correct."""
                          + (f"\nYour previous answer had this problem, fix it: {last}" if last else ""), check_plan)
            break
        except Exception as e:
            last = str(e)[:200]; print(f"  plan try {attempt + 1} failed: {last}")
    if plan is None:
        raise RuntimeError(f"plan not usable: {last}")
    plan["agenda"] = [str(x) for x in plan["agenda"][:6]]
    ids = [c["id"] for c in plan["characters"][:3]]
    who = "; ".join(f'{c["id"]} = {c.get("role")} ({c.get("look")}) stands for {c.get("means")}' for c in plan["characters"][:3])
    print("  plan:", plan.get("place"), ids, plan["agenda"])
    # step 2: each chapter separately (shorter JSON = far fewer AI mistakes)
    ch_example = EXAMPLE["chapters"][0]
    chapters = []
    for i, name in enumerate(plan["agenda"]):
        before = "; ".join(f"{c['name']}: " + " ".join(s["say"] for s in c["steps"])[:300] for c in chapters[-2:])
        prompt = f"""You write chapter {i + 1} of {len(plan['agenda'])} of an animated explainer video about "{topic}".
The video is an analogy story: {plan.get("place")}. The booth (room of the third character) is: {plan.get("booth")}.
The 3 characters (use ONLY these ids): {who}.
FIRST = {ids[0]} (sits at the table), SECOND = {ids[1]} (walks and carries things), THIRD = {ids[2]} (works in the booth).
All chapters: {json.dumps(plan['agenda'], ensure_ascii=False)}
This chapter: "{name}". Earlier chapters (do not repeat them): {before or "(this is the first chapter)"}
Return ONLY valid JSON like this example (for another topic and other characters):
{json.dumps(ch_example, ensure_ascii=False)}
Rules:
- "name" = "{name}". 3 to 5 steps. Total spoken words in this chapter: 140-200.
{ANIM_RULES}"""
        last = ""
        for attempt in range(3):
            try:
                ch = ask_ai(prompt + (f"\nYour previous answer had this problem, fix it: {last}" if last else ""), check_chapter_for(ids))
                ch["name"] = name
                chapters.append(ch); break
            except Exception as e:
                last = str(e)[:200]; print(f"  chapter {i + 1} try {attempt + 1} failed: {last}")
        else:
            print(f"  chapter {i + 1} skipped")
        print(f"  chapter {i + 1}/{len(plan['agenda'])} ready" if chapters and chapters[-1]["name"] == name else "")
    if len(chapters) < 3:
        raise RuntimeError("storyboard not usable: fewer than 3 chapters could be written")
    spec = dict(plan); spec["chapters"] = chapters; spec["agenda"] = [c["name"] for c in chapters]
    err = check_spec(spec)
    if err: print("  note:", err)
    return spec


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
        names += [x.get("name", "") for x in rows if x.get("tag_name", "").startswith("long-")]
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
    steps = [s for ch in spec["chapters"] for s in ch["steps"]]
    items = [("intro", spec.get("intro_say") or spec.get("hook_line") or spec["title"])] + \
            [(f"s{i}", s["say"]) for i, s in enumerate(steps)] + \
            [("recap", spec.get("recap_say") or "Quick recap."),
             ("outro", "If this helped, subscribe to Learn and Implement by Saurabh, for more tech explained simply!")]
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


# ---------------- 4b. THUMBNAIL ----------------
THUMB = f"{OUT}/thumb.png"


def make_thumbnail(spec, path):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1280, 720
    im = Image.new("RGB", (W, H), (11, 16, 32)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(11 + 20 * t), int(16 + 10 * t), int(32 + 50 * t)))
    d.ellipse([-200, -250, 500, 450], fill=(29, 78, 216)); d.ellipse([850, 300, 1500, 950], fill=(88, 28, 135))
    im = im.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(60)); d = ImageDraw.Draw(im)
    fb = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    def fit(text, max_w, size):
        while size > 30:
            f = ImageFont.truetype(fb, size)
            if d.textlength(text, font=f) <= max_w: return f
            size -= 4
        return ImageFont.truetype(fb, 30)
    word = (spec.get("hook_word") or spec["title"]).upper()[:18]
    f1 = fit(word, 1180, 170)
    d.text(((W - d.textlength(word, font=f1)) / 2, 170), word, font=f1, fill=(250, 204, 21), stroke_width=8, stroke_fill=(0, 0, 0))
    sub = (spec.get("hook_sub") or "explained simply").upper()[:30]
    f2 = fit(sub, 1100, 70)
    d.text(((W - d.textlength(sub, font=f2)) / 2, 400), sub, font=f2, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
    tag = "EXPLAINED SIMPLY"; f3 = ImageFont.truetype(fb, 40)
    tw = d.textlength(tag, font=f3)
    d.rounded_rectangle([(W - tw) / 2 - 30, 540, (W + tw) / 2 + 30, 610], 30, fill=(239, 68, 68))
    d.text(((W - tw) / 2, 552), tag, font=f3, fill=(255, 255, 255))
    im.save(path)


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
                        "tags": (SPEC.get("tags") or [])[:8] + ["how it works", "tech explained", "system design", "programming"]},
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
    print(f"uploaded to YouTube ({privacy}): https://youtu.be/{vid}")
    try:   # custom thumbnail (works only if the channel is phone-verified)
        with open(THUMB, "rb") as f:
            t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", data=f, timeout=120,
                              headers={"Authorization": f"Bearer {access}", "Content-Type": "image/png"})
        print("thumbnail:", "set" if t.ok else f"not set ({t.status_code} {t.text[:150]})")
    except Exception as ex:
        print("thumbnail not set:", str(ex)[:150])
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
        text = (li_text(f"{spec.get('hook_line', spec['title'])}\n\n{spec.get('takeaway', '')}\n\n"
                        f"More 'how it works' shorts every day on YouTube: {CHANNEL}\n\n")
                + " ".join("{hashtag|\\#|%s}" % t for t in ("tech", "systemdesign", "ai", "dataanalytics", "learning")))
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
                    os.path.join(HERE, "long_scene.py"), "LongExplainer"], cwd=work, capture_output=True, text=True)
print(p.stdout[-1500:])
if p.returncode != 0:
    raise SystemExit("Manim failed:\n" + p.stderr[-3000:])
anim = subprocess.run(["find", f"{work}/media", "-name", "anim.mp4"], capture_output=True, text=True).stdout.split()[0]

print("4/4 soft music...")
final = f"{OUT}/long.mp4"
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

TITLE = (SPEC.get("yt_title") or SPEC["title"]).replace("#shorts", "").strip()[:100]
marks = json.load(open(f"{work}/chapters.json", encoding="utf-8")) if os.path.exists(f"{work}/chapters.json") else []
def ts(sec):
    sec = int(sec); return f"{sec // 60}:{sec % 60:02d}"
CHAP = "\n".join(f"{ts(t)} {name}" for name, t in marks) if len(marks) >= 3 else ""
DESC = (f"{SPEC.get('hook_line', '')}\n\n{SPEC.get('takeaway', '')}\n\n" + (f"Chapters:\n{CHAP}\n\n" if CHAP else "") +
        "Key points:\n" + "\n".join(f"• {r}" for r in SPEC.get("recap", [])) +
        f"\n\nShort versions every day: {CHANNEL}\nSubscribe for more 'how it works' videos!\n\n"
        "#howitworks #systemdesign #programming #tech" + (f"\n\n{CREDIT}" if CREDIT else ""))
make_thumbnail(SPEC, THUMB)
open(f"{OUT}/title.txt", "w", encoding="utf-8").write(TOPIC)          # release name = topic (used to avoid repeats)
open(f"{OUT}/release_notes.txt", "w", encoding="utf-8").write(f"{TITLE}\n\n{DESC}")
print(DESC)
if os.environ.get("YT_UPLOAD", "").lower() in ("yes", "true", "1"):
    try:
        upload_youtube(final, TITLE, DESC, os.environ.get("YT_PRIVACY", "public") or "public")
    except Exception as e:
        print("YouTube upload failed (video is still saved):", str(e)[:300])
