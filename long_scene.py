# LONG animated tech explainer as an ANALOGY STORY (16:9, chapters) - flat characters, warm glow, big word-by-word captions
# reads spec.json + voice.json.  Rendered by explainer_long.py:  manim -qh long_scene.py LongExplainer
from manim import *
import random, json, os, math, textwrap

config.pixel_width, config.pixel_height = 1920, 1080
config.frame_width, config.frame_height = 16, 9
config.frame_rate = 30
config.background_color = "#0a1020"
F, M = "DejaVu Sans", "DejaVu Sans Mono"
random.seed(4)
SPEC = json.load(open("spec.json", encoding="utf-8"))
VOICE = json.load(open("voice.json", encoding="utf-8")) if os.path.exists("voice.json") else {}
GOLD = "#f59e0b"; GREEN = "#22c55e"; GROUND = -0.9
SKIN = "#f0b98d"; HAIR = "#1c1d33"
# the story set is drawn in 'story units' and placed on the LEFT of the screen; cards/charts appear on the RIGHT
SC, OX, OY = 0.85, -3.6, -1.5
STAGE = np.array([4.35, -0.35, 0])


def P(x, y):
    return np.array([OX + x * SC, OY + y * SC, 0])


COLORS = {"yellow": "#facc15", "blue": "#38bdf8", "green": "#4ade80", "purple": "#a78bfa", "pink": "#f472b6",
          "orange": "#fb923c", "red": "#f87171", "white": "#f8fafc", "gold": GOLD}
# x positions: left character (seated), middle character (the one who walks), right character (inside the booth)
X_LEFT, X_MID, X_RIGHT = -3.05, 0.2, 2.95   # in 'story units' (see P below)
NEAR = {"left": -0.6, "mid": 0.2, "right": 1.15}
LOOKS = {   # shirt, pants, hat, extras
    "casual":    ("#f4978e", "#0f172a", None, []),
    "waiter":    ("#f8fafc", "#1e2a4a", None, ["apron", "bow"]),
    "chef":      ("#f8fafc", "#1e293b", "chef", ["buttons", "scarf"]),
    "postman":   ("#3b82f6", "#1e293b", ("cap", "#1e3a8a"), ["bag"]),
    "guard":     ("#334155", "#0f172a", ("cap", "#0f172a"), ["badge"]),
    "librarian": ("#a78bfa", "#1e293b", None, ["glasses"]),
    "teacher":   ("#22c55e", "#1e293b", None, ["glasses", "tie"]),
    "doctor":    ("#f8fafc", "#334155", None, ["cross", "buttons"]),
    "worker":    ("#f59e0b", "#1e3a5f", ("cap", "#facc15"), []),
    "manager":   ("#1e3a8a", "#0f172a", None, ["tie"]),
    "student":   ("#60a5fa", "#1e293b", None, ["bag"]),
}


def col(c, default=GOLD):
    return COLORS.get(str(c).lower(), default)


def pill(text, color=GOLD, size=0.3):
    t = Text(str(text), font=F, weight=BOLD, color=color).scale(size)
    r = RoundedRectangle(corner_radius=0.18, width=t.width + 0.45, height=t.height + 0.3, stroke_color=color, stroke_width=2.5,
                         fill_color="#0a1020", fill_opacity=0.9)
    return VGroup(r, t.move_to(r))


class Person(VGroup):
    """flat character, feet at y=0, faces right"""
    def __init__(self, look="casual", seated=False, **kw):
        super().__init__(**kw)
        shirt, pants, hat, extras = LOOKS.get(look, LOOKS["casual"])
        if seated:
            thigh = Rectangle(width=1.0, height=0.34, fill_color=pants, fill_opacity=1, stroke_width=0).move_to([0.3, 1.45, 0])
            shin = Rectangle(width=0.32, height=1.3, fill_color=pants, fill_opacity=1, stroke_width=0).move_to([0.68, 0.72, 0])
            shoe = RoundedRectangle(corner_radius=0.08, width=0.55, height=0.18, fill_color=HAIR, fill_opacity=1, stroke_width=0).move_to([0.8, 0.09, 0])
            legs = VGroup(VGroup(thigh, shin, shoe))
        else:
            l1 = Rectangle(width=0.3, height=1.45, fill_color=pants, fill_opacity=1, stroke_width=0).move_to([-0.17, 0.82, 0])
            l2 = Rectangle(width=0.3, height=1.45, fill_color=pants, fill_opacity=1, stroke_width=0).move_to([0.17, 0.82, 0])
            s1 = RoundedRectangle(corner_radius=0.07, width=0.45, height=0.16, fill_color=HAIR, fill_opacity=1, stroke_width=0).move_to([-0.12, 0.08, 0])
            s2 = s1.copy().move_to([0.27, 0.08, 0])
            legs = VGroup(VGroup(l1, s1), VGroup(l2, s2))
        by = 2.15
        self.legs = legs
        self.torso = RoundedRectangle(corner_radius=0.22, width=0.95, height=1.3, fill_color=shirt, fill_opacity=1, stroke_width=0).move_to([0, by, 0])
        parts = [legs, self.torso]
        if "apron" in extras:
            parts.append(Polygon([-0.46, by - 0.1, 0], [0.46, by - 0.1, 0], [0.42, by - 1.35, 0], [-0.42, by - 1.35, 0],
                                 fill_color="#0f172a", fill_opacity=1, stroke_width=0))
        if "bow" in extras:
            parts.append(VGroup(Triangle(fill_color=HAIR, fill_opacity=1, stroke_width=0).scale(0.08).rotate(-PI / 2).move_to([-0.07, by + 0.55, 0]),
                                Triangle(fill_color=HAIR, fill_opacity=1, stroke_width=0).scale(0.08).rotate(PI / 2).move_to([0.07, by + 0.55, 0])))
        if "buttons" in extras:
            parts.append(VGroup(*[Dot([x, by + y, 0], radius=0.03, color="#94a3b8") for x in (-0.12, 0.12) for y in (0.2, -0.1)]))
        if "scarf" in extras:
            parts.append(Triangle(fill_color=GOLD, fill_opacity=1, stroke_width=0).scale(0.1).rotate(PI).move_to([0, by + 0.55, 0]))
        if "tie" in extras:
            parts.append(Polygon([0, by + 0.6, 0], [0.09, by + 0.4, 0], [0, by - 0.25, 0], [-0.09, by + 0.4, 0], fill_color="#ef4444", fill_opacity=1, stroke_width=0))
        if "bag" in extras:
            parts.append(VGroup(Line([-0.35, by + 0.6, 0], [0.3, by - 0.45, 0], stroke_color="#78350f", stroke_width=5),
                                RoundedRectangle(corner_radius=0.06, width=0.45, height=0.38, fill_color="#92400e", fill_opacity=1, stroke_width=0).move_to([0.3, by - 0.55, 0])))
        if "badge" in extras:
            parts.append(Star(n=5, outer_radius=0.1, fill_color=GOLD, fill_opacity=1, stroke_width=0).move_to([-0.2, by + 0.3, 0]))
        if "cross" in extras:
            parts.append(VGroup(Rectangle(width=0.2, height=0.06, fill_color="#ef4444", fill_opacity=1, stroke_width=0),
                                Rectangle(width=0.06, height=0.2, fill_color="#ef4444", fill_opacity=1, stroke_width=0)).move_to([-0.22, by + 0.3, 0]))
        neck = Rectangle(width=0.22, height=0.2, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to([0, by + 0.72, 0])
        head = Circle(radius=0.36, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to([0, by + 1.1, 0])
        hair = Sector(radius=0.39, angle=PI * 1.15, start_angle=-0.08 * PI, fill_color=HAIR, fill_opacity=1, stroke_width=0).move_to([0, by + 1.27, 0])
        ear = Circle(radius=0.07, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to([0.33, by + 1.06, 0])
        eye = Dot([0.2, by + 1.13, 0], radius=0.035, color=HAIR)
        self.head = VGroup(head, hair, ear, eye)
        if "glasses" in extras:
            self.head.add(Circle(radius=0.09, stroke_color=HAIR, stroke_width=2.5).move_to([0.2, by + 1.13, 0]))
        if hat == "chef":
            self.head.add(VGroup(Rectangle(width=0.62, height=0.32, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to([0, by + 1.55, 0]),
                                 *[Circle(radius=r, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to([x, by + 1.82, 0]) for x, r in [(-0.2, 0.2), (0.2, 0.2), (0, 0.26)]]))
        elif isinstance(hat, tuple):
            self.head.add(VGroup(Sector(radius=0.4, angle=PI, start_angle=0, fill_color=hat[1], fill_opacity=1, stroke_width=0).move_to([0, by + 1.45, 0]),
                                 RoundedRectangle(corner_radius=0.04, width=0.5, height=0.08, fill_color=hat[1], fill_opacity=1, stroke_width=0).move_to([0.3, by + 1.36, 0])))
        self.shoulder = np.array([0.32, by + 0.45, 0])
        upper = Line(self.shoulder, self.shoulder + np.array([0.0, -0.75, 0]), stroke_color=shirt, stroke_width=20)
        hand = Circle(radius=0.11, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to(self.shoulder + np.array([0.0, -0.82, 0]))
        self.arm = VGroup(upper, hand)
        back = Line(np.array([-0.38, by + 0.45, 0]), np.array([-0.45, by - 0.3, 0]), stroke_color=shirt, stroke_width=20)
        self.add(back, *parts, neck, self.head, self.arm)
        self.arm_angle = 0.0

    def raise_arm(self, ang):
        d = ang - self.arm_angle; self.arm_angle = ang
        return Rotate(self.arm, d, about_point=self.arm[0].get_start())

    def hand_point(self):
        return self.arm[1].get_center()


def make_item(kind, label):
    kind = str(kind or "paper").lower(); label = str(label or "")[:14]
    if kind == "box":
        b = Square(0.55, fill_color="#b45309", fill_opacity=1, stroke_width=0)
        tape = Rectangle(width=0.1, height=0.55, fill_color="#fde68a", fill_opacity=1, stroke_width=0)
        g = VGroup(b, tape)
    elif kind == "plate":
        g = VGroup(Ellipse(width=0.75, height=0.18, fill_color=WHITE, fill_opacity=1, stroke_width=0),
                   Ellipse(width=0.55, height=0.13, fill_color=GOLD, fill_opacity=1, stroke_color="#b45309", stroke_width=2),
                   *[Dot([x, 0.0, 0], radius=0.035, color="#dc2626") for x in (-0.15, 0.0, 0.15)])
    elif kind == "letter":
        env = Rectangle(width=0.7, height=0.45, fill_color="#f8fafc", fill_opacity=1, stroke_width=0)
        flap = Polygon(env.get_corner(UL), env.get_corner(UR), env.get_center() + DOWN * 0.03, fill_opacity=0, stroke_color="#94a3b8", stroke_width=2)
        g = VGroup(env, flap)
    elif kind == "book":
        g = VGroup(Rectangle(width=0.5, height=0.62, fill_color="#7c3aed", fill_opacity=1, stroke_width=0),
                   Rectangle(width=0.08, height=0.62, fill_color="#4c1d95", fill_opacity=1, stroke_width=0).shift(LEFT * 0.21))
    elif kind == "key":
        g = VGroup(Circle(radius=0.12, stroke_color=GOLD, stroke_width=6), Line([0.12, 0, 0], [0.5, 0, 0], stroke_color=GOLD, stroke_width=6),
                   Line([0.42, 0, 0], [0.42, -0.12, 0], stroke_color=GOLD, stroke_width=6))
    else:   # paper ticket
        g = VGroup(Rectangle(width=0.42, height=0.55, fill_color="#fef3c7", fill_opacity=1, stroke_width=0),
                   *[Line([-0.13, y, 0], [0.13, y, 0], stroke_color="#94a3b8", stroke_width=2) for y in (0.12, 0.0, -0.12)])
    g.kind = kind; g.label = label
    return g.set_z_index(6)




class LongExplainer(Scene):
    # ---------- helpers ----------
    def bg(self):
        glow = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#b45309", fill_opacity=0.045) for r in np.linspace(0.6, 5.0, 12)]).move_to(P(-1.6, 2.0))
        glow2 = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#1d4ed8", fill_opacity=0.04) for r in np.linspace(0.4, 4.0, 10)]).move_to([4.6, 0, 0])
        dust = VGroup(*[Dot([random.uniform(-8, 8), random.uniform(-4.5, 4.5), 0], radius=random.uniform(0.015, 0.04),
                            color=random.choice(["#fbbf24", "#93c5fd", "#ffffff"])).set_opacity(random.uniform(0.15, 0.5)) for _ in range(100)])
        dust.add_updater(lambda m, dt: m.shift(UP * dt * 0.08))
        for m in (glow, glow2, dust): m.set_z_index(-10)
        self.add(glow, glow2, dust)

    def sync(self):
        left = getattr(self, "need_until", 0) - self.renderer.time
        if left > 0.03: self.wait(left)

    def progress(self, frac):
        self.bar.stretch_to_fit_width(max(0.01, 16 * frac), about_edge=LEFT)

    def say(self, key, text):
        """voice clip + big word-by-word captions (4 words at a time, spoken words bright)"""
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
            txt = VGroup(*[Text(w, font=F, weight=BOLD, color=WHITE if g0 + k <= i else "#94a3b8").scale(0.62)
                           for k, w in enumerate(words[g0:g0 + 4])]).arrange(RIGHT, buff=0.2)
            if txt.width > 12: txt.scale_to_fit_width(12)
            box = RoundedRectangle(corner_radius=0.22, width=txt.width + 0.6, height=txt.height + 0.4, fill_color="#0f172a",
                                   fill_opacity=0.92, stroke_color="#1e3a5f", stroke_width=2)
            m.become(VGroup(box, txt.move_to(box)).move_to([0, -3.8, 0]).set_z_index(30))
        holder.add_updater(upd)
        self.add(holder); self.cap = holder

    def header(self, title, sub, first=False):
        t = Text(str(title)[:40], font=F, weight=BOLD, color="#cbd5e1").scale(0.62)
        if t.width > 11: t.scale_to_fit_width(11)
        line = Line(LEFT * 0.6, RIGHT * 0.6, stroke_color=GREEN if not first else GOLD, stroke_width=5)
        s = Text(str(sub)[:50], font=F, color="#94a3b8").scale(0.34)
        g = VGroup(t, line, s).arrange(DOWN, buff=0.14).move_to([0, 3.35, 0])
        if first or getattr(self, "hdr", None) is None:
            self.play(FadeIn(t, shift=DOWN * 0.3), GrowFromCenter(line), FadeIn(s), run_time=0.6)
        else:
            self.play(FadeOut(self.hdr, shift=UP * 0.3), FadeIn(g, shift=UP * 0.3), run_time=0.5)
        self.hdr = g

    def walk(self, p, x, rt=None):
        x0 = p.torso.get_x()
        if abs(x - x0) < 0.05: return
        rt = rt or max(0.6, abs(x - x0) * 0.7)
        base = [l.get_center() - p.torso.get_center() for l in p.legs]
        lab = self.labels.get(p.cid)

        def f(m, a):
            m.shift(RIGHT * (x0 + (x - x0) * a - m.torso.get_x()))
            c = m.torso.get_center()
            for j, l in enumerate(m.legs):
                l.move_to(c + base[j] + UP * 0.06 * abs(math.sin(a * rt * 10 + j * PI / 2)) * (1 if a < 1 else 0))
            if lab is not None: lab.set_x(m.torso.get_x())
        self.play(UpdateFromAlphaFunc(p, f), run_time=rt, rate_func=linear)

    def ensure(self, cid):
        if cid in self.people and cid not in self.shown:
            self.play(FadeIn(self.people[cid], shift=UP * 0.3), FadeIn(self.labels[cid]), run_time=0.5)
            self.shown.add(cid)

    def clear_overlay(self):
        if getattr(self, "overlay", None) is not None:
            self.play(FadeOut(self.overlay), run_time=0.3); self.overlay = None

    def key_point(self, text):
        """the step's short summary, shown big on the right while no card is there"""
        self.drop_key_point()
        lines = textwrap.wrap(str(text), 22)[:3]
        if not lines: return
        lab = Text("KEY POINT", font=F, weight=BOLD, color=GOLD).scale(0.3)
        t = Paragraph(*lines, font=F, weight=BOLD, color=WHITE, line_spacing=0.9, alignment="center").scale(0.62)
        if t.width > 6.0: t.scale_to_fit_width(6.0)
        g = VGroup(lab, Line(LEFT * 0.5, RIGHT * 0.5, stroke_color=GOLD, stroke_width=4), t).arrange(DOWN, buff=0.2).move_to(STAGE).set_z_index(19)
        self.play(FadeIn(g, shift=UP * 0.2), run_time=0.4)
        self.kp = g

    def drop_key_point(self):
        if getattr(self, "kp", None) is not None:
            self.play(FadeOut(self.kp), run_time=0.25); self.kp = None

    def show_overlay(self, inner, color, lag=True):
        self.clear_overlay(); self.drop_key_point()
        if inner.width > 6.2: inner.scale_to_fit_width(6.2)
        if inner.height > 4.6: inner.scale_to_fit_height(4.6)
        grow = min(5.6 / max(inner.width, 0.01), 3.8 / max(inner.height, 0.01), 1.6)
        if grow > 1: inner.scale(grow)
        bg = RoundedRectangle(corner_radius=0.3, width=inner.width + 0.8, height=inner.height + 0.7, fill_color="#0f172a", fill_opacity=0.96,
                              stroke_color=color, stroke_width=2.5)
        g = VGroup(bg, inner.move_to(bg)).move_to(STAGE).set_z_index(20)
        self.play(FadeIn(bg, scale=0.9), run_time=0.35)
        if lag:
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in inner], lag_ratio=0.3), run_time=0.4 + 0.4 * len(inner))
        self.overlay = g

    # ---------- the actions the AI can use ----------
    def act_talk(self, a, temp):
        who = a.get("who")
        if who not in self.people: return
        self.ensure(who)
        p = self.people[who]
        lines = textwrap.wrap(str(a.get("text", "")), 13)[:3] or ["..."]
        t = Paragraph(*lines, font=F, weight=BOLD, color="#0f172a", line_spacing=0.8, alignment="center").scale(0.3)
        bb = RoundedRectangle(corner_radius=0.18, width=t.width + 0.36, height=t.height + 0.28, fill_color=WHITE, fill_opacity=1, stroke_width=0)
        tail = Polygon([-0.1, 0, 0], [0.2, 0, 0], [-0.22, -0.3, 0], fill_color=WHITE, fill_opacity=1, stroke_width=0)
        b = VGroup(bb, t.move_to(bb), tail.next_to(bb, DOWN, 0).shift(LEFT * 0.3)).move_to(p.head.get_center() + UP * 1.05 + RIGHT * 0.45).set_z_index(10)
        if b.get_right()[0] > P(4.3, 0)[0]: b.shift(LEFT * (b.get_right()[0] - P(4.3, 0)[0]))
        if b.get_top()[1] > 1.85: b.shift(DOWN * (b.get_top()[1] - 1.85))
        self.play(p.raise_arm(1.9 if who == self.ids[0] else 1.2), GrowFromPoint(b, p.head.get_center()), run_time=0.45)
        self.play(p.raise_arm(0), run_time=0.3)
        temp.append(b)

    def near(self, side):
        return P({"left": -0.6, "mid": 0.2, "right": 1.15}[side], 0)[0]

    def act_walk(self, a, temp):
        to = a.get("to")
        self.ensure(self.ids[1])
        side = "left" if to == self.ids[0] else "right" if to == self.ids[2] else "mid"
        self.walk(self.people[self.ids[1]], self.near(side))

    def drop_spot(self, target, item):
        if target == self.ids[0]: return P(-1.7, 1.25) + UP * item.height / 2
        if item.kind == "paper": return P(2.1, GROUND + 3.15)
        return P(2.35, GROUND + 1.6) + UP * item.height / 2

    def act_carry(self, a, temp):
        to = a.get("to")
        if to not in (self.ids[0], self.ids[2]): to = self.ids[2]
        wid = self.ids[1]; w = self.people[wid]
        self.ensure(wid); self.ensure(to)
        src = self.ids[2] if to == self.ids[0] else self.ids[0]
        item = make_item(a.get("item"), a.get("text")).scale(SC)
        self.walk(w, self.near("left" if src == self.ids[0] else "right"))
        old = self.placed.get(src)
        if old is not None and old.kind != "paper":
            self.play(FadeOut(old), run_time=0.2); self.placed.pop(src, None)
        self.play(w.raise_arm(-1.2), run_time=0.25)
        item.move_to(w.hand_point() + UP * 0.22)
        tag = pill(item.label, "#fde68a", 0.2).next_to(item, UP, 0.06).set_z_index(7) if item.label else None
        self.play(FadeIn(item, scale=0.5), *([FadeIn(tag)] if tag else []), run_time=0.3)
        item.add_updater(lambda m: m.move_to(w.hand_point() + UP * 0.22))
        if tag: tag.add_updater(lambda m: m.next_to(item, UP, 0.06))
        self.walk(w, self.near("left" if to == self.ids[0] else "right"))
        item.clear_updaters()
        if tag: tag.clear_updaters()
        spot = self.drop_spot(to, item)
        if to == self.ids[2] and item.kind == "paper":
            tk = VGroup(RoundedRectangle(corner_radius=0.05, width=1.15 * SC, height=1.2 * SC, fill_color="#fef3c7", fill_opacity=1, stroke_width=0))
            t1 = Text(item.label or "REQUEST", font=M, weight=BOLD, color="#0f172a").scale(0.18)
            if t1.width > 0.9: t1.scale_to_fit_width(0.9)
            tk.add(t1.move_to(tk[0].get_top() + DOWN * 0.18))
            sub = str(a.get("note", ""))[:12]
            if sub:
                t2 = Text(sub, font=F, weight=BOLD, color="#0f172a").scale(0.2)
                if t2.width > 0.9: t2.scale_to_fit_width(0.9)
                tk.add(t2.move_to(tk[0].get_center() + UP * 0.05))
            tk.move_to(spot).set_z_index(6); tk.kind = "paper"
            old = self.placed.get(to)
            if old is not None: self.play(FadeOut(old), run_time=0.2)
            self.play(ReplacementTransform(VGroup(item, *([tag] if tag else [])), tk), w.raise_arm(0), run_time=0.6)
            self.placed[to] = tk
        else:
            old = self.placed.get(to)
            if old is not None and old.kind != "paper": self.play(FadeOut(old), run_time=0.2)
            grp = VGroup(item, *([tag] if tag else [])); grp.kind = item.kind
            self.play(grp.animate.shift(spot - item.get_center()), w.raise_arm(0), run_time=0.45)
            self.play(Flash(item.get_center(), color=GOLD, line_length=0.22), run_time=0.4)
            self.placed[to] = grp

    def act_work(self, a, temp):
        who = a.get("who") if a.get("who") in self.people else self.ids[2]
        self.ensure(who)
        p = self.people[who]
        gear = VGroup(Circle(radius=0.2, stroke_color=GOLD, stroke_width=6),
                      *[Line([0, 0.2, 0], [0, 0.31, 0], stroke_color=GOLD, stroke_width=8).rotate(k * PI / 4, about_point=ORIGIN) for k in range(8)])
        gear.move_to(p.head.get_center() + UP * 0.65 + RIGHT * 0.5).set_z_index(8)
        self.play(FadeIn(gear, scale=0.5), p.raise_arm(0.9), run_time=0.35)
        for _ in range(3):
            self.play(Rotate(gear, PI / 2), p.arm.animate.shift(UP * 0.08), rate_func=there_and_back, run_time=0.3)
        r = pill(str(a.get("result", "DONE ✓"))[:14], GREEN, 0.22)
        tk = self.placed.get(who)
        if tk is not None and getattr(tk, "kind", "") == "paper": r.move_to(tk.get_bottom() + UP * 0.22)
        else: r.move_to(p.head.get_center() + UP * 0.65)
        r.set_z_index(9)
        self.play(FadeOut(gear), p.raise_arm(0), FadeIn(r, scale=1.6), Flash(r.get_center(), color=GREEN, line_length=0.22), run_time=0.5)
        if tk is not None: tk.add(r)
        else: temp.append(r)

    def act_flow(self, a, temp):
        if self.flow is not None: return
        flow = VGroup(*[pill(self.chars[i].get("role", i)[:10].upper(), GOLD, 0.26) for i in self.ids]).arrange(RIGHT, buff=0.75)
        if flow.width > 7.0: flow.scale_to_fit_width(7.0)
        flow.move_to([P(0, 0)[0], 2.2, 0])
        arrows = VGroup(*[DashedLine(flow[i].get_right(), flow[i + 1].get_left(), stroke_color=GOLD, stroke_width=3, dash_length=0.08).add_tip(tip_length=0.14)
                          for i in range(2)])
        self.play(FadeIn(flow[0]), run_time=0.25)
        self.play(Create(arrows[0]), FadeIn(flow[1]), run_time=0.35)
        self.play(Create(arrows[1]), FadeIn(flow[2]), run_time=0.35)
        self.flow = VGroup(flow, arrows); self.flow_backed = False

    def act_flow_back(self, a, temp):
        if self.flow is None: self.act_flow({}, temp)
        if self.flow_backed: return
        f = self.flow[0]
        back = DashedLine(f[2].get_bottom() + DOWN * 0.1, f[0].get_bottom() + DOWN * 0.1, stroke_color="#34d399", stroke_width=3,
                          dash_length=0.08).add_tip(tip_length=0.14)
        lab = Text(str(a.get("label", "RESPONSE"))[:14], font=F, weight=BOLD, color="#34d399").scale(0.2).next_to(back, DOWN, 0.05)
        self.play(Create(back), FadeIn(lab), run_time=0.5)
        self.flow.add(back, lab); self.flow_backed = True

    def act_header(self, a, temp):
        self.header(a.get("title", ""), a.get("sub", ""))

    def act_card(self, a, temp):
        c = col(a.get("color"), "#facc15")
        rows = VGroup(*[Text(str(l)[:34], font=M, color=c if i == 0 else "#cbd5e1").scale(0.42) for i, l in enumerate(a.get("lines", [])[:8])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        self.show_overlay(rows, c)

    def act_map(self, a, temp):
        palette = ["#f4978e", "#f8fafc", GOLD, "#60a5fa", "#34d399", "#a78bfa"]
        tab = VGroup()
        for i, it in enumerate(a.get("rows", [])[:6]):
            left, _, right = str(it).partition("=")
            tab.add(VGroup(Text(left.strip()[:16], font=F, weight=BOLD, color=palette[i % 6]).scale(0.45),
                           Text("=", font=F, color="#64748b").scale(0.45),
                           Text(right.strip()[:18], font=F, weight=BOLD, color=WHITE).scale(0.45)))
        tab.arrange(DOWN, buff=0.24)
        for r in tab:
            r[1].set_x(0); r[0].set_x(-0.3 - r[0].width / 2); r[2].set_x(0.3 + r[2].width / 2)
        self.show_overlay(tab, GOLD)

    def act_chips(self, a, temp):
        pal = [GREEN, GOLD, "#3b82f6", "#ef4444"]
        chips = VGroup()
        for i, it in enumerate(a.get("items", [])[:4]):
            name, _, sub = str(it).partition(":")
            b = RoundedRectangle(corner_radius=0.18, width=1.7, height=0.58, fill_color=pal[i % 4], fill_opacity=0.95, stroke_width=0)
            tx = Text(name.strip()[:9], font=M, weight=BOLD, color="#0a1020").scale(0.34)
            if tx.width > 1.55: tx.scale_to_fit_width(1.55)
            chips.add(VGroup(VGroup(b, tx.move_to(b)), Text(sub.strip()[:24], font=F, color=WHITE).scale(0.4)).arrange(RIGHT, buff=0.3))
        chips.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.show_overlay(chips, "#60a5fa")

    def act_list(self, a, temp):
        rows = VGroup()
        for i, it in enumerate(a.get("items", [])[:5]):
            num = VGroup(Circle(radius=0.22, fill_color=GOLD, fill_opacity=1, stroke_width=0), Text(str(i + 1), font=F, weight=BOLD, color="#0a1020").scale(0.36))
            num[1].move_to(num[0])
            rows.add(VGroup(num, Text(str(it)[:40], font=F, color=WHITE).scale(0.4)).arrange(RIGHT, buff=0.25))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        self.show_overlay(rows, GOLD)

    def act_compare(self, a, temp):
        items = [x for x in a.get("items", []) if isinstance(x, dict)][:4]
        if not items: return
        try:
            mx = max(float(x.get("value", 1)) for x in items) or 1
        except Exception:
            return
        unit = str(a.get("unit", ""))[:8]
        pal = ["#f87171", "#4ade80", "#38bdf8", "#facc15"]
        rows = VGroup()
        for i, x in enumerate(items):
            lab = Text(str(x.get("label", ""))[:14], font=F, weight=BOLD, color=WHITE).scale(0.4)
            full = max(0.08, 3.6 * float(x.get("value", 0)) / mx)
            bar = Rectangle(width=full, height=0.42, stroke_width=0, fill_color=pal[i % 4], fill_opacity=1)
            val = Text(f"{float(x.get('value', 0)):g} {unit}", font=M, weight=BOLD, color=WHITE).scale(0.34)
            rows.add(VGroup(lab, bar, val))
        for i, r in enumerate(rows):
            r[0].move_to([-0.2, -i * 0.7, 0], aligned_edge=RIGHT)
            r[1].move_to([0.1, -i * 0.7, 0], aligned_edge=LEFT)
            r[2].next_to(r[1], RIGHT, 0.12)
        self.show_overlay(rows, "#38bdf8", lag=False)
        self.play(*[GrowFromEdge(r[1], LEFT) for r in rows], *[FadeIn(r[0]) for r in rows], run_time=1.2)
        self.play(*[FadeIn(r[2], shift=LEFT * 0.2) for r in rows], run_time=0.4)

    def act_cheer(self, a, temp):
        left = getattr(self, "need_until", 0) - self.renderer.time - 1.3
        if left > 0.05 and self.overlay is not None: self.wait(left)
        self.clear_overlay(); self.drop_key_point()
        t = Text(str(a.get("text", "That's it!"))[:24], font=F, weight=BOLD, color=GOLD).scale(0.9)
        if t.width > 6.0: t.scale_to_fit_width(6.0)
        bg = RoundedRectangle(corner_radius=0.25, width=t.width + 0.7, height=t.height + 0.5, fill_color="#0a1020", fill_opacity=0.9,
                              stroke_color=GOLD, stroke_width=2)
        t = VGroup(bg, t.move_to(bg)).move_to(STAGE).set_z_index(20)
        self.play(FadeIn(t, scale=1.4), run_time=0.5)
        self.play(*[self.people[i].raise_arm(1.6) for i in self.shown], run_time=0.5)
        self.play(*[self.people[i].raise_arm(0) for i in self.shown], run_time=0.4)
        temp.append(t)

    # ---------- chapters ----------
    def chapter_card(self, n, total, name):
        self.marks.append([name, round(self.renderer.time, 1)])
        bg = Rectangle(width=16, height=9, stroke_width=0, fill_color="#0a1020", fill_opacity=0.96).set_z_index(40)
        num = Text(f"CHAPTER {n}", font=F, weight=BOLD, color=GOLD).scale(0.6)
        nm = Text(name[:40], font=F, weight=BOLD, color=WHITE).scale(1.0)
        if nm.width > 13: nm.scale_to_fit_width(13)
        line = Line(LEFT * 2.5, RIGHT * 2.5, stroke_color=GREEN, stroke_width=6)
        dots = VGroup(*[Dot(radius=0.09, color=GOLD if i < n else "#334155") for i in range(total)]).arrange(RIGHT, buff=0.25)
        g = VGroup(num, nm, line, dots).arrange(DOWN, buff=0.35).set_z_index(41)
        self.play(FadeIn(bg), FadeIn(num, shift=DOWN * 0.3), run_time=0.4)
        self.play(Write(nm), GrowFromCenter(line), FadeIn(dots), run_time=0.9)
        self.wait(0.6)
        # fresh stage for the new chapter (characters stay, props are cleared)
        rem = [m for m in self.placed.values()]
        self.placed = {}
        if self.overlay is not None: rem.append(self.overlay); self.overlay = None
        if getattr(self, "kp", None) is not None: rem.append(self.kp); self.kp = None
        for m in rem:
            self.remove(*m.get_family())
        w = self.people[self.ids[1]]
        if self.ids[1] in self.shown:
            w.shift(RIGHT * (self.near("mid") - w.torso.get_x())); self.labels[self.ids[1]].set_x(w.torso.get_x())
        self.chap_label.become(Text(f"{n}/{total}  {name}"[:46], font=F, weight=BOLD, color="#94a3b8").scale(0.28)
                               .move_to([-7.7, 4.1, 0], aligned_edge=LEFT).set_z_index(30))
        self.play(FadeOut(VGroup(bg, g), shift=UP * 0.5), run_time=0.45)
        self.header(name, f"{SPEC.get('place', 'A story')} · chapter {n} of {total}")

    def construct(self):
        S = SPEC
        self.bg()
        track = Rectangle(width=16, height=0.06, stroke_width=0, fill_color="#1e293b", fill_opacity=1).move_to([0, 4.47, 0])
        self.bar = Rectangle(width=0.01, height=0.06, stroke_width=0, fill_color=GOLD, fill_opacity=1).align_to(track, LEFT).set_y(4.47)
        self.add(track, self.bar)
        badge = pill("LEARN & IMPLEMENT  ·  " + S.get("channel", "@learnbySaurabhSrivastava"), "#60a5fa", 0.22)
        self.add(badge.move_to([7.75 - badge.width / 2, 4.1, 0]).set_z_index(30))
        self.chap_label = Text(" ", font=F).scale(0.3).move_to([-7.7, 4.1, 0]); self.add(self.chap_label)
        self.hdr = None
        self.header("HOW DOES IT WORK?", f"{S.get('place', 'A story')}, step by step", first=True)

        # the set (story units, placed on the left)
        floor = Line(P(-4.3, GROUND), P(4.6, GROUND), stroke_color=GOLD, stroke_width=2, stroke_opacity=0.6)
        arch = VGroup(Line(P(-4.0, GROUND), P(-4.0, 2.2)), Arc(radius=1.5 * SC, start_angle=0, angle=PI).move_to(P(-2.5, 2.95)),
                      Line(P(-1.0, GROUND), P(-1.0, 2.2))).set_stroke(GOLD, 1.5, 0.35)
        lamp = VGroup(Line(P(-2.2, 4.0), P(-2.2, 3.4), stroke_color=GOLD, stroke_width=1.5, stroke_opacity=0.5),
                      Triangle(stroke_color=GOLD, stroke_width=1.5, fill_opacity=0).scale(0.22).move_to(P(-2.2, 3.3)).set_stroke(opacity=0.6))
        chair = VGroup(RoundedRectangle(corner_radius=0.13, width=0.45 * SC, height=1.6 * SC, fill_color="#9f1239", fill_opacity=1, stroke_width=0).move_to(P(-3.6, 1.6)),
                       Rectangle(width=1.1 * SC, height=0.18 * SC, fill_color="#9f1239", fill_opacity=1, stroke_width=0).move_to(P(-3.15, 0.85)),
                       Line(P(-3.65, 0.8), P(-3.8, GROUND), stroke_color=WHITE, stroke_width=4),
                       Line(P(-2.7, 0.8), P(-2.55, GROUND), stroke_color=WHITE, stroke_width=4))
        table = VGroup(Rectangle(width=1.6 * SC, height=0.12 * SC, fill_color="#e2e8f0", fill_opacity=1, stroke_width=0).move_to(P(-1.7, 1.15)),
                       Line(P(-2.3, 1.1), P(-2.4, GROUND), stroke_color=WHITE, stroke_width=4),
                       Line(P(-1.1, 1.1), P(-1.0, GROUND), stroke_color=WHITE, stroke_width=4)).set_z_index(2)
        booth = RoundedRectangle(corner_radius=0.22, width=2.7 * SC, height=4.5 * SC, fill_color="#1e293b", fill_opacity=0.9, stroke_color=GOLD, stroke_width=2).move_to(P(2.95, GROUND + 2.25))
        btitle = Text(str(S.get("booth", "OFFICE"))[:12].upper(), font=F, weight=BOLD, color=GOLD).scale(0.26)
        if btitle.width > 2.0: btitle.scale_to_fit_width(2.0)
        btitle.move_to(P(2.95, GROUND + 4.2))
        shelf = Line(P(1.9, GROUND + 3.85), P(4.0, GROUND + 3.85), stroke_color="#94a3b8", stroke_width=4)
        counter = Rectangle(width=2.9 * SC, height=0.18 * SC, fill_color="#cbd5e1", fill_opacity=1, stroke_width=0).move_to(P(2.95, GROUND + 1.45)).set_z_index(2)

        self.chars = {c["id"]: c for c in S["characters"][:3]}
        self.ids = [c["id"] for c in S["characters"][:3]]
        self.people, self.labels, self.shown, self.placed = {}, {}, set(), {}
        self.flow = None; self.overlay = None; self.flow_backed = False
        for k, cid in enumerate(self.ids):
            look = self.chars[cid].get("look", "casual")
            if k == 0:
                p = Person(look, seated=True).scale(0.95 * SC); p.move_to(P(X_LEFT, 0)).set_y(P(0, GROUND)[1], direction=DOWN)
            elif k == 1:
                p = Person(look).scale(0.95 * SC); p.move_to(P(X_MID, 0)).align_to(Dot(P(0, GROUND)), DOWN)
            else:
                p = Person(look).scale(0.92 * SC); p.move_to(P(X_RIGHT, 0)).align_to(Dot(P(0, GROUND + 0.2)), DOWN)
            p.set_z_index(1); p.cid = cid
            self.people[cid] = p
            self.labels[cid] = pill(str(self.chars[cid].get("role", cid))[:12].upper(), GOLD, 0.26).move_to(
                [P(X_LEFT, 0)[0] if k == 0 else p.torso.get_x(), P(0, GROUND - 0.5)[1], 0]).set_z_index(3)

        # intro: hook word + agenda on the right, the set on the left
        self.say("intro", S.get("intro_say", S["title"]))
        hook = Text(str(S.get("hook_word", "TECH"))[:18], font=F, weight=BOLD, color=GOLD)
        hook.scale_to_fit_width(min(6.2, hook.width * 1.6))
        if hook.height > 1.2: hook.scale_to_fit_height(1.2)
        hsub = Text(str(S.get("hook_sub", "explained simply"))[:34], font=F, color=WHITE).scale(0.48)
        if hsub.width > 6.2: hsub.scale_to_fit_width(6.2)
        hk = VGroup(hook, hsub).arrange(DOWN, buff=0.25).move_to(STAGE + UP * 0.6).set_z_index(25)
        self.play(FadeIn(hook, scale=3), run_time=0.5)
        self.play(Write(hsub), Create(floor), FadeIn(arch), FadeIn(lamp), run_time=0.7)
        self.play(FadeIn(chair), FadeIn(table), FadeIn(VGroup(booth, btitle, shelf), shift=UP * 0.3), FadeIn(counter), run_time=0.7)
        if S.get("agenda"):
            ag = VGroup(*[Text(f"{i + 1}. {a}"[:40], font=F, color="#cbd5e1").scale(0.36) for i, a in enumerate(S["agenda"][:6])]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
            if ag.width > 6.2: ag.scale_to_fit_width(6.2)
            self.play(hk.animate.scale(0.7).move_to(STAGE + UP * 2.0), run_time=0.5)
            ag.next_to(hk, DOWN, 0.4).set_z_index(25)
            self.play(LaggedStart(*[FadeIn(a, shift=RIGHT * 0.3) for a in ag], lag_ratio=0.25), run_time=1.6)
            self.sync()
            self.play(FadeOut(ag), FadeOut(hk), run_time=0.4)
        else:
            self.sync()
            self.play(FadeOut(hk, scale=0.6), run_time=0.4)

        handlers = {"talk": self.act_talk, "walk": self.act_walk, "carry": self.act_carry, "work": self.act_work,
                    "flow": self.act_flow, "flow_back": self.act_flow_back, "header": self.act_header, "card": self.act_card,
                    "map": self.act_map, "chips": self.act_chips, "list": self.act_list, "compare": self.act_compare, "cheer": self.act_cheer}
        LISTS = {"map": "rows", "chips": "items", "list": "items", "compare": "items"}
        OVER = ("map", "chips", "card", "list", "compare")
        chapters = S["chapters"]
        self.marks = [["Intro", 0.0]]
        all_steps = [s for ch in chapters for s in ch["steps"]]
        k = 0
        for ci, ch in enumerate(chapters):
            self.chapter_card(ci + 1, len(chapters), ch["name"])
            for i, st in enumerate(ch["steps"]):
                self.say(f"s{k}", st.get("say", ""))
                temp = []
                if self.overlay is None and not any(n in OVER for a in st.get("do", []) if isinstance(a, dict) for n in a):
                    self.key_point(st.get("bubble", ""))
                for act in st.get("do", [])[:5]:
                    try:
                        if not isinstance(act, dict) or not act: continue
                        name, val = next(iter(act.items()))
                        if name == "enter":
                            for cid in (val if isinstance(val, list) else [val]): self.ensure(cid)
                        elif name in handlers:
                            if name in LISTS and isinstance(val, list): val = {LISTS[name]: val, **({"unit": act.get("unit")} if act.get("unit") else {})}
                            handlers[name](val if isinstance(val, dict) else {}, temp)
                    except Exception as e:
                        print("skipped action", act, e)
                k += 1
                self.progress(k / max(1, len(all_steps)))
                self.sync()
                self.drop_key_point()
                if temp: self.play(*[FadeOut(t) for t in temp], run_time=0.3)
                nxt = all_steps[k] if k < len(all_steps) else {}
                if self.overlay is not None and not any(n in OVER for a in nxt.get("do", []) if isinstance(a, dict) for n in a):
                    self.clear_overlay()
        for cid in self.ids: self.ensure(cid)

        # recap + subscribe
        self.marks.append(["Recap", round(self.renderer.time, 1)])
        json.dump(self.marks, open("chapters.json", "w", encoding="utf-8"), ensure_ascii=False)
        self.header("QUICK RECAP", S.get("title", "")[:50])
        self.say("recap", S.get("recap_say", "Quick recap."))
        if S.get("recap"):
            rec = VGroup(*[VGroup(Text("✓", font=F, weight=BOLD, color="#4ade80").scale(0.45), Text(str(r)[:44], font=F, color=WHITE).scale(0.4)).arrange(RIGHT, buff=0.2)
                           for r in S["recap"][:5]]).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
            self.show_overlay(rec, GREEN)
        self.sync()
        self.clear_overlay()
        self.say("outro", "Subscribe for more!")
        fade = Rectangle(width=16, height=7.4, stroke_width=0, fill_color="#0a1020", fill_opacity=0.88).move_to([0, 0.5, 0]).set_z_index(25)
        name = Text("Learn & Implement by Saurabh", font=F, weight=BOLD, color=WHITE).scale(0.8)
        handle = Text(S.get("channel", "@learnbySaurabhSrivastava"), font=F, color="#38bdf8").scale(0.42)
        btn = RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#ef4444", fill_opacity=1, stroke_width=0)
        button = VGroup(btn, Text("SUBSCRIBE", font=F, weight=BOLD, color=WHITE).scale(0.6).move_to(btn))
        card = VGroup(name, handle, button).arrange(DOWN, buff=0.35).move_to([0, 0.6, 0]).set_z_index(26)
        self.play(FadeIn(fade), FadeIn(VGroup(name, handle), shift=UP * 0.3), run_time=0.5)
        self.play(GrowFromCenter(button), run_time=0.5, rate_func=rate_functions.ease_out_back)
        hand = Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).scale(0.22).rotate(PI / 6).set_z_index(27)
        hand.move_to(button.get_center() + DOWN * 1.2 + RIGHT * 1.2)
        self.play(FadeIn(hand), hand.animate.move_to(button.get_center() + DOWN * 0.15 + RIGHT * 0.3), run_time=0.6)
        done_b = VGroup(RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#475569", fill_opacity=1, stroke_width=0),
                        Text("SUBSCRIBED", font=F, weight=BOLD, color=WHITE).scale(0.6)).move_to(button).set_z_index(26)
        done_b[1].move_to(done_b[0])
        self.play(button.animate.scale(0.92), rate_func=there_and_back, run_time=0.25)
        self.play(Transform(button, done_b), Flash(button.get_center(), color="#ef4444", line_length=0.4, num_lines=14), FadeOut(hand), run_time=0.5)
        self.sync()
        self.wait(1.0)
