# TUTORIAL video (16:9, chapters) - "how to do it" walkthroughs: browser steps, code editor, terminal, checklists
# reads spec.json (the script) + voice.json.  Rendered by tutorial.py:  manim -qh tutorial_scene.py TutorialVideo
from manim import *
import random, json, os, math, textwrap, re

config.pixel_width, config.pixel_height = 1920, 1080
config.frame_width, config.frame_height = 16, 9
config.frame_rate = 30
config.background_color = "#0a1020"
F, M = "DejaVu Sans", "DejaVu Sans Mono"
random.seed(5)
SPEC = json.load(open("spec.json", encoding="utf-8"))
VOICE = json.load(open("voice.json", encoding="utf-8")) if os.path.exists("voice.json") else {}
GOLD = "#f59e0b"; GREEN = "#22c55e"; BLUE = "#3b82f6"; PANEL = "#111827"
COLORS = {"yellow": "#facc15", "blue": "#38bdf8", "green": "#4ade80", "purple": "#a78bfa", "pink": "#f472b6",
          "orange": "#fb923c", "red": "#f87171", "white": "#f8fafc", "gold": GOLD}
BOX_W, BOX_H, BOX_C = 13.6, 5.7, np.array([0, -0.25, 0])     # the main working area


def pill(text, color=GOLD, size=0.3):
    t = Text(str(text), font=F, weight=BOLD, color=color).scale(size)
    r = RoundedRectangle(corner_radius=0.16, width=t.width + 0.4, height=t.height + 0.26, stroke_color=color, stroke_width=2.5,
                         fill_color="#0a1020", fill_opacity=0.9)
    return VGroup(r, t.move_to(r))


def cursor_shape():
    c = Polygon([0, 0, 0], [0, -0.5, 0], [0.13, -0.38, 0], [0.24, -0.6, 0], [0.32, -0.56, 0], [0.21, -0.35, 0], [0.38, -0.35, 0],
                fill_color=WHITE, fill_opacity=1, stroke_color="#0f172a", stroke_width=2.5)
    return c.set_z_index(35)


class TutorialVideo(Scene):
    # ---------- basics ----------
    def bg(self):
        glow = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#1d4ed8", fill_opacity=0.035) for r in np.linspace(0.6, 6, 12)]).move_to([-5, 2, 0])
        glow2 = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#b45309", fill_opacity=0.035) for r in np.linspace(0.6, 5, 10)]).move_to([6, -2, 0])
        dust = VGroup(*[Dot([random.uniform(-8, 8), random.uniform(-4.5, 4.5), 0], radius=random.uniform(0.015, 0.035),
                            color=random.choice(["#fbbf24", "#93c5fd", "#ffffff"])).set_opacity(random.uniform(0.12, 0.4)) for _ in range(90)])
        dust.add_updater(lambda m, dt: m.shift(UP * dt * 0.06))
        for m in (glow, glow2, dust): m.set_z_index(-10)
        self.add(glow, glow2, dust)

    def sync(self):
        left = getattr(self, "need_until", 0) - self.renderer.time
        if left > 0.03: self.wait(left)

    def time_left(self):
        return getattr(self, "need_until", 0) - self.renderer.time

    def say(self, key, text):
        """voice clip + word-by-word captions (4 words at a time)"""
        self.sync()
        v = VOICE.get(key)
        words = str(text).split() or ["..."]
        dur = v["dur"] if v else 0.4 * len(words)
        if v: self.add_sound(v["file"])
        t0 = self.renderer.time
        self.need_until = t0 + dur + 0.15
        weights = [len(w) + 2 for w in words]; tot = sum(weights); acc = 0; times = []
        for wgt in weights:
            times.append(t0 + dur * acc / tot); acc += wgt
        if getattr(self, "cap", None): self.remove(self.cap)
        holder = VGroup(); holder.idx = -1
        scene = self

        def upd(m):
            now = scene.renderer.time
            if now > t0 + dur + 0.1:
                if m.idx != -2: m.become(VGroup()); m.idx = -2
                return
            i = max(0, sum(1 for t in times if t <= now) - 1)
            if i == m.idx: return
            m.idx = i
            g0 = (i // 4) * 4
            txt = VGroup(*[Text(w, font=F, weight=BOLD, color=WHITE if g0 + k <= i else "#94a3b8").scale(0.58)
                           for k, w in enumerate(words[g0:g0 + 4])]).arrange(RIGHT, buff=0.2)
            if txt.width > 12: txt.scale_to_fit_width(12)
            box = RoundedRectangle(corner_radius=0.2, width=txt.width + 0.6, height=txt.height + 0.38, fill_color="#0f172a",
                                   fill_opacity=0.94, stroke_color="#1e3a5f", stroke_width=2)
            m.become(VGroup(box, txt.move_to(box)).move_to([0, -3.85, 0]).set_z_index(40))
        holder.add_updater(upd)
        self.add(holder); self.cap = holder

    def header(self, title, sub):
        t = Text(str(title)[:48], font=F, weight=BOLD, color="#e2e8f0").scale(0.55)
        if t.width > 12: t.scale_to_fit_width(12)
        s = Text(str(sub)[:60], font=F, color="#94a3b8").scale(0.3)
        g = VGroup(t, s).arrange(DOWN, buff=0.1).move_to([0, 3.5, 0])
        if getattr(self, "hdr", None) is None:
            self.play(FadeIn(g, shift=DOWN * 0.2), run_time=0.4)
        else:
            self.play(FadeOut(self.hdr, shift=UP * 0.2), FadeIn(g, shift=UP * 0.2), run_time=0.4)
        self.hdr = g

    def set_panel(self, mob, kind, key=""):
        """swap the main working area (browser / editor / terminal / diagram)"""
        anims = []
        if getattr(self, "panel", None) is not None:
            anims.append(FadeOut(self.panel, shift=LEFT * 0.4))
        if getattr(self, "code_mob", None) is not None:
            anims.append(FadeOut(self.code_mob, shift=LEFT * 0.4))
        self.drop_tip()
        olds = [x for x in (getattr(self, "panel", None), getattr(self, "code_mob", None)) if x is not None]
        if anims: self.play(*anims, run_time=0.35)
        for x in olds + getattr(self, "loose", []):
            self.remove(*x.get_family())
        self.loose = []
        self.panel, self.kind, self.key = mob, kind, key; self.code_mob = None
        self.play(FadeIn(mob, shift=LEFT * 0.4), run_time=0.45)

    def drop_tip(self):
        if getattr(self, "tipbox", None) is not None:
            self.play(FadeOut(self.tipbox), run_time=0.25); self.tipbox = None

    def window(self, w=BOX_W, h=BOX_H, title=""):
        frame = RoundedRectangle(corner_radius=0.2, width=w, height=h, fill_color=PANEL, fill_opacity=0.97, stroke_color="#334155", stroke_width=2)
        bar = RoundedRectangle(corner_radius=0.2, width=w, height=0.55, fill_color="#1f2937", fill_opacity=1, stroke_width=0).align_to(frame, UP)
        dots = VGroup(*[Dot(radius=0.07, color=c) for c in ("#ef4444", "#f59e0b", "#22c55e")]).arrange(RIGHT, buff=0.12)
        dots.move_to(bar).align_to(bar, LEFT).shift(RIGHT * 0.3)
        g = VGroup(frame, bar, dots)
        if title:
            g.add(Text(title[:40], font=F, color="#94a3b8").scale(0.26).move_to(bar))
        g.frame, g.bar = frame, bar
        return g

    # ---------- BROWSER ----------
    def act_browser(self, a, temp):
        url = str(a.get("url", ""))[:60]
        same = self.kind == "browser" and self.key == url
        if not same:
            win = self.window()
            field = RoundedRectangle(corner_radius=0.14, width=8.5, height=0.36, fill_color="#0b1220", fill_opacity=1, stroke_width=0)
            field.move_to(win.bar).shift(RIGHT * 0.4)
            lock = Dot(radius=0.05, color=GREEN)
            lock.next_to(field.get_left(), RIGHT, 0.15)
            win.add(field, lock)
            win.field = field
            win.move_to(BOX_C)
            self.set_panel(win, "browser", url)
            ut = Text(url or " ", font=M, color="#e2e8f0").scale(0.27)
            if ut.width > 7.8: ut.scale_to_fit_width(7.8)
            ut.next_to(field.get_left(), RIGHT, 0.35)
            self.play(AddTextLetterByLetter(ut, time_per_char=0.035), run_time=min(1.6, 0.04 * len(url) + 0.2))
            win.add(ut)
            self.page = VGroup(); win.add(self.page)
        win = self.panel
        # page content
        heading = str(a.get("heading", a.get("title", "")))[:40]
        items = [str(x)[:34] for x in a.get("items", [])][:5]
        if heading or items:
            if len(self.page): self.play(FadeOut(self.page), run_time=0.25)
            self.page = VGroup()
            top = win.frame.get_top()[1] - 0.95
            left = win.frame.get_left()[0] + 0.6
            side = VGroup(*[RoundedRectangle(corner_radius=0.08, width=2.2, height=0.3, fill_color="#1f2937", fill_opacity=1, stroke_width=0) for _ in range(5)])
            side.arrange(DOWN, buff=0.22).move_to([left + 1.1, top - 1.2, 0])
            self.page.add(side)
            hx = left + 2.8
            if heading:
                ht = Text(heading, font=F, weight=BOLD, color=WHITE).scale(0.5)
                ht.move_to([hx, top, 0], aligned_edge=LEFT)
                self.page.add(ht)
            self.btns = {}
            y = top - 0.85
            for i, it in enumerate(items):
                is_btn = i == 0 or it.lower() == str(a.get("click", "")).lower()
                t = Text(it, font=F, weight=BOLD if is_btn else NORMAL, color=WHITE if is_btn else "#cbd5e1").scale(0.32)
                if is_btn:
                    b = RoundedRectangle(corner_radius=0.18, width=t.width + 0.6, height=0.5, fill_color=BLUE, fill_opacity=1, stroke_width=0)
                else:
                    b = RoundedRectangle(corner_radius=0.1, width=max(t.width + 0.6, 6.5), height=0.5, fill_color="#1f2937", fill_opacity=1, stroke_width=0)
                row = VGroup(b, t.move_to(b))
                if not is_btn: t.align_to(b, LEFT).shift(RIGHT * 0.3)
                row.move_to([hx, y, 0], aligned_edge=LEFT)
                self.page.add(row); self.btns[it.lower()] = row
                y -= 0.72
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in self.page], lag_ratio=0.15), run_time=0.8)
            win.add(self.page)
        # click something
        target = str(a.get("click", "")).lower()
        if target:
            row = self.btns.get(target) if hasattr(self, "btns") else None
            if row is None and getattr(self, "btns", None):
                row = next((r for k, r in self.btns.items() if target in k or k in target), None)
            if row is not None:
                cur = cursor_shape().move_to([5.5, -2.4, 0])
                self.play(FadeIn(cur), run_time=0.2)
                self.play(cur.animate.move_to(row.get_center() + RIGHT * 0.15 + DOWN * 0.2), run_time=0.8, rate_func=smooth)
                ring = Circle(radius=0.1, stroke_color=GOLD, stroke_width=4).move_to(cur.get_corner(UL)).set_z_index(34)
                self.play(row[0].animate.set_stroke(GOLD, 4), ring.animate.scale(4).set_stroke(opacity=0), cur.animate.scale(0.85),
                          rate_func=there_and_back, run_time=0.35)
                self.remove(ring)
                temp.append(cur)
        res = a.get("result")
        if res:
            lines = [str(x)[:44] for x in (res if isinstance(res, list) else [res])][:4]
            txt = VGroup(*[Text(l, font=M, color="#e2e8f0").scale(0.32) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            lab = Text(str(a.get("result_title", "Result"))[:30], font=F, weight=BOLD, color=GOLD).scale(0.3)
            inner = VGroup(lab, txt).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            box = RoundedRectangle(corner_radius=0.2, width=inner.width + 0.7, height=inner.height + 0.5, fill_color="#0b1220", fill_opacity=1,
                                   stroke_color=GOLD, stroke_width=2.5)
            pop = VGroup(box, inner.move_to(box)).move_to(win.frame.get_center() + RIGHT * 2.2 + DOWN * 0.6).set_z_index(30)
            self.play(FadeIn(pop, scale=0.85), run_time=0.4)
            temp.append(pop)

    # ---------- CODE EDITOR ----------
    def act_code(self, a, temp):
        fname = str(a.get("file", "main.py"))[:30]
        new_lines = [str(x).replace("\t", "    ")[:70] for x in a.get("lines", [])]
        lang = str(a.get("language", "python"))
        same = self.kind == "code" and self.key == fname and not a.get("new")
        if not same:
            win = self.window()
            tab = RoundedRectangle(corner_radius=0.08, width=2.4, height=0.4, fill_color=PANEL, fill_opacity=1, stroke_width=0)
            tab.move_to(win.bar).align_to(win.bar, LEFT).shift(RIGHT * 1.4 + DOWN * 0.07)
            tt = Text(fname, font=M, color="#e2e8f0").scale(0.24).move_to(tab)
            win.add(tab, tt)
            win.move_to(BOX_C)
            self.set_panel(win, "code", fname)
            self.code_all = []; self.code_mob = None
        win = self.panel
        old_n = len(self.code_all)
        self.code_all += new_lines
        if not new_lines and not a.get("highlight"): return
        # build the whole file with colours, show the new lines one by one
        src = "\n".join(self.code_all) or " "
        code = Code(code_string=src, language=lang, formatter_style="monokai", add_line_numbers=True,
                    background="rectangle", background_config={"fill_opacity": 0, "stroke_width": 0},
                    paragraph_config={"font": M})
        code.scale(0.72)
        if code.width > BOX_W - 0.8: code.scale_to_fit_width(BOX_W - 0.8)
        lh = code.height / max(1, len(code.line_numbers))
        n = len(self.code_all)
        top = win.frame.get_top()[1] - 0.8
        code.align_to(win.frame, LEFT).shift(RIGHT * 0.35)
        code.align_to(np.array([0, top, 0]), UP)
        visible = int((BOX_H - 1.0) / lh)
        cl, ln = code.code_lines, code.line_numbers
        n = min(n, len(cl), len(ln)); old_n = min(old_n, n)   # the code formatter drops blank lines at the end
        # scroll if the file is longer than the window
        first = max(0, n - visible) if new_lines else max(0, min(n - visible, min(int(x) for x in a["highlight"]) - 2) if a.get("highlight") else 0)
        if n > visible:
            code.shift(UP * (ln[0].get_center()[1] - ln[first].get_center()[1]))
        clip_top, clip_bot = top + 0.05, win.frame.get_bottom()[1] + 0.15
        def inside(m):
            return clip_bot < m.get_center()[1] < clip_top
        if self.code_mob is not None:
            self.remove(*self.code_mob.get_family())
        shown = VGroup(*[VGroup(ln[i], cl[i]) for i in range(n) if inside(ln[i])])
        old = VGroup(*[VGroup(ln[i], cl[i]) for i in range(min(old_n, n)) if inside(ln[i])])
        fresh = [VGroup(ln[i], cl[i]) for i in range(old_n, n) if inside(ln[i])]
        self.add(old)
        if fresh:
            per = max(0.18, min(0.9, (self.time_left() - 1.2) / max(1, len(fresh))))
            for g in fresh:
                self.play(AddTextLetterByLetter(g[1], time_per_char=0.01) if len(g[1]) > 0 else FadeIn(g), FadeIn(g[0]),
                          run_time=per if len(g[1]) > 0 else 0.15)
        self.code_mob = shown
        for m in shown: self.add(m)
        hl = a.get("highlight") or []
        if hl:
            bars = VGroup()
            for k in hl:
                k = int(k) - 1
                if 0 <= k < n and inside(ln[k]):
                    bars.add(Rectangle(width=BOX_W - 0.5, height=lh, stroke_width=0, fill_color="#facc15", fill_opacity=0.16)
                             .move_to([win.frame.get_center()[0], ln[k].get_center()[1], 0]).set_z_index(-1))
            if len(bars):
                self.play(FadeIn(bars), run_time=0.3); temp.append(bars)

    # ---------- TERMINAL ----------
    def act_terminal(self, a, temp):
        same = self.kind == "terminal" and not a.get("new")
        if not same:
            win = self.window(title=str(a.get("title", "Terminal"))[:30])
            win.frame.set_fill("#05080f")
            win.move_to(BOX_C)
            self.set_panel(win, "terminal")
            self.term_y = win.frame.get_top()[1] - 0.85
            self.term_lines = VGroup(); win.add(self.term_lines)
        win = self.panel
        left = win.frame.get_left()[0] + 0.4
        for row in a.get("lines", [])[:12]:
            if isinstance(row, str): row = {"cmd": row}
            if "cmd" in row:
                pr = Text("$", font=M, weight=BOLD, color=GREEN).scale(0.32)
                t = Text(str(row["cmd"])[:70] or " ", font=M, color="#e2e8f0").scale(0.32)
                g = VGroup(pr, t).arrange(RIGHT, buff=0.18)
                if g.width > BOX_W - 0.8: g.scale_to_fit_width(BOX_W - 0.8)
                g.move_to([left, self.term_y, 0], aligned_edge=LEFT)
                self.scroll_term(g)
                self.play(FadeIn(pr), run_time=0.1)
                self.play(AddTextLetterByLetter(t, time_per_char=0.03), run_time=min(1.4, 0.035 * len(row["cmd"]) + 0.1))
            else:
                t = Text(str(row.get("out", ""))[:80] or " ", font=M, color=COLORS.get(str(row.get("color", "")).lower(), "#94a3b8")).scale(0.3)
                if t.width > BOX_W - 0.8: t.scale_to_fit_width(BOX_W - 0.8)
                g = VGroup(t).move_to([left, self.term_y, 0], aligned_edge=LEFT)
                self.scroll_term(g)
                self.play(FadeIn(g, shift=UP * 0.1), run_time=0.25)
            self.term_lines.add(g)
            self.term_y -= 0.42

    def scroll_term(self, g):
        win = self.panel
        bottom = win.frame.get_bottom()[1] + 0.35
        if g.get_center()[1] < bottom:
            d = bottom - g.get_center()[1]
            gone = VGroup(*[m for m in self.term_lines if m.get_center()[1] + d > win.frame.get_top()[1] - 0.75])
            anims = [self.term_lines.animate.shift(UP * d)] + ([FadeOut(gone)] if len(gone) else [])
            self.play(*anims, run_time=0.25)
            for m in gone: self.term_lines.remove(m)
            g.shift(UP * d); self.term_y += d

    # ---------- DIAGRAM / CHECKLIST / TIP ----------
    def act_flow(self, a, temp):
        names = [str(x)[:16] for x in (a.get("items") or [])][:5]
        if not names: return
        pal = ["#60a5fa", GOLD, GREEN, "#a78bfa", "#f472b6"]
        boxes = VGroup()
        for i, nm in enumerate(names):
            t = Text(nm, font=F, weight=BOLD, color=WHITE).scale(0.4)
            r = RoundedRectangle(corner_radius=0.22, width=max(2.0, t.width + 0.6), height=1.1, fill_color=pal[i % 5], fill_opacity=0.18,
                                 stroke_color=pal[i % 5], stroke_width=3)
            boxes.add(VGroup(r, t.move_to(r)))
        has_labels = bool(a.get("labels"))
        boxes.arrange(RIGHT, buff=1.9 if has_labels else 0.9)
        if boxes.width > BOX_W - 1: boxes.scale_to_fit_width(BOX_W - 1)
        g = VGroup(boxes).move_to(BOX_C + UP * 0.3)
        arrows = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.08, stroke_width=4, color="#cbd5e1") for i in range(len(boxes) - 1)])
        labels = [str(x)[:18] for x in (a.get("labels") or [])]
        labs = VGroup(*[Text(labels[i], font=F, color="#94a3b8").scale(0.24).set(width=min(Text(labels[i], font=F).scale(0.24).width, arrows[i].width + 0.3)).next_to(arrows[i], UP, 0.12) for i in range(min(len(labels), len(arrows)))])
        holder = VGroup(boxes, arrows, labs)
        self.set_panel(VGroup(), "flow")
        self.play(FadeIn(boxes[0], scale=0.8), run_time=0.3)
        for i in range(1, len(boxes)):
            self.play(GrowArrow(arrows[i - 1]), FadeIn(boxes[i], scale=0.8), *([FadeIn(labs[i - 1])] if i - 1 < len(labs) else []), run_time=0.4)
        self.panel = holder
        back = a.get("back")
        if back and len(boxes) > 1:
            b = CurvedArrow(boxes[-1].get_bottom() + DOWN * 0.05, boxes[0].get_bottom() + DOWN * 0.05, angle=-PI / 3, color=GREEN, stroke_width=3)
            bl = Text(str(back)[:22], font=F, color=GREEN).scale(0.3).next_to(b, DOWN, 0.08)
            self.play(Create(b), FadeIn(bl), run_time=0.6)
            holder.add(b, bl)

    def act_checklist(self, a, temp):
        items = [str(x)[:56] for x in (a.get("items") or [])][:7]
        done = int(a.get("done", 0))
        rows = VGroup()
        for i, it in enumerate(items):
            ok = i < done; now = i == done
            mark = VGroup(Circle(radius=0.2, fill_color=GREEN if ok else (GOLD if now else "#1f2937"), fill_opacity=1, stroke_width=0),
                          Text("✓" if ok else str(i + 1), font=F, weight=BOLD, color="#0a1020" if (ok or now) else "#94a3b8").scale(0.3))
            mark[1].move_to(mark[0])
            t = Text(it, font=F, weight=BOLD if now else NORMAL, color=WHITE if (ok or now) else "#94a3b8").scale(0.42)
            rows.add(VGroup(mark, t).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        win = self.window(title=str(a.get("title", "Roadmap"))[:30])
        if rows.height > BOX_H - 1.2: rows.scale_to_fit_height(BOX_H - 1.2)
        win.move_to(BOX_C)
        rows.move_to(win.frame.get_center() + DOWN * 0.2)
        self.set_panel(win, "checklist")
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.2), run_time=0.4 + 0.25 * len(rows))
        win.add(rows)

    def act_big(self, a, temp):
        t = Text(str(a.get("text", ""))[:30], font=F, weight=BOLD, color=GOLD)
        t.scale_to_fit_width(min(11, t.width))
        if t.height > 1.4: t.scale_to_fit_height(1.4)
        s = Text(str(a.get("sub", ""))[:60], font=F, color=WHITE).scale(0.45)
        if s.width > 12: s.scale_to_fit_width(12)
        g = VGroup(t, s).arrange(DOWN, buff=0.35).move_to(BOX_C)
        self.set_panel(g, "big")

    def act_tip(self, a, temp):
        self.drop_tip()
        kind = str(a.get("kind", "tip")).lower()
        color = {"tip": GREEN, "warning": "#f87171", "note": "#60a5fa"}.get(kind, GREEN)
        lab = Text({"tip": "TIP", "warning": "CAREFUL", "note": "NOTE"}.get(kind, "TIP"), font=F, weight=BOLD, color=color).scale(0.3)
        lines = textwrap.wrap(str(a.get("text", "")), 34)[:4]
        t = Paragraph(*lines, font=F, color=WHITE, line_spacing=0.8).scale(0.32)
        inner = VGroup(lab, t).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        box = RoundedRectangle(corner_radius=0.18, width=inner.width + 0.6, height=inner.height + 0.45, fill_color="#0b1220", fill_opacity=0.97,
                               stroke_color=color, stroke_width=2.5)
        g = VGroup(box, inner.move_to(box)).set_z_index(32)
        g.move_to([BOX_C[0] + BOX_W / 2 - g.width / 2 - 0.25, BOX_C[1] - BOX_H / 2 + g.height / 2 + 0.25, 0])
        self.play(FadeIn(g, shift=UP * 0.2), run_time=0.35)
        self.tipbox = g

    # ---------- chapters ----------
    def chapter_card(self, n, total, name):
        self.marks.append([name, round(self.renderer.time, 1)])
        bg = Rectangle(width=16, height=9, stroke_width=0, fill_color="#0a1020", fill_opacity=0.97).set_z_index(50)
        num = Text(f"STEP {n} OF {total}", font=F, weight=BOLD, color=GOLD).scale(0.55)
        nm = Text(name[:44], font=F, weight=BOLD, color=WHITE).scale(0.95)
        if nm.width > 13: nm.scale_to_fit_width(13)
        line = Line(LEFT * 2.5, RIGHT * 2.5, stroke_color=GREEN, stroke_width=6)
        dots = VGroup(*[Dot(radius=0.09, color=GOLD if i < n else "#334155") for i in range(total)]).arrange(RIGHT, buff=0.25)
        g = VGroup(num, nm, line, dots).arrange(DOWN, buff=0.35).set_z_index(51)
        self.play(FadeIn(bg), FadeIn(num, shift=DOWN * 0.3), run_time=0.4)
        self.play(Write(nm), GrowFromCenter(line), FadeIn(dots), run_time=0.9)
        self.wait(0.6)
        if getattr(self, "panel", None) is not None:
            self.remove(*self.panel.get_family()); self.panel = None; self.kind = None; self.key = ""
        if getattr(self, "code_mob", None) is not None:
            self.remove(*self.code_mob.get_family()); self.code_mob = None
        if getattr(self, "tipbox", None) is not None:
            self.remove(*self.tipbox.get_family()); self.tipbox = None
        self.chap_label.become(Text(f"{n}/{total}  {name}"[:46], font=F, weight=BOLD, color="#94a3b8").scale(0.28)
                               .move_to([-7.7, 4.1, 0], aligned_edge=LEFT).set_z_index(30))
        self.play(FadeOut(VGroup(bg, g), shift=UP * 0.5), run_time=0.45)
        self.header(name, f"Step {n} of {total}")

    def construct(self):
        S = SPEC
        self.bg()
        self.panel = None; self.kind = None; self.key = ""; self.tipbox = None; self.hdr = None; self.code_mob = None
        track = Rectangle(width=16, height=0.06, stroke_width=0, fill_color="#1e293b", fill_opacity=1).move_to([0, 4.47, 0])
        self.bar = Rectangle(width=0.01, height=0.06, stroke_width=0, fill_color=GOLD, fill_opacity=1).align_to(track, LEFT).set_y(4.47)
        self.add(track, self.bar)
        badge = pill("LEARN & IMPLEMENT  ·  " + S.get("channel", "@learnbySaurabhSrivastava"), "#60a5fa", 0.22)
        self.add(badge.move_to([7.75 - badge.width / 2, 4.1, 0]).set_z_index(30))
        self.chap_label = Text(" ", font=F).scale(0.3).move_to([-7.7, 4.1, 0]); self.add(self.chap_label)

        # intro: hook + what you will build
        self.say("intro", S.get("intro_say", S["title"]))
        tag = pill("TUTORIAL · STEP BY STEP", GREEN, 0.28)
        hook = Text(str(S.get("hook_word", "TUTORIAL"))[:24], font=F, weight=BOLD, color=GOLD)
        hook.scale_to_fit_width(min(12, hook.width * 1.5))
        if hook.height > 1.4: hook.scale_to_fit_height(1.4)
        hsub = Text(str(S.get("hook_sub", ""))[:50], font=F, color=WHITE).scale(0.5)
        hk = VGroup(tag, hook, hsub).arrange(DOWN, buff=0.35).move_to([0, 0.6, 0])
        self.play(FadeIn(tag, shift=DOWN * 0.2), FadeIn(hook, scale=2.5), run_time=0.6)
        self.play(Write(hsub), run_time=0.6)
        chapters = S["chapters"]
        ag = VGroup(*[Text(f"{i + 1}. {c['name']}"[:44], font=F, color="#cbd5e1").scale(0.34) for i, c in enumerate(chapters[:7])])
        cols = 2 if len(ag) > 3 else 1
        ag.arrange_in_grid(cols=cols, col_alignments="l" * cols, buff=(0.8, 0.16)).next_to(hk, DOWN, 0.5)
        if ag.width > 13: ag.scale_to_fit_width(13)
        self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in ag], lag_ratio=0.2), run_time=1.4)
        self.sync()
        self.play(FadeOut(VGroup(hk, ag)), run_time=0.4)

        handlers = {"browser": self.act_browser, "code": self.act_code, "terminal": self.act_terminal, "flow": self.act_flow,
                    "checklist": self.act_checklist, "big": self.act_big, "tip": self.act_tip}
        self.marks = [["Intro", 0.0]]
        all_steps = [s for ch in chapters for s in ch["steps"]]
        k = 0
        for ci, ch in enumerate(chapters):
            self.chapter_card(ci + 1, len(chapters), ch["name"])
            for st in ch["steps"]:
                self.say(f"s{k}", st.get("say", ""))
                temp = []
                for act in st.get("do", [])[:5]:
                    try:
                        if not isinstance(act, dict) or not act: continue
                        name, val = next(iter(act.items()))
                        if name in ("flow", "checklist") and isinstance(val, list): val = {"items": val}
                        if name in ("code", "terminal") and isinstance(val, list): val = {"lines": val}
                        if name == "tip" and isinstance(val, str): val = {"text": val}
                        if name in handlers: handlers[name](val if isinstance(val, dict) else {}, temp)
                    except Exception as e:
                        print("skipped action", act, e)
                k += 1
                self.bar.stretch_to_fit_width(max(0.01, 16 * k / max(1, len(all_steps))), about_edge=LEFT)
                self.sync()
                if temp: self.play(*[FadeOut(t) for t in temp], run_time=0.3)

        # recap + subscribe
        self.marks.append(["Recap", round(self.renderer.time, 1)])
        json.dump(self.marks, open("chapters.json", "w", encoding="utf-8"), ensure_ascii=False)
        if self.panel is not None: self.play(FadeOut(self.panel), run_time=0.3); self.panel = None
        if self.code_mob is not None: self.play(FadeOut(self.code_mob), run_time=0.2); self.code_mob = None
        self.drop_tip()
        self.header("WHAT YOU BUILT", S.get("title", "")[:60])
        self.say("recap", S.get("recap_say", "Quick recap."))
        if S.get("recap"):
            self.act_checklist({"items": S["recap"][:6], "done": len(S["recap"]), "title": "Recap"}, [])
        self.sync()
        if self.panel is not None: self.play(FadeOut(self.panel), run_time=0.3)
        self.say("outro", "Subscribe for more!")
        fade = Rectangle(width=16, height=7.4, stroke_width=0, fill_color="#0a1020", fill_opacity=0.9).move_to([0, 0.5, 0]).set_z_index(25)
        name = Text("Learn & Implement by Saurabh", font=F, weight=BOLD, color=WHITE).scale(0.8)
        handle = Text(S.get("channel", "@learnbySaurabhSrivastava"), font=F, color="#38bdf8").scale(0.42)
        note = Text("Full code + links are in the description", font=F, color="#cbd5e1").scale(0.38)
        btn = RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#ef4444", fill_opacity=1, stroke_width=0)
        button = VGroup(btn, Text("SUBSCRIBE", font=F, weight=BOLD, color=WHITE).scale(0.6).move_to(btn))
        card = VGroup(name, handle, note, button).arrange(DOWN, buff=0.32).move_to([0, 0.6, 0]).set_z_index(26)
        self.play(FadeIn(fade), FadeIn(VGroup(name, handle, note), shift=UP * 0.3), run_time=0.5)
        self.play(GrowFromCenter(button), run_time=0.5, rate_func=rate_functions.ease_out_back)
        cur = cursor_shape().move_to(button.get_center() + DOWN * 1.2 + RIGHT * 1.2)
        self.play(FadeIn(cur), cur.animate.move_to(button.get_center() + DOWN * 0.15 + RIGHT * 0.3), run_time=0.6)
        done_b = VGroup(RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#475569", fill_opacity=1, stroke_width=0),
                        Text("SUBSCRIBED", font=F, weight=BOLD, color=WHITE).scale(0.6)).move_to(button).set_z_index(26)
        done_b[1].move_to(done_b[0])
        self.play(button.animate.scale(0.92), rate_func=there_and_back, run_time=0.25)
        self.play(Transform(button, done_b), Flash(button.get_center(), color="#ef4444", line_length=0.4, num_lines=14), FadeOut(cur), run_time=0.5)
        self.sync()
        self.wait(1.0)
