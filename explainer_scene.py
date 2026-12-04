# Animated tech explainer (Manim) - reads spec.json (what to show) + voice.json (teacher's voice clips)
# Rendered by explainer.py:  manim -qh explainer_scene.py Explainer
from manim import *
import random, json, os, math, textwrap

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9, 16
config.frame_rate = 30
config.background_color = "#0b1020"
F, M = "DejaVu Sans", "DejaVu Sans Mono"
random.seed(7)
SPEC = json.load(open("spec.json", encoding="utf-8"))
VOICE = json.load(open("voice.json", encoding="utf-8")) if os.path.exists("voice.json") else {}
COLORS = {"yellow": "#facc15", "blue": "#38bdf8", "green": "#4ade80", "purple": "#a78bfa", "pink": "#f472b6",
          "orange": "#fb923c", "red": "#f87171", "white": "#f8fafc"}
TYPE_COLOR = {"phone": "#fb923c", "browser": "#38bdf8", "user": "#f472b6", "server": "#a78bfa", "database": "#34d399",
              "cache": "#facc15", "queue": "#fb923c", "ai": "#f472b6", "cloud": "#38bdf8", "box": "#94a3b8"}
SLOTS = {1: [(0, 3.2)], 2: [(-2.3, 4.2), (2.3, 4.2)], 3: [(-2.3, 4.2), (2.3, 4.2), (2.3, -0.7)],
         4: [(-2.3, 4.2), (2.3, 4.2), (2.3, -0.7), (-2.3, -0.7)]}


def col(c, default="#facc15"):
    return COLORS.get(str(c).lower(), default)


class Teacher(VGroup):
    """Original cartoon teacher: blinks, bobs, talks and points with a stick."""
    def __init__(self, **kw):
        super().__init__(**kw)
        skin, shirt, hair = "#f2c48d", "#2563eb", "#3b2314"
        body = RoundedRectangle(corner_radius=0.45, width=1.9, height=1.6, fill_color=shirt, fill_opacity=1, stroke_width=0).shift(DOWN * 1.05)
        collar = Polygon([-0.35, -0.25, 0], [0.35, -0.25, 0], [0, -0.65, 0], fill_color=WHITE, fill_opacity=1, stroke_width=0)
        tie = Polygon([0, -0.4, 0], [0.12, -0.6, 0], [0, -1.15, 0], [-0.12, -0.6, 0], fill_color="#facc15", fill_opacity=1, stroke_width=0)
        neck = Rectangle(width=0.35, height=0.25, fill_color=skin, fill_opacity=1, stroke_width=0).shift(DOWN * 0.2)
        head = Circle(radius=0.62, fill_color=skin, fill_opacity=1, stroke_width=0).shift(UP * 0.45)
        ears = VGroup(*[Circle(radius=0.13, fill_color=skin, fill_opacity=1, stroke_width=0).move_to([s * 0.62, 0.42, 0]) for s in (-1, 1)])
        hair_m = VGroup(Sector(radius=0.66, angle=PI, start_angle=0, fill_color=hair, fill_opacity=1, stroke_width=0).shift(UP * 0.55),
                        Ellipse(width=0.5, height=0.28, fill_color=hair, fill_opacity=1, stroke_width=0).move_to([0.25, 1.02, 0]))
        self.eyes = VGroup(*[Ellipse(width=0.1, height=0.14, fill_color="#111827", fill_opacity=1, stroke_width=0).move_to([s * 0.22, 0.48, 0]) for s in (-1, 1)])
        glasses = VGroup(*[Circle(radius=0.17, stroke_color="#111827", stroke_width=3).move_to([s * 0.22, 0.48, 0]) for s in (-1, 1)],
                         Line([-0.05, 0.5, 0], [0.05, 0.5, 0], stroke_color="#111827", stroke_width=3))
        brows = VGroup(*[Line([s * 0.33, 0.74, 0], [s * 0.12, 0.77, 0], stroke_color=hair, stroke_width=4) for s in (-1, 1)])
        self.mouth = Ellipse(width=0.26, height=0.05, fill_color="#7f1d1d", fill_opacity=1, stroke_color="#7f1d1d", stroke_width=2).move_to([0, 0.15, 0])
        cheeks = VGroup(*[Circle(radius=0.08, fill_color="#f87171", fill_opacity=0.35, stroke_width=0).move_to([s * 0.38, 0.25, 0]) for s in (-1, 1)])
        left_arm = Line([-0.85, -0.6, 0], [-0.95, -1.5, 0], stroke_color=shirt, stroke_width=22)
        self.shoulder = Dot([0.8, -0.55, 0], radius=0.01, fill_opacity=0)
        upper = Line([0.8, -0.55, 0], [1.6, -0.55, 0], stroke_color=shirt, stroke_width=22)
        hand = Circle(radius=0.13, fill_color=skin, fill_opacity=1, stroke_width=0).move_to([1.65, -0.55, 0])
        stick = Line([1.65, -0.55, 0], [2.75, -0.55, 0], stroke_color="#a16207", stroke_width=6)
        tip = Dot([2.75, -0.55, 0], radius=0.06, color="#ef4444")
        self.arm = VGroup(upper, stick, tip, hand)
        self.head = head
        self.add(left_arm, body, collar, tie, neck, ears, head, cheeks, hair_m, self.eyes, glasses, brows, self.mouth, self.arm, self.shoulder)
        self.angle = 0.0; self.clock = 0.0; self.talk_until = -1; self.base_y = None
        self.add_updater(Teacher.tick)

    def tick(self, dt):
        self.clock += dt
        if self.base_y is None: self.base_y = self.get_y()
        self.shift(UP * (self.base_y + 0.04 * math.sin(self.clock * 2.2) - self.get_y()))
        blink = (self.clock % 3.1) < 0.12
        for e in self.eyes: e.stretch_to_fit_height(0.02 if blink else 0.14)
        talking = self.clock < self.talk_until
        h = 0.05 + (0.16 * abs(math.sin(self.clock * 13)) if talking else 0)
        self.mouth.stretch_to_fit_height(max(h, 0.04))

    def point_to(self, target):
        s = self.shoulder.get_center()
        ang = math.atan2(target[1] - s[1], target[0] - s[0])
        ang = max(-0.3, min(1.35, ang))
        d = ang - self.angle; self.angle = ang
        return Rotate(self.arm, d, about_point=s)


class Explainer(MovingCameraScene):
    # ---------- background, progress bar, voice + speech bubble ----------
    def bg(self):
        glow1 = Circle(radius=4, stroke_width=0, fill_color="#1d4ed8", fill_opacity=0.18).move_to([-3, 5, 0])
        glow2 = Circle(radius=4, stroke_width=0, fill_color="#9333ea", fill_opacity=0.14).move_to([3, -5, 0])
        dots = VGroup(*[Dot([random.uniform(-4.5, 4.5), random.uniform(-8, 8), 0], radius=random.uniform(0.02, 0.05),
                            color=random.choice(["#38bdf8", "#a78bfa", "#ffffff"])).set_opacity(random.uniform(0.2, 0.6)) for _ in range(70)])
        grid = NumberPlane(x_range=[-6, 6, 1], y_range=[-10, 10, 1],
                           background_line_style={"stroke_color": "#1e293b", "stroke_width": 1, "stroke_opacity": 0.5},
                           axis_config={"stroke_opacity": 0}).set_z_index(-10)
        for m in (glow1, glow2, dots): m.set_z_index(-9)
        dots.add_updater(lambda m, dt: m.shift(UP * dt * 0.15))
        glow1.add_updater(lambda m, dt: m.rotate(dt * 0.3, about_point=ORIGIN))
        glow2.add_updater(lambda m, dt: m.rotate(dt * 0.3, about_point=ORIGIN))
        self.add(grid, glow1, glow2, dots)

    def progress(self, frac, rt=0.4):
        self.play(self.bar.animate.stretch_to_fit_width(max(0.01, 8.6 * frac), about_edge=LEFT), run_time=rt)

    def sync(self):
        left = getattr(self, "need_until", 0) - self.renderer.time
        if left > 0.03: self.wait(left)

    def say(self, key, bubble):
        """Speak one line: wait for the previous line, play the voice clip, show the speech bubble."""
        self.sync()
        v = VOICE.get(key)
        dur = v["dur"] if v else 0.5 + len(bubble.split()) * 0.33
        if v: self.add_sound(v["file"])
        self.need_until = self.renderer.time + dur + 0.12
        self.teacher.talk_until = self.teacher.clock + dur
        lines = textwrap.wrap(bubble, 20)[:4]
        cap = Paragraph(*lines, font=F, weight=BOLD, alignment="center", line_spacing=0.7).scale(0.58)
        bg = SurroundingRectangle(cap, color="#38bdf8", stroke_width=3, fill_color="#f8fafc", fill_opacity=1, buff=0.25, corner_radius=0.3)
        cap.set_color("#0f172a")
        g = VGroup(bg, cap).move_to([1.45, -5.0, 0])
        tail = Polygon(bg.get_left() + UP * 0.1, bg.get_left() + DOWN * 0.25, bg.get_left() + LEFT * 0.45 + DOWN * 0.35,
                       fill_color="#f8fafc", fill_opacity=1, stroke_width=0)
        g = VGroup(tail, g).set_z_index(20)
        anims = [GrowFromPoint(g, self.teacher.get_top())] + ([FadeOut(self.cap, scale=0.6)] if getattr(self, "cap", None) else [])
        self.play(*anims, run_time=0.4); self.cap = g

    def point(self, target):
        p = target.get_center() if hasattr(target, "get_center") else target
        self.play(self.teacher.point_to(p), run_time=0.35)

    # ---------- the players (phone, server, database ...) ----------
    def icon(self, kind, color):
        if kind == "server":
            return VGroup(*[RoundedRectangle(corner_radius=0.04, width=0.9, height=0.18, stroke_color=color, stroke_width=2.5) for _ in range(3)]).arrange(DOWN, buff=0.07)
        if kind == "database":
            return VGroup(*[Ellipse(width=0.9, height=0.28, stroke_color=color, stroke_width=3) for _ in range(3)]).arrange(DOWN, buff=0.1).scale(0.8)
        if kind == "cache":
            return Polygon([0.1, 0.35, 0], [-0.2, -0.02, 0], [0.02, -0.02, 0], [-0.1, -0.35, 0], [0.22, 0.06, 0], [0.0, 0.06, 0],
                           fill_color=color, fill_opacity=1, stroke_width=0)
        if kind == "queue":
            return VGroup(*[Square(0.22, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.3) for _ in range(4)]).arrange(RIGHT, buff=0.06)
        if kind == "ai":
            core = Square(0.45, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.25)
            pins = VGroup(*[Line(core.get_edge_center(d) + d * 0.02 + o, core.get_edge_center(d) + d * 0.14 + o, stroke_color=color, stroke_width=3)
                            for d in (UP, DOWN) for o in (LEFT * 0.12, RIGHT * 0.12)],
                          *[Line(core.get_edge_center(d) + d * 0.02 + o, core.get_edge_center(d) + d * 0.14 + o, stroke_color=color, stroke_width=3)
                            for d in (LEFT, RIGHT) for o in (UP * 0.12, DOWN * 0.12)])
            return VGroup(core, pins, Text("AI", font=F, weight=BOLD, color=color).scale(0.3).move_to(core))
        if kind == "user":
            return VGroup(Circle(radius=0.15, fill_color=color, fill_opacity=1, stroke_width=0).shift(UP * 0.18),
                          Sector(radius=0.28, angle=PI, start_angle=0, fill_color=color, fill_opacity=1, stroke_width=0).shift(DOWN * 0.22))
        if kind == "cloud":
            return VGroup(*[Circle(radius=r, fill_color=color, fill_opacity=0.5, stroke_width=0).move_to([x, y, 0])
                            for r, x, y in [(0.18, -0.22, 0), (0.24, 0, 0.08), (0.18, 0.24, 0), (0.15, 0, -0.08)]])
        if kind == "browser":
            win = RoundedRectangle(corner_radius=0.06, width=0.95, height=0.65, stroke_color=color, stroke_width=3)
            bar = Line(win.get_corner(UL) + DOWN * 0.17, win.get_corner(UR) + DOWN * 0.17, stroke_color=color, stroke_width=3)
            return VGroup(win, bar)
        return VGroup()

    def phone(self, label):
        body = RoundedRectangle(corner_radius=0.3, width=2.2, height=3.6, fill_color="#111827", fill_opacity=1, stroke_color="#94a3b8", stroke_width=4)
        screen = RoundedRectangle(corner_radius=0.15, width=1.9, height=2.9, fill_color="#1e293b", fill_opacity=1, stroke_width=0).move_to(body)
        notch = RoundedRectangle(corner_radius=0.05, width=0.6, height=0.1, fill_color="#94a3b8", fill_opacity=1, stroke_width=0).move_to(body.get_top() + DOWN * 0.18)
        appname = Text(label[:14], font=F, weight=BOLD, color="#fb923c").scale(0.3).move_to(screen.get_top() + DOWN * 0.3)
        if appname.width > 1.7: appname.scale_to_fit_width(1.7)
        lines = VGroup(*[RoundedRectangle(corner_radius=0.05, width=1.5, height=0.16, fill_color="#334155", fill_opacity=1, stroke_width=0) for _ in range(3)]).arrange(DOWN, buff=0.18).move_to(screen)
        btn = RoundedRectangle(corner_radius=0.1, width=1.4, height=0.36, fill_color="#fb923c", fill_opacity=1, stroke_width=0).move_to(screen.get_bottom() + UP * 0.4)
        g = VGroup(body, screen, notch, appname, lines, btn)
        g.frame = body; g.screen = screen; g.status_anchor = lines[1]
        return g.scale(0.95)

    def actor(self, a):
        kind = a.get("type", "box")
        color = TYPE_COLOR.get(kind, "#94a3b8")
        if kind == "phone":
            return self.phone(a.get("label", "App"))
        w, h = 3.4, 2.1
        r = RoundedRectangle(corner_radius=0.3, width=w, height=h, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.15)
        t = Text(a.get("label", "")[:16], font=F, weight=BOLD, color=WHITE).scale(0.52)
        if t.width > w - 0.4: t.scale_to_fit_width(w - 0.4)
        parts = [self.icon(kind, color), t]
        if a.get("sub"):
            st = Text(a["sub"][:22], font=F, color=color).scale(0.36)
            if st.width > w - 0.4: st.scale_to_fit_width(w - 0.4)
            parts.append(st)
        inner = VGroup(*[p for p in parts if len(p) or isinstance(p, Text)]).arrange(DOWN, buff=0.14)
        if inner.height > h - 0.3: inner.scale_to_fit_height(h - 0.3)
        inner.move_to(r)
        g = VGroup(r, inner); g.frame = r
        return g

    # ---------- things that appear during a step ----------
    def card(self, lines, color):
        rows = []
        for i, l in enumerate(lines[:7]):
            c = color if i == 0 else "#cbd5e1"
            rows.append(Text(str(l)[:30], font=M, color=c).scale(0.44))
        txt = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        if txt.width > 7.6: txt.scale_to_fit_width(7.6)
        bg = SurroundingRectangle(txt, color=color, stroke_width=3, fill_color="#0b1222", fill_opacity=1, buff=0.22, corner_radius=0.15)
        return VGroup(bg, txt).set_z_index(8)

    def packet(self, label, color):
        t = Text(str(label)[:24], font=M, weight=BOLD, color=color).scale(0.42)
        bg = SurroundingRectangle(t, color=color, stroke_width=3, fill_color="#0b1222", fill_opacity=1, buff=0.15, corner_radius=0.12)
        return VGroup(bg, t).set_z_index(9)

    def edge_point(self, a, b):
        fa, fb = self.actors[a].frame, self.actors[b].frame
        d = fb.get_center() - fa.get_center()
        n = d / (np.linalg.norm(d) or 1)
        return fa.get_center() + np.array([n[0] * fa.width / 2 * 0.98, n[1] * fa.height / 2 * 0.98, 0]) \
            if abs(n[0]) * fa.height > abs(n[1]) * fa.width else fa.get_center() + np.array([0, np.sign(n[1]) * fa.height / 2, 0])

    def do_send(self, act):
        a, b = act.get("from"), act.get("to")
        if a not in self.actors or b not in self.actors: return
        for x in (a, b):
            if x not in self.shown: self.show([x])
        c = col(act.get("color"), "#facc15")
        p1, p2 = self.edge_point(a, b), self.edge_point(b, a)
        path = ArcBetweenPoints(p1, p2, angle=-PI / 4 if p1[0] <= p2[0] else PI / 4)
        dash = DashedVMobject(path.copy(), num_dashes=18).set_color("#64748b").set_stroke(width=3)
        pk = self.packet(act.get("label", ""), c).move_to(p1)
        self.play(Create(dash), FadeIn(pk, scale=0.5), run_time=0.4)
        self.play(MoveAlongPath(pk, path), run_time=1.0, rate_func=smooth)
        self.play(FadeOut(pk, scale=0.3), Flash(p2, color=c, line_length=0.25), FadeOut(dash), run_time=0.4)

    def show(self, ids):
        new = [i for i in ids if i in self.actors and i not in self.shown]
        if not new: return
        self.play(LaggedStart(*[GrowFromCenter(self.actors[i]) for i in new], lag_ratio=0.3), run_time=0.5 + 0.25 * len(new))
        self.shown.update(new)

    def run_action(self, act, temp):
        if "show" in act:
            ids = act["show"] if isinstance(act["show"], list) else [act["show"]]
            if ids and ids[0] in self.actors: self.point(self.actors[ids[0]])
            self.show(ids)
        elif "send" in act:
            self.do_send(act["send"])
        elif "card" in act:
            cd = act["card"]
            c = self.card(cd.get("lines", []), col(cd.get("color"), "#facc15")).move_to([0, 1.75, 0])
            for t in [x for x in temp if getattr(x, "is_card", False)]:
                self.play(FadeOut(t), run_time=0.25); temp.remove(t)
            c.is_card = True
            self.play(FadeIn(c, scale=0.7), run_time=0.5); temp.append(c)
        elif "note" in act:
            nt = act["note"]; who = nt.get("on")
            if who not in self.actors: return
            if who not in self.shown: self.show([who])
            fr = self.actors[who]
            t = Text(str(nt.get("text", ""))[:28], font=F, weight=BOLD, color=col(nt.get("color"), "#4ade80")).scale(0.42)
            if t.width > 4.2: t.scale_to_fit_width(4.2)
            t.next_to(fr, DOWN, 0.15).set_z_index(9)
            self.play(Indicate(fr.frame, color=col(nt.get("color"), "#4ade80"), scale_factor=1.05), Write(t), run_time=0.7)
            temp.append(t)
        elif "highlight" in act:
            who = act["highlight"]
            if who in self.actors:
                if who not in self.shown: self.show([who])
                self.point(self.actors[who])
                self.play(self.actors[who].frame.animate.set_fill(opacity=0.45), rate_func=there_and_back, run_time=0.6)
        elif "chips" in act:
            items = act["chips"][:4]
            pal = ["#4ade80", "#facc15", "#38bdf8", "#f87171"]
            chips = VGroup()
            for i, it in enumerate(items):
                name, _, sub = str(it).partition(":")
                box = RoundedRectangle(corner_radius=0.2, width=1.85, height=0.75, fill_color=pal[i % 4], fill_opacity=0.9, stroke_width=0)
                t = Text(name.strip()[:9], font=M, weight=BOLD, color="#0b1020").scale(0.4)
                if t.width > 1.7: t.scale_to_fit_width(1.7)
                t.move_to(box)
                s = Text(sub.strip()[:12], font=F, color=WHITE).scale(0.34).next_to(box, DOWN, 0.12)
                chips.add(VGroup(box, t, s))
            chips.arrange(RIGHT, buff=0.22)
            if chips.width > 8.4: chips.scale_to_fit_width(8.4)
            chips.move_to([0, 1.75, 0]).set_z_index(10)
            for t in [x for x in temp if getattr(x, "is_card", False)]:
                self.play(FadeOut(t), run_time=0.25); temp.remove(t)
            chips.is_card = True
            self.play(LaggedStart(*[GrowFromCenter(c) for c in chips], lag_ratio=0.25), run_time=0.4 + 0.3 * len(chips))
            temp.append(chips)

    # ---------- the video ----------
    def construct(self):
        S = SPEC
        self.bg()
        self.teacher = Teacher().scale(1.2).set_z_index(15)
        self.teacher.shift([-2.9, -5.6, 0] - self.teacher.head.get_center())
        track = Rectangle(width=8.6, height=0.08, stroke_width=0, fill_color="#1e293b", fill_opacity=1).move_to([0, 7.7, 0])
        self.bar = Rectangle(width=0.01, height=0.08, stroke_width=0, fill_color="#facc15", fill_opacity=1).align_to(track, LEFT).set_y(7.7)
        self.add(track, self.bar)
        handle = Text(SPEC.get("channel", "@learnbySaurabhSrivastava"), font=F, weight=BOLD, color="#e2e8f0").scale(0.3)
        hbg = SurroundingRectangle(handle, color="#ef4444", stroke_width=2, fill_color="#0b1020", fill_opacity=0.85, buff=0.1, corner_radius=0.12)
        dot = Dot(radius=0.06, color="#ef4444").next_to(hbg, LEFT, 0.08)
        self.add(VGroup(dot, hbg, handle).move_to([0, 7.4, 0]).set_z_index(30))

        # teacher walks in, hook title bounces in
        self.add(self.teacher); self.teacher.shift(LEFT * 3); self.teacher.base_y = None
        self.play(self.teacher.animate.shift(RIGHT * 3), run_time=0.6, rate_func=rate_functions.ease_out_back)
        self.say("intro", S.get("intro_bubble", "Let's learn!"))
        t1 = Text(S.get("hook_word", "TECH")[:16], font=F, weight=BOLD, color="#facc15")
        t1.scale_to_fit_width(min(7.6, t1.width * 1.6))
        if t1.height > 1.4: t1.scale_to_fit_height(1.4)
        t2 = Text(S.get("hook_sub", "explained in 30 sec")[:28], font=F, color=WHITE).scale(0.6).next_to(t1, DOWN, 0.3)
        self.play(FadeIn(t1, scale=3), run_time=0.5)
        self.play(t1.animate.scale(1.12), rate_func=there_and_back, run_time=0.3)
        self.play(Write(t2), run_time=0.5)
        title = Text(S["title"][:40], font=F, weight=BOLD, color=WHITE)
        title.scale_to_fit_width(min(7.6, title.width));
        if title.height > 0.6: title.scale_to_fit_height(0.6)
        title.move_to([0, 6.95, 0])
        self.play(ReplacementTransform(VGroup(t1, t2), title), run_time=0.6)

        # players, laid out in fixed slots
        acts = S["actors"][:4]
        self.actors, self.shown = {}, set()
        for a, (x, y) in zip(acts, SLOTS[max(1, len(acts))]):
            self.actors[a["id"]] = self.actor(a).move_to([x, y, 0])

        steps = S["steps"]
        for i, st in enumerate(steps):
            self.say(f"s{i}", st.get("bubble", ""))
            temp = []
            for act in st.get("do", [])[:5]:
                try:
                    self.run_action(act, temp)
                except Exception as e:
                    print("skipped action", act, e)
            self.progress((i + 1) / len(steps))
            self.sync()
            if temp and i < len(steps) - 1:
                self.play(*[FadeOut(t) for t in temp], run_time=0.3)
        # finish: everything pulses once, then the subscribe ending
        if self.shown:
            self.play(*[Indicate(self.actors[k].frame, scale_factor=1.04) for k in self.shown], run_time=0.8)
        self.say("outro", "Subscribe for more!")
        self.subscribe_card()
        self.sync()
        self.wait(0.8)

    def subscribe_card(self):
        fade = Rectangle(width=9, height=9.5, stroke_width=0, fill_color="#0b1020", fill_opacity=0.85).move_to([0, 2.4, 0]).set_z_index(25)
        name = Text("Learn & Implement", font=F, weight=BOLD, color=WHITE).scale(0.75)
        by = Text("by Saurabh", font=F, color="#94a3b8").scale(0.5).next_to(name, DOWN, 0.15)
        handle = Text(SPEC.get("channel", "@learnbySaurabhSrivastava"), font=F, color="#38bdf8").scale(0.4).next_to(by, DOWN, 0.15)
        btn = RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#ef4444", fill_opacity=1, stroke_width=0)
        btxt = Text("SUBSCRIBE", font=F, weight=BOLD, color=WHITE).scale(0.6).move_to(btn)
        button = VGroup(btn, btxt).next_to(handle, DOWN, 0.5)
        bell = VGroup(Arc(radius=0.22, start_angle=0, angle=PI, stroke_color="#facc15", stroke_width=6),
                      Line([-0.22, 0, 0], [-0.22, -0.2, 0], stroke_color="#facc15", stroke_width=6),
                      Line([0.22, 0, 0], [0.22, -0.2, 0], stroke_color="#facc15", stroke_width=6),
                      Line([-0.3, -0.22, 0], [0.3, -0.22, 0], stroke_color="#facc15", stroke_width=6),
                      Dot([0, -0.32, 0], radius=0.07, color="#facc15")).next_to(button, RIGHT, 0.3)
        card = VGroup(name, by, handle, button, bell).move_to([0, 2.6, 0]).set_z_index(26)
        self.play(FadeIn(fade), FadeIn(VGroup(name, by, handle), shift=UP * 0.3), run_time=0.5)
        self.play(GrowFromCenter(button), run_time=0.5, rate_func=rate_functions.ease_out_back)
        self.point(button)
        hand = Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).scale(0.22).rotate(PI / 6).set_z_index(27)
        hand.move_to(button.get_center() + DOWN * 1.2 + RIGHT * 1.2)
        self.play(FadeIn(hand), hand.animate.move_to(button.get_center() + DOWN * 0.15 + RIGHT * 0.3), run_time=0.6)
        done = VGroup(RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#475569", fill_opacity=1, stroke_width=0),
                      Text("SUBSCRIBED", font=F, weight=BOLD, color=WHITE).scale(0.6)).move_to(button).set_z_index(26)
        done[1].move_to(done[0])
        self.play(button.animate.scale(0.92), rate_func=there_and_back, run_time=0.25)
        self.play(Transform(button, done), Flash(button.get_center(), color="#ef4444", line_length=0.4, num_lines=14), run_time=0.4)
        self.play(FadeIn(bell), Wiggle(bell, rotation_angle=0.25 * PI), FadeOut(hand), run_time=0.8)
