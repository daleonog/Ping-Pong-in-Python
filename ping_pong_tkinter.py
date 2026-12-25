import tkinter as tk, random, math, winsound

W, H, PW, PH, BS, PS, B_SPD, WIN = 1000, 700, 15, 100, 20, 20, 8, 5
BG, PC, BC, TC, GC, LC = "#0f0f23", "#64c8ff", "#ff6496", "#c8c8ff", "#9696ff", "#282850"

def beep(f, d):
    try: winsound.Beep(f, d)
    except: pass

class Particle:
    def __init__(self, cv, x, y, c, life=20, sz=5, g=0.3):
        self.cv, self.x, self.y, self.l, self.ml, self.sz, self.g = cv, x, y, life, life, sz, g
        a, s = random.uniform(0, 6.28), random.uniform(2, 5) if g else 0
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s
        self.id = cv.create_oval(x, y, x + sz, y + sz, fill=c, outline="")
    def update(self):
        self.x += self.vx; self.y += self.vy; self.vy += self.g; self.l -= 1
        if self.l > 0:
            s = max(1, int(self.sz * self.l / self.ml)); o = (self.sz - s) // 2
            self.cv.coords(self.id, self.x + o, self.y + o, self.x + o + s, self.y + o + s)
            return True
        self.cv.delete(self.id); return False

class Paddle:
    def __init__(self, cv, x, y, c):
        self.cv, self.x, self.y, self.h, self.spd, self.gid = cv, x, y, PH, PS, None
        self.id = cv.create_rectangle(x, y, x + PW, y + self.h, fill=c, outline="white", width=2)
    def move(self, dy):
        self.y = max(0, min(H - self.h, self.y + dy))
        self.cv.coords(self.id, self.x, self.y, self.x + PW, self.y + self.h)
    def buff(self, h=PH, spd=PS):
        self.h, self.spd = h, spd; self.move(0)
    def glow(self):
        if self.gid: self.cv.delete(self.gid)
        self.gid = self.cv.create_rectangle(self.x - 3, self.y - 3, self.x + PW + 3, self.y + self.h + 3, outline=GC, width=3)
        self.cv.after(100, lambda: self.cv.delete(self.gid) if self.gid else None)

class Ball:
    def __init__(self, cv):
        self.cv = cv; self.reset()
        self.id = cv.create_oval(0, 0, BS, BS, fill=BC, outline="white", width=2)
    def reset(self):
        self.x, self.y, self.hit = W // 2, H // 2, None
        a = random.uniform(-0.78, 0.78) + (math.pi if random.random() > 0.5 else 0)
        self.vx, self.vy = math.cos(a) * B_SPD, math.sin(a) * B_SPD
    def update(self):
        self.x += self.vx; self.y += self.vy
        if self.y <= 0 or self.y >= H - BS:
            self.vy *= -1; self.y = max(0, min(H - BS, self.y)); beep(300, 20)
        self.cv.coords(self.id, self.x, self.y, self.x + BS, self.y + BS)

class Game:
    def __init__(self, root):
        self.root = root; root.title("✨ Neon Ping Pong ✨"); root.configure(bg=BG)
        self.cv = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0); self.cv.pack()
        for i in range(0, H, 30): self.cv.create_rectangle(W // 2 - 3, i, W // 2 + 3, i + 20, fill=LC, outline="")
        self.p1, self.p2, self.ball = Paddle(self.cv, 30, H // 2 - PH // 2, PC), Paddle(self.cv, W - 30 - PW, H // 2 - PH // 2, PC), Ball(self.cv)
        self.s1 = self.s2 = self.tick = 0; self.pts, self.keys, self.codes, self.pu, self.mode, self.state = [], set(), set(), None, "ai", "menu"
        self.t1 = self.cv.create_text(W // 4, 50, text="0", fill=TC, font=("Arial", 48, "bold"))
        self.t2 = self.cv.create_text(3 * W // 4, 50, text="0", fill=TC, font=("Arial", 48, "bold"))
        self.ml = self.cv.create_text(W // 2, 20, text="", fill="#646496", font=("Arial", 12, "bold"))
        self.pt = self.cv.create_text(W // 2, H // 2, text="PAUSED", fill=GC, font=("Arial", 48, "bold"), state="hidden")
        self.mf = tk.Frame(self.cv, bg=BG)
        tk.Label(self.mf, text="NEON PING PONG", fg=TC, bg=BG, font=("Arial", 48, "bold")).pack(pady=30)
        tk.Label(self.mf, text="[1] 1P vs AI Bot\n[2] 2P (W/S & ↑/↓)\n[3] Solo (Both on W/S)\nPause: P / Esc", fg=TC, bg=BG, font=("Arial", 18)).pack()
        self.mw = self.cv.create_window(W // 2, H // 2, window=self.mf); self.gf = self.gw = None
        root.bind("<KeyPress>", self.kp); root.bind("<KeyRelease>", self.kr); self.loop()

    def start(self, m):
        self.mode = m; self.cv.itemconfig(self.ml, text={"ai": "1P vs AI", "2p": "2 PLAYERS", "solo": "SOLO BOTH"}[m])
        self.cv.itemconfig(self.mw, state="hidden"); self.reset()

    def kp(self, e):
        self.keys.add(e.keysym); self.codes.add(e.keycode)
        if self.state == "menu" and e.keysym in ("1", "2", "3"): self.start({"1": "ai", "2": "2p", "3": "solo"}[e.keysym])
        elif self.state == "over" and e.keysym == "space": self.reset()
        elif self.state in ("play", "pause") and (e.keycode == 80 or e.keysym == "Escape"):
            self.state = "pause" if self.state == "play" else "play"
            self.cv.itemconfig(self.pt, state="normal" if self.state == "pause" else "hidden")

    def kr(self, e): self.keys.discard(e.keysym); self.codes.discard(e.keycode)
    def burst(self, x, y): self.pts.extend(Particle(self.cv, x, y, random.choice(["#ff96c8", "#96c8ff", "#c896ff"])) for _ in range(10))

    def reset(self):
        self.s1 = self.s2 = self.tick = 0; self.cv.itemconfig(self.t1, text="0"); self.cv.itemconfig(self.t2, text="0")
        self.ball.reset(); self.p1.buff(); self.p2.buff(); self.p1.move(H // 2 - PH // 2 - self.p1.y); self.p2.move(H // 2 - PH // 2 - self.p2.y)
        if self.pu: self.cv.delete(self.pu[0]); self.cv.delete(self.pu[1]); self.pu = None
        for p in self.pts: self.cv.delete(p.id)
        self.pts, self.state = [], "play"
        if self.gw: self.cv.delete(self.gw); self.gf.destroy(); self.gw = self.gf = None

    def loop(self):
        if self.state == "play":
            self.tick += 1
            if self.tick % 600 == 0 and not self.pu:
                x, y, k = W // 2 - 15, random.randint(100, H - 130), random.choice(["B", "F"])
                self.pu = (self.cv.create_oval(x, y, x + 30, y + 30, fill="#ffd700" if k == "B" else "#b464ff", outline="white", width=2), self.cv.create_text(x + 15, y + 15, text=k, fill=BG, font=("Arial", 12, "bold")), x, y, k)
            u1 = 87 in self.codes or "w" in self.keys or "Cyrillic_tse" in self.keys
            d1 = 83 in self.codes or "s" in self.keys or "Cyrillic_yeru" in self.keys
            if u1: self.p1.move(-self.p1.spd)
            if d1: self.p1.move(self.p1.spd)
            if self.mode == "2p":
                if "Up" in self.keys: self.p2.move(-self.p2.spd)
                if "Down" in self.keys: self.p2.move(self.p2.spd)
            elif self.mode == "solo":
                if u1: self.p2.move(-self.p2.spd)
                if d1: self.p2.move(self.p2.spd)
            else:
                c, ty = self.p2.y + self.p2.h // 2, self.ball.y + BS // 2
                if abs(c - ty) > 12: self.p2.move(min(13, self.p2.spd) if c < ty else -min(13, self.p2.spd))
            if self.tick % 2 == 0: self.pts.append(Particle(self.cv, self.ball.x + 3, self.ball.y + 3, BC, 10, BS - 6, 0))
            self.ball.update(); cy = self.ball.y + BS // 2
            if self.ball.x <= self.p1.x + PW and self.ball.x + BS >= self.p1.x and self.p1.y <= cy <= self.p1.y + self.p1.h and self.ball.vx < 0:
                self.ball.vx = min(22, abs(self.ball.vx) * 1.1); self.ball.x = self.p1.x + PW; self.ball.vy = ((cy - self.p1.y) / self.p1.h - 0.5) * 15
                self.ball.hit = self.p1; self.p1.glow(); self.burst(self.ball.x + BS // 2, cy); beep(500, 25)
            if self.ball.x + BS >= self.p2.x and self.ball.x <= self.p2.x + PW and self.p2.y <= cy <= self.p2.y + self.p2.h and self.ball.vx > 0:
                self.ball.vx = -min(22, abs(self.ball.vx) * 1.1); self.ball.x = self.p2.x - BS; self.ball.vy = ((cy - self.p2.y) / self.p2.h - 0.5) * 15
                self.ball.hit = self.p2; self.p2.glow(); self.burst(self.ball.x + BS // 2, cy); beep(500, 25)
            if self.pu and self.ball.x + BS >= self.pu[2] and self.ball.x <= self.pu[2] + 30 and self.ball.y + BS >= self.pu[3] and self.ball.y <= self.pu[3] + 30:
                t = self.ball.hit or self.p1; t.buff(160 if self.pu[4] == "B" else t.h, 32 if self.pu[4] == "F" else t.spd)
                self.root.after(6000, t.buff); self.cv.delete(self.pu[0]); self.cv.delete(self.pu[1]); self.pu = None; beep(800, 40)
            if self.ball.x < 0 or self.ball.x > W:
                if self.ball.x < 0: self.s2 += 1; self.cv.itemconfig(self.t2, text=str(self.s2))
                else: self.s1 += 1; self.cv.itemconfig(self.t1, text=str(self.s1))
                beep(200, 80); self.ball.reset(); self.burst(W // 2, H // 2)
            if self.s1 >= WIN or self.s2 >= WIN:
                self.state = "over"; w = "Player 1" if self.s1 >= WIN else ("AI Bot" if self.mode == "ai" else "Player 2")
                self.gf = tk.Frame(self.cv, bg=BG); tk.Label(self.gf, text=f"{w} wins!", fg=PC if self.s1 >= WIN else BC, bg=BG, font=("Arial", 48, "bold")).pack(pady=30)
                tk.Label(self.gf, text="Press SPACE for new game", fg=TC, bg=BG, font=("Arial", 24)).pack(); self.gw = self.cv.create_window(W // 2, H // 2, window=self.gf)
            self.pts = [p for p in self.pts if p.update()]
        self.root.after(16, self.loop)

if __name__ == "__main__":
    r = tk.Tk(); r.resizable(False, False); Game(r); r.mainloop()
