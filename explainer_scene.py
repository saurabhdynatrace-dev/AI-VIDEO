# Animated tech explainer as an ANALOGY STORY (Manim) - flat characters, warm glow, big word-by-word captions
# reads spec.json (the story) + voice.json (voice clips).  Rendered by explainer.py:  manim -qh explainer_scene.py Explainer
from manim import *
import random, json, os, math, textwrap

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9, 16
config.frame_rate = 30
config.background_color = "#0a1020"
F, M = "DejaVu Sans", "DejaVu Sans Mono"
random.seed(4)
SPEC = json.load(open("spec.json", encoding="utf-8"))
VOICE = json.load(open("voice.json", encoding="utf-8")) if os.path.exists("voice.json") else {}
GOLD = "#f59e0b"; GREEN = "#22c55e"; GROUND = -0.9
SKIN = "#f0b98d"; HAIR = "#1c1d33"
COLORS = {"yellow": "#facc15", "blue": "#38bdf8", "green": "#4ade80", "purple": "#a78bfa", "pink": "#f472b6",
          "orange": "#fb923c", "red": "#f87171", "white": "#f8fafc", "gold": GOLD}
# x positions: left character (seated), middle character (the one who walks), right character (inside the booth)
X_LEFT, X_MID, X_RIGHT = -3.05, 0.2, 2.95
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


class Explainer(Scene):
    # ---------- helpers ----------
    def bg(self):
        glow = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#b45309", fill_opacity=0.045) for r in np.linspace(0.6, 4.6, 12)]).move_to([-1.6, 2.4, 0])
        glow2 = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#1d4ed8", fill_opacity=0.04) for r in np.linspace(0.4, 2.6, 8)]).move_to([2.95, 1.6, 0])
        dust = VGroup(*[Dot([random.uniform(-4.5, 4.5), random.uniform(-8, 8), 0], radius=random.uniform(0.015, 0.04),
                            color=random.choice(["#fbbf24", "#93c5fd", "#ffffff"])).set_opacity(random.uniform(0.15, 0.5)) for _ in range(80)])
        dust.add_updater(lambda m, dt: m.shift(UP * dt * 0.1))
        for m in (glow, glow2, dust): m.set_z_index(-10)
        self.add(glow, glow2, dust)

    def sync(self):
        left = getattr(self, "need_until", 0) - self.renderer.time
        if left > 0.03: self.wait(left)

    def say(self, key, text):
        """voice clip + big word-by-word captions (3 words at a time, spoken words bright)"""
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
            g0 = (i // 3) * 3
            txt = VGroup(*[Text(w, font=F, weight=BOLD, color=WHITE if g0 + k <= i else "#94a3b8").scale(0.75)
                           for k, w in enumerate(words[g0:g0 + 3])]).arrange(RIGHT, buff=0.22)
            if txt.width > 7.6: txt.scale_to_fit_width(7.6)
            box = RoundedRectangle(corner_radius=0.25, width=txt.width + 0.6, height=txt.height + 0.5, fill_color="#0f172a",
                                   fill_opacity=0.92, stroke_color="#1e3a5f", stroke_width=2)
            m.become(VGroup(box, txt.move_to(box)).move_to([0, -3.7, 0]).set_z_index(30))
        holder.add_updater(upd)
        self.add(holder); self.cap = holder

    def header(self, title, sub, first=False):
        t = Text(str(title)[:28], font=F, weight=BOLD, color="#cbd5e1").scale(0.85)
        if t.width > 8.2: t.scale_to_fit_width(8.2)
        line = Line(LEFT * 0.6, RIGHT * 0.6, stroke_color=GREEN if not first else GOLD, stroke_width=6)
        s = Text(str(sub)[:40], font=F, color="#94a3b8").scale(0.42)
        if s.width > 8.2: s.scale_to_fit_width(8.2)
        g = VGroup(t, line, s).arrange(DOWN, buff=0.2).move_to([0, 6.0, 0])
        if first:
            self.play(FadeIn(t, shift=DOWN * 0.3), GrowFromCenter(line), FadeIn(s), run_time=0.7)
        else:
            self.play(FadeOut(self.hdr, shift=UP * 0.3), FadeIn(g, shift=UP * 0.3), run_time=0.5)
        self.hdr = g

    def walk(self, p, x, rt=None):
        x0 = p.torso.get_x()
        if abs(x - x0) < 0.05: return
        rt = rt or max(0.6, abs(x - x0) * 0.6)
        base = [l.get_center() - p.torso.get_center() for l in p.legs]
        lab = self.labels.get(p.cid)

        def f(m, a):
            m.shift(RIGHT * (x0 + (x - x0) * a - m.torso.get_x()))
            c = m.torso.get_center()
            for j, l in enumerate(m.legs):
                l.move_to(c + base[j] + UP * 0.07 * abs(math.sin(a * rt * 10 + j * PI / 2)) * (1 if a < 1 else 0))
            if lab is not None: lab.set_x(m.torso.get_x())
        self.play(UpdateFromAlphaFunc(p, f), run_time=rt, rate_func=linear)

    def ensure(self, cid):
        if cid in self.people and cid not in self.shown:
            p = self.people[cid]
            self.play(FadeIn(p, shift=UP * 0.3), FadeIn(self.labels[cid]), run_time=0.5)
            self.shown.add(cid)

    def clear_overlay(self):
        if getattr(self, "overlay", None) is not None:
            self.play(FadeOut(self.overlay), run_time=0.3); self.overlay = None

    def show_overlay(self, inner, color):
        self.clear_overlay()
        if inner.width > 7.4: inner.scale_to_fit_width(7.4)
        bg = RoundedRectangle(corner_radius=0.3, width=inner.width + 0.8, height=inner.height + 0.6, fill_color="#0f172a", fill_opacity=0.96,
                              stroke_color=color, stroke_width=2.5)
        g = VGroup(bg, inner.move_to(bg)).move_to([0, 1.4, 0]).set_z_index(20)
        self.play(FadeIn(bg, scale=0.9), run_time=0.35)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in inner], lag_ratio=0.3), run_time=0.4 + 0.4 * len(inner))
        self.overlay = g

    # ---------- the actions the AI can use ----------
    def act_talk(self, a, temp):
        who = a.get("who")
        if who not in self.people: return
        self.ensure(who)
        p = self.people[who]
        lines = textwrap.wrap(str(a.get("text", "")), 13)[:3] or ["..."]
        t = Paragraph(*lines, font=F, weight=BOLD, color="#0f172a", line_spacing=0.8, alignment="center").scale(0.32)
        bb = RoundedRectangle(corner_radius=0.2, width=t.width + 0.4, height=t.height + 0.3, fill_color=WHITE, fill_opacity=1, stroke_width=0)
        tail = Polygon([-0.1, 0, 0], [0.2, 0, 0], [-0.25, -0.35, 0], fill_color=WHITE, fill_opacity=1, stroke_width=0)
        b = VGroup(bb, t.move_to(bb), tail.next_to(bb, DOWN, 0).shift(LEFT * 0.3)).move_to(p.head.get_center() + UP * 1.2 + RIGHT * 0.5).set_z_index(10)
        if b.get_right()[0] > 4.3: b.shift(LEFT * (b.get_right()[0] - 4.3))
        if b.get_top()[1] > 3.95: b.shift(DOWN * (b.get_top()[1] - 3.95))
        self.play(p.raise_arm(1.9 if who == self.ids[0] else 1.2), GrowFromPoint(b, p.head.get_center()), run_time=0.45)
        self.play(p.raise_arm(0), run_time=0.3)
        temp.append(b)

    def act_walk(self, a, temp):
        to = a.get("to")
        w = self.people[self.ids[1]]
        self.ensure(self.ids[1])
        x = NEAR["left"] if to == self.ids[0] else NEAR["right"] if to == self.ids[2] else NEAR["mid"]
        self.walk(w, x)

    def drop_spot(self, target, item):
        if target == self.ids[0]: return np.array([-1.7, 1.25 + item.height / 2, 0])
        if item.kind == "paper": return np.array([2.1, GROUND + 3.15, 0])
        return np.array([2.35, GROUND + 1.6 + item.height / 2, 0])

    def act_carry(self, a, temp):
        to = a.get("to")
        if to not in (self.ids[0], self.ids[2]): to = self.ids[2]
        wid = self.ids[1]; w = self.people[wid]
        self.ensure(wid); self.ensure(to)
        src = self.ids[2] if to == self.ids[0] else self.ids[0]
        item = make_item(a.get("item"), a.get("text"))
        # pick up the item at the other side
        self.walk(w, NEAR["left"] if src == self.ids[0] else NEAR["right"])
        old = self.placed.get(src)
        if old is not None and old.kind != "paper":
            self.play(FadeOut(old), run_time=0.2); self.placed.pop(src, None)
        self.play(w.raise_arm(-1.2), run_time=0.25)
        item.move_to(w.hand_point() + UP * 0.25)
        tag = None
        if item.label:
            tag = pill(item.label, "#fde68a", 0.22).next_to(item, UP, 0.08).set_z_index(7)
        self.play(FadeIn(item, scale=0.5), *([FadeIn(tag)] if tag else []), run_time=0.3)
        item.add_updater(lambda m: m.move_to(w.hand_point() + UP * 0.25))
        if tag: tag.add_updater(lambda m: m.next_to(item, UP, 0.08))
        self.walk(w, NEAR["left"] if to == self.ids[0] else NEAR["right"])
        item.clear_updaters()
        if tag: tag.clear_updaters()
        spot = self.drop_spot(to, item)
        if to == self.ids[2] and item.kind == "paper":   # becomes a ticket on the wall
            tk = VGroup(RoundedRectangle(corner_radius=0.05, width=1.15, height=1.2, fill_color="#fef3c7", fill_opacity=1, stroke_width=0))
            t1 = Text(item.label or "REQUEST", font=M, weight=BOLD, color="#0f172a").scale(0.2)
            if t1.width > 1.0: t1.scale_to_fit_width(1.0)
            tk.add(t1.move_to(tk[0].get_top() + DOWN * 0.22))
            sub = str(a.get("note", ""))[:12]
            if sub:
                t2 = Text(sub, font=F, weight=BOLD, color="#0f172a").scale(0.22)
                if t2.width > 1.0: t2.scale_to_fit_width(1.0)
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
            self.play(Flash(item.get_center(), color=GOLD, line_length=0.25), run_time=0.4)
            self.placed[to] = grp

    def act_work(self, a, temp):
        who = a.get("who") if a.get("who") in self.people else self.ids[2]
        self.ensure(who)
        p = self.people[who]
        gear = VGroup(Circle(radius=0.22, stroke_color=GOLD, stroke_width=6),
                      *[Line([0, 0.22, 0], [0, 0.34, 0], stroke_color=GOLD, stroke_width=8).rotate(k * PI / 4, about_point=ORIGIN) for k in range(8)])
        gear.move_to(p.head.get_center() + UP * 0.75 + RIGHT * 0.55).set_z_index(8)
        self.play(FadeIn(gear, scale=0.5), p.raise_arm(0.9), run_time=0.35)
        for _ in range(3):
            self.play(Rotate(gear, PI / 2), p.arm.animate.shift(UP * 0.1), rate_func=there_and_back, run_time=0.3)
        res = str(a.get("result", "DONE ✓"))[:14]
        r = pill(res, GREEN, 0.24)
        tk = self.placed.get(who)
        if tk is not None and getattr(tk, "kind", "") == "paper":
            r.move_to(tk.get_bottom() + UP * 0.25)
        else:
            r.move_to(p.head.get_center() + UP * 0.75)
        r.set_z_index(9)
        self.play(FadeOut(gear), p.raise_arm(0), FadeIn(r, scale=1.6), Flash(r.get_center(), color=GREEN, line_length=0.25), run_time=0.5)
        if tk is not None: tk.add(r)
        else: temp.append(r)

    def act_flow(self, a, temp):
        if self.flow is not None: return
        roles = [self.chars[i].get("role", i)[:10] for i in self.ids]
        flow = VGroup(*[pill(r, GOLD, 0.28) for r in roles]).arrange(RIGHT, buff=0.85)
        if flow.width > 8.4: flow.scale_to_fit_width(8.4)
        flow.move_to([0, 4.45, 0])
        arrows = VGroup(*[DashedLine(flow[i].get_right(), flow[i + 1].get_left(), stroke_color=GOLD, stroke_width=3, dash_length=0.08).add_tip(tip_length=0.15)
                          for i in range(2)])
        self.play(FadeIn(flow[0]), run_time=0.25)
        self.play(Create(arrows[0]), FadeIn(flow[1]), run_time=0.35)
        self.play(Create(arrows[1]), FadeIn(flow[2]), run_time=0.35)
        self.flow = VGroup(flow, arrows)

    def act_flow_back(self, a, temp):
        if self.flow is None: self.act_flow({}, temp)
        f = self.flow[0]
        back = DashedLine(f[2].get_bottom() + DOWN * 0.12, f[0].get_bottom() + DOWN * 0.12, stroke_color="#34d399", stroke_width=3,
                          dash_length=0.08).add_tip(tip_length=0.15)
        lab = Text(str(a.get("label", "RESPONSE"))[:14] if isinstance(a, dict) else "RESPONSE", font=F, weight=BOLD, color="#34d399").scale(0.22)
        lab.next_to(back, DOWN, 0.06)
        self.play(Create(back), FadeIn(lab), run_time=0.5)
        self.flow.add(back, lab)

    def act_header(self, a, temp):
        self.header(a.get("title", "REQUEST → RESPONSE"), a.get("sub", ""))

    def act_card(self, a, temp):
        c = col(a.get("color"), "#facc15")
        rows = VGroup(*[Text(str(l)[:30], font=M, color=c if i == 0 else "#cbd5e1").scale(0.42) for i, l in enumerate(a.get("lines", [])[:7])])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        self.show_overlay(rows, c)

    def act_map(self, a, temp):
        palette = ["#f4978e", "#f8fafc", GOLD, "#60a5fa", "#34d399", "#a78bfa"]
        tab = VGroup()
        for i, it in enumerate(a.get("rows", [])[:6]):
            left, _, right = str(it).partition("=")
            r = VGroup(Text(left.strip()[:14], font=F, weight=BOLD, color=palette[i % 6]).scale(0.42),
                       Text("=", font=F, color="#64748b").scale(0.42),
                       Text(right.strip()[:16], font=F, weight=BOLD, color=WHITE).scale(0.42))
            tab.add(r)
        tab.arrange(DOWN, buff=0.22)
        for r in tab:
            r[1].set_x(0); r[0].set_x(-0.3 - r[0].width / 2); r[2].set_x(0.3 + r[2].width / 2)
        self.show_overlay(tab, GOLD)

    def act_chips(self, a, temp):
        pal = [GREEN, GOLD, "#3b82f6", "#ef4444"]
        chips = VGroup()
        for i, it in enumerate(a.get("items", [])[:4]):
            name, _, sub = str(it).partition(":")
            b = RoundedRectangle(corner_radius=0.18, width=1.7, height=0.6, fill_color=pal[i % 4], fill_opacity=0.95, stroke_width=0)
            tx = Text(name.strip()[:9], font=M, weight=BOLD, color="#0a1020").scale(0.36)
            if tx.width > 1.55: tx.scale_to_fit_width(1.55)
            chips.add(VGroup(VGroup(b, tx.move_to(b)), Text(sub.strip()[:20], font=F, color=WHITE).scale(0.4)).arrange(RIGHT, buff=0.3))
        chips.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.show_overlay(chips, "#60a5fa")

    def act_cheer(self, a, temp):
        left = getattr(self, "need_until", 0) - self.renderer.time - 1.3   # let a card/chips stay while the voice talks
        if left > 0.05 and self.overlay is not None: self.wait(left)
        self.clear_overlay()
        t = Text(str(a.get("text", "That's it!"))[:22], font=F, weight=BOLD, color=GOLD).scale(0.85)
        if t.width > 7.0: t.scale_to_fit_width(7.0)
        bg = RoundedRectangle(corner_radius=0.25, width=t.width + 0.7, height=t.height + 0.45, fill_color="#0a1020", fill_opacity=0.9,
                              stroke_color=GOLD, stroke_width=2)
        t = VGroup(bg, t.move_to(bg)).move_to([0, 3.3, 0]).set_z_index(20)
        self.play(FadeIn(t, scale=1.4), run_time=0.5)
        self.play(*[self.people[i].raise_arm(1.6) for i in self.shown], run_time=0.5)
        temp.append(t)

    # ---------- the video ----------
    def construct(self):
        S = SPEC
        self.bg()
        badge = pill("LEARN & IMPLEMENT  ·  " + S.get("channel", "@learnbySaurabhSrivastava"), "#60a5fa", 0.24).move_to([0, 7.15, 0]).set_z_index(30)
        self.add(badge)
        self.header("HOW DOES IT WORK?", f"{S.get('place', 'A story')}, step by step", first=True)

        # the set: left table + chair, right booth
        floor = Line([-4.3, GROUND, 0], [4.3, GROUND, 0], stroke_color=GOLD, stroke_width=2, stroke_opacity=0.6)
        arch = VGroup(Line([-4.0, GROUND, 0], [-4.0, 2.2, 0]), Arc(radius=1.5, start_angle=0, angle=PI).move_to([-2.5, 2.95, 0]),
                      Line([-1.0, GROUND, 0], [-1.0, 2.2, 0])).set_stroke(GOLD, 1.5, 0.35)
        lamp = VGroup(Line([-2.2, 4.0, 0], [-2.2, 3.4, 0], stroke_color=GOLD, stroke_width=1.5, stroke_opacity=0.5),
                      Triangle(stroke_color=GOLD, stroke_width=1.5, fill_opacity=0).scale(0.25).move_to([-2.2, 3.3, 0]).set_stroke(opacity=0.6))
        chair = VGroup(RoundedRectangle(corner_radius=0.15, width=0.45, height=1.6, fill_color="#9f1239", fill_opacity=1, stroke_width=0).move_to([-3.6, 1.6, 0]),
                       Rectangle(width=1.1, height=0.18, fill_color="#9f1239", fill_opacity=1, stroke_width=0).move_to([-3.15, 0.85, 0]),
                       Line([-3.65, 0.8, 0], [-3.8, GROUND, 0], stroke_color=WHITE, stroke_width=4),
                       Line([-2.7, 0.8, 0], [-2.55, GROUND, 0], stroke_color=WHITE, stroke_width=4))
        table = VGroup(Rectangle(width=1.6, height=0.12, fill_color="#e2e8f0", fill_opacity=1, stroke_width=0).move_to([-1.7, 1.15, 0]),
                       Line([-2.3, 1.1, 0], [-2.4, GROUND, 0], stroke_color=WHITE, stroke_width=4),
                       Line([-1.1, 1.1, 0], [-1.0, GROUND, 0], stroke_color=WHITE, stroke_width=4))
        booth = RoundedRectangle(corner_radius=0.25, width=2.7, height=4.5, fill_color="#1e293b", fill_opacity=0.9, stroke_color=GOLD, stroke_width=2).move_to([2.95, GROUND + 2.25, 0])
        btitle = Text(str(S.get("booth", "OFFICE"))[:12].upper(), font=F, weight=BOLD, color=GOLD).scale(0.3)
        if btitle.width > 2.4: btitle.scale_to_fit_width(2.4)
        btitle.move_to([2.95, GROUND + 4.2, 0])
        shelf = Line([1.9, GROUND + 3.85, 0], [4.0, GROUND + 3.85, 0], stroke_color="#94a3b8", stroke_width=4)
        counter = Rectangle(width=2.9, height=0.18, fill_color="#cbd5e1", fill_opacity=1, stroke_width=0).move_to([2.95, GROUND + 1.45, 0]).set_z_index(2)
        table.set_z_index(2)

        # 3 characters: left (seated), middle (walks), right (in the booth)
        self.chars = {c["id"]: c for c in S["characters"][:3]}
        self.ids = [c["id"] for c in S["characters"][:3]]
        self.people, self.labels, self.shown, self.placed = {}, {}, set(), {}
        self.flow = None; self.overlay = None
        for k, cid in enumerate(self.ids):
            look = self.chars[cid].get("look", "casual")
            if k == 0:
                p = Person(look, seated=True).scale(0.95); p.move_to([X_LEFT, 0, 0]).set_y(GROUND, direction=DOWN)
            elif k == 1:
                p = Person(look).scale(0.95); p.move_to([X_MID, 0, 0]).align_to(Dot([0, GROUND, 0]), DOWN)
            else:
                p = Person(look).scale(0.92); p.move_to([X_RIGHT, 0, 0]).align_to(Dot([0, GROUND + 0.2, 0]), DOWN)
            p.set_z_index(1); p.cid = cid
            self.people[cid] = p
            self.labels[cid] = pill(str(self.chars[cid].get("role", cid))[:12].upper()).move_to([p.torso.get_x() if k else X_LEFT, GROUND - 0.5, 0]).set_z_index(3)

        # intro: hook word + the set
        self.say("intro", S.get("intro_say", S["title"]))
        hook = Text(str(S.get("hook_word", "TECH"))[:16], font=F, weight=BOLD, color=GOLD)
        hook.scale_to_fit_width(min(7.6, hook.width * 1.6))
        if hook.height > 1.3: hook.scale_to_fit_height(1.3)
        hsub = Text(str(S.get("hook_sub", "explained simply"))[:30], font=F, color=WHITE).scale(0.55).next_to(hook, DOWN, 0.3)
        hk = VGroup(hook, hsub).move_to([0, 1.6, 0]).set_z_index(25)
        hbg = RoundedRectangle(corner_radius=0.3, width=hk.width + 0.8, height=hk.height + 0.6, fill_color="#0a1020", fill_opacity=0.85, stroke_width=0).move_to(hk).set_z_index(24)
        self.play(FadeIn(hbg), FadeIn(hook, scale=3), run_time=0.5)
        self.play(Write(hsub), Create(floor), FadeIn(arch), FadeIn(lamp), run_time=0.7)
        self.play(FadeIn(chair), FadeIn(table), FadeIn(VGroup(booth, btitle, shelf), shift=UP * 0.3), FadeIn(counter), run_time=0.7)
        self.sync()
        self.play(FadeOut(hbg), FadeOut(hk, scale=0.6), run_time=0.4)

        handlers = {"talk": self.act_talk, "walk": self.act_walk, "carry": self.act_carry, "work": self.act_work,
                    "flow": self.act_flow, "flow_back": self.act_flow_back, "header": self.act_header, "card": self.act_card,
                    "map": self.act_map, "chips": self.act_chips, "cheer": self.act_cheer}
        steps = S["steps"]
        for i, st in enumerate(steps):
            self.say(f"s{i}", st.get("say", ""))
            temp = []
            for act in st.get("do", [])[:5]:
                try:
                    if not isinstance(act, dict) or not act: continue
                    name, val = next(iter(act.items()))
                    if name == "enter":
                        for cid in (val if isinstance(val, list) else [val]): self.ensure(cid)
                    elif name in handlers:
                        if name == "map" and isinstance(val, list): val = {"rows": val}
                        if name == "chips" and isinstance(val, list): val = {"items": val}
                        handlers[name](val if isinstance(val, dict) else {}, temp)
                except Exception as e:
                    print("skipped action", act, e)
            self.sync()
            if temp and i < len(steps) - 1:
                self.play(*[FadeOut(t) for t in temp], run_time=0.3)
            elif i < len(steps) - 1 and self.overlay is not None and not any(
                    k in ("map", "chips", "card") for a in steps[i + 1].get("do", []) if isinstance(a, dict) for k in a):
                self.clear_overlay()
        for cid in self.ids: self.ensure(cid)
        self.say("outro", "Subscribe for more!")
        self.subscribe_card()
        self.sync()
        self.wait(0.8)

    def subscribe_card(self):
        fade = Rectangle(width=9, height=9.5, stroke_width=0, fill_color="#0a1020", fill_opacity=0.88).move_to([0, 2.4, 0]).set_z_index(25)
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
        hand = Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).scale(0.22).rotate(PI / 6).set_z_index(27)
        hand.move_to(button.get_center() + DOWN * 1.2 + RIGHT * 1.2)
        self.play(FadeIn(hand), hand.animate.move_to(button.get_center() + DOWN * 0.15 + RIGHT * 0.3), run_time=0.6)
        done = VGroup(RoundedRectangle(corner_radius=0.35, width=4.2, height=1.0, fill_color="#475569", fill_opacity=1, stroke_width=0),
                      Text("SUBSCRIBED", font=F, weight=BOLD, color=WHITE).scale(0.6)).move_to(button).set_z_index(26)
        done[1].move_to(done[0])
        self.play(button.animate.scale(0.92), rate_func=there_and_back, run_time=0.25)
        self.play(Transform(button, done), Flash(button.get_center(), color="#ef4444", line_length=0.4, num_lines=14), run_time=0.4)
        self.play(FadeIn(bell), Wiggle(bell, rotation_angle=0.25 * PI), FadeOut(hand), run_time=0.8)
