# ===== TUTORIAL long videos (16:9, chapters) - Learn & Implement by Saurabh =====
# Runs on GitHub Actions (tutorial.yml). No AI writes anything here - the scripts are written by hand
# (researched + checked) and pasted into the tutorials/ folder as .json files. Each run:
# 1) takes the next script from tutorials/ that has not been made yet (checked against earlier "tut-" GitHub Releases)
# 2) Kokoro voice (same voice as the other videos) reads it
# 3) Manim draws the tutorial (tutorial_scene.py) - browser steps, code editor, terminal, checklists, chapter screens
# 4) the same soft "Wallpaper" music -> LinkedIn post with the video (YouTube optional: chapters, links + code)
# If the folder has no new script, the run stops without making a video.
import os, sys, re, json, time, subprocess, glob, urllib.parse
import requests

TOPIC = ""
SCRIPT = os.environ.get("SCRIPT", "").strip()      # optional: a file name in tutorials/ to make now
CHANNEL = "@learnbySaurabhSrivastava"
VOICE_NAME = "af_heart"          # same Kokoro voice as the Shorts and long videos
VOICE_SPEED = 1.0
MUSIC_VOL = 0.07                 # same soft level as the other videos
OUT = "tut_out"; os.makedirs(OUT, exist_ok=True); os.makedirs(f"{OUT}/voice", exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "tutorials")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError(p.stderr[-2000:])
    return p.stdout


# ---------------- 1. WHICH SCRIPT (no repeats) ----------------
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
        names += [x.get("name", "") for x in rows if x.get("tag_name", "").startswith("tut-")]
        if len(rows) < 100: break
    return names


def pick_script():
    files = sorted(glob.glob(os.path.join(FOLDER, "*.json")))
    if SCRIPT:
        p = SCRIPT if os.path.isabs(SCRIPT) else os.path.join(FOLDER, os.path.basename(SCRIPT))
        if not p.endswith(".json"): p += ".json"
        if not os.path.exists(p): raise SystemExit(f"script not found: {p}")
        return p
    done = {n.strip().lower() for n in previous_titles()}
    for p in files:
        if os.path.basename(p)[:-5].lower() not in done: return p
    return None


def check_script(d):
    """returns '' if the script is usable, else the problem"""
    try:
        if not d.get("title") or not d.get("chapters"): return "missing title/chapters"
        for i, ch in enumerate(d["chapters"]):
            if not ch.get("name") or not ch.get("steps"): return f"chapter {i + 1} needs name + steps"
            for j, s in enumerate(ch["steps"]):
                if not str(s.get("say", "")).strip(): return f"chapter {i + 1} step {j + 1} has no 'say'"
        return ""
    except Exception as e:
        return f"bad structure: {e}"


# ---------------- 2. VOICE (Kokoro, free & open-source) ----------------
def make_voices(spec):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    tts = Kokoro(os.path.join(HERE, "kokoro-v1.0.onnx"), os.path.join(HERE, "voices-v1.0.bin"))
    steps = [s for ch in spec["chapters"] for s in ch["steps"]]
    items = [("intro", spec.get("intro_say") or spec["title"])] + \
            [(f"s{i}", s["say"]) for i, s in enumerate(steps)] + \
            [("recap", spec.get("recap_say") or "Quick recap."),
             ("outro", "If this helped, subscribe to Learn and Implement by Saurabh. Full code and links are in the description!")]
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
    word = (spec.get("hook_word") or spec["title"]).upper()[:26]
    f1 = fit(word, 1180, 170)
    d.text(((W - d.textlength(word, font=f1)) / 2, 170), word, font=f1, fill=(250, 204, 21), stroke_width=8, stroke_fill=(0, 0, 0))
    sub = (spec.get("hook_sub") or "step by step").upper()[:44]
    f2 = fit(sub, 1100, 70)
    d.text(((W - d.textlength(sub, font=f2)) / 2, 400), sub, font=f2, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
    tag = "STEP-BY-STEP TUTORIAL"; f3 = ImageFont.truetype(fb, 40)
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
                        "tags": (SPEC.get("tags") or [])[:8] + ["tutorial", "python", "step by step", "programming"]},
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
# one post per tutorial: a proper post built from the script + the video itself (native LinkedIn video)
LI_VERSIONS = ["202611", "202610", "202609", "202608", "202606", "202604"]


def li_text(t):
    return re.sub(r"([\\|{}@\[\]()<>#*_~])", r"\\\1", t)


def linkedin_wanted():
    return os.environ.get("LINKEDIN_POST", "yes").strip().lower() in ("yes", "true", "1", "auto")


def linkedin_text(spec, code_url=""):
    steps = "\n".join(f"✅ {c['name']}" for c in spec["chapters"][:7])
    tags = []
    for t in spec.get("tags", []) + ["python", "tutorial", "learning"]:
        t = re.sub(r"[^A-Za-z0-9]", "", t)
        if t and t.lower() not in [x.lower() for x in tags]: tags.append(t)
    parts = [f"🚀 {spec['title']}", spec.get("hook_line", ""), f"In this video:\n{steps}"]
    if spec.get("takeaway"): parts.append(f"💡 {spec['takeaway']}")
    if code_url and spec.get("code_files"): parts.append(f"💻 Full code + links: {code_url}")
    parts.append("👇 What should I build next? Tell me in the comments.")
    body = "\n\n".join(x for x in parts if x) + "\n\n"
    return (li_text(body) + " ".join("{hashtag|\\#|%s}" % t for t in tags[:6]))[:2990]


def post_linkedin(video, spec, code_url=""):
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
        for _ in range(60):                      # longer videos need more processing time
            st = requests.get("https://api.linkedin.com/rest/videos/" + urllib.parse.quote(v["video"], safe=""), headers=h, timeout=30)
            status = st.json().get("status", "") if st.ok else ""
            if status == "AVAILABLE": break
            if status == "PROCESSING_FAILED": raise RuntimeError("LinkedIn could not process the video")
            time.sleep(10)
        p = requests.post("https://api.linkedin.com/rest/posts", headers=h, timeout=60, json={
            "author": author, "commentary": linkedin_text(spec, code_url), "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
            "content": {"media": {"title": spec["title"][:200], "id": v["video"]}},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False})
        p.raise_for_status()
        print(f"posted to LinkedIn: {p.headers.get('x-restli-id', 'ok')}")
        return p.headers.get("x-restli-id")
    raise RuntimeError(f"no LinkedIn API version accepted: {last}")


# ---------------- RUN ----------------
path = pick_script()
if not path:
    print("No new script in tutorials/ - add a .json script to make the next tutorial. Nothing made today.")
    open(f"{OUT}/skip.txt", "w").write("no script")
    sys.exit(0)
TOPIC = os.path.basename(path)[:-5]
print("script:", TOPIC)
SPEC = json.load(open(path, encoding="utf-8"))
err = check_script(SPEC)
if err: raise SystemExit(f"script {TOPIC} is not usable: {err}")

print("1/3 voice (Kokoro)...")
VOICE = make_voices(SPEC)

print("2/3 drawing the tutorial (Manim)...")
work = os.path.abspath(OUT)
SPEC["channel"] = CHANNEL
json.dump(SPEC, open(f"{work}/spec.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(VOICE, open(f"{work}/voice.json", "w", encoding="utf-8"))
p = subprocess.run(["manim", "-qh", "--disable_caching", "--media_dir", f"{work}/media", "-o", "anim.mp4",
                    os.path.join(HERE, "tutorial_scene.py"), "TutorialVideo"], cwd=work, capture_output=True, text=True)
print(p.stdout[-1500:])
if p.returncode != 0:
    raise SystemExit("Manim failed:\n" + p.stderr[-3000:])
anim = subprocess.run(["find", f"{work}/media", "-name", "anim.mp4"], capture_output=True, text=True).stdout.split()[0]

print("3/3 soft music...")
final = f"{OUT}/tutorial.mp4"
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

TITLE = (SPEC.get("yt_title") or SPEC["title"]).strip()[:100]
marks = json.load(open(f"{work}/chapters.json", encoding="utf-8")) if os.path.exists(f"{work}/chapters.json") else []
def ts(sec):
    sec = int(sec); return f"{sec // 60}:{sec % 60:02d}"
CHAP = "\n".join(f"{ts(t)} {name}" for name, t in marks) if len(marks) >= 3 else ""
LINKS = "\n".join(f"• {l.get('label', '')}: {l.get('url', '')}" for l in SPEC.get("links", []))
CODE = "\n\n".join(f"----- {c.get('file', 'code')} -----\n{c.get('code', '')}" for c in SPEC.get("code_files", []))
CODE = CODE.replace("<", "‹").replace(">", "›")          # YouTube does not allow < > in descriptions
head_part = (f"{SPEC.get('hook_line', '')}\n\n{SPEC.get('takeaway', '')}\n\n" + (f"Chapters:\n{CHAP}\n\n" if CHAP else "") +
             (f"Links:\n{LINKS}\n\n" if LINKS else ""))
tail_part = (f"\n\nMore tutorials and daily explainers: {CHANNEL}\nSubscribe!\n\n#tutorial #python #ai #programming"
             + (f"\n\n{CREDIT}" if CREDIT else ""))
room = 4900 - len(head_part) - len(tail_part) - 20
code_part = (f"Full code:\n{CODE}" if len(CODE) + 11 <= room else
             f"Full code:\n{CODE[:max(0, room - 60)]}\n... (rest of the code is in the pinned comment)") if CODE else ""
DESC = head_part + code_part + tail_part
make_thumbnail(SPEC, THUMB)
open(f"{OUT}/title.txt", "w", encoding="utf-8").write(TOPIC)          # release name = script file name (used to avoid repeats)
open(f"{OUT}/release_notes.txt", "w", encoding="utf-8").write(f"{TITLE}\n\n{DESC}")
print(DESC)
if os.environ.get("YT_UPLOAD", "").lower() in ("yes", "true", "1"):
    try:
        upload_youtube(final, TITLE, DESC, os.environ.get("YT_PRIVACY", "public") or "public")
    except Exception as e:
        print("YouTube upload failed (video is still saved):", str(e)[:300])
if linkedin_wanted():
    repo, run_id = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_RUN_ID", "")
    code_url = f"https://github.com/{repo}/releases/tag/tut-{run_id}" if repo and run_id else ""
    try:
        post_linkedin(final, SPEC, code_url)
    except Exception as e:
        print("LinkedIn post failed (the video is still saved):", str(e)[:300])
