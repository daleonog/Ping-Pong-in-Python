import tkinter as tk, random, math, threading
try:
    import winsound
except ImportError:
    winsound = None

W, H, PW, PH, BS, PS, BS_I = 1000, 700, 15, 100, 20, 20, 8
BUFF_TICKS = 375
TH = [("NEON","#0f0f23","#64c8ff","#ff6496","#c8c8ff","#9696ff","#282850"),("CYBER","#140a1e","#ffd700","#b464ff","#ffe680","#e0aaff","#32194b"),("MATRIX","#051405","#00ff41","#39ff14","#80ff80","#008f11","#0a320a")]

def beep(f, d):
  
    if winsound:
        threading.Thread(target=winsound.Beep, args=(f, d), daemon=True).start()

class Part:
    def __init__(self, cv, x, y, c, l=20, sz=5, g=0.3):
        self.cv, self.x, self.y, self.l, self.ml, self.sz, self.g = cv, x, y, l, l, sz, g
        a, s = random.uniform(0, 6.28), random.uniform(2, 5) if g else 0
        self.vx, self.vy, self.id = math.cos(a)*s, math.sin(a)*s, cv.create_oval(x, y, x+sz, y+sz, fill=c, outline="")

    def upd(self):
        self.x += self.vx; self.y += self.vy; self.vy += self.g; self.l -= 1
        if self.l > 0:
            s = max(1, int(self.sz * self.l / self.ml)); o = (self.sz - s) // 2
            self.cv.coords(self.id, self.x+o, self.y+o, self.x+o+s, self.y+o+s)
            return True
        self.cv.delete(self.id)
        return False

class Pad:
    def __init__(self, cv, x, y, c):
        self.cv, self.x, self.y, self.h, self.spd, self.left = cv, x, y, PH, PS, 0
        self.id = cv.create_rectangle(x, y, x+PW, y+PH, fill=c, outline="white", width=2)

    def move(self, dy):
        self.y = max(0, min(H-self.h, self.y+dy))
        self.cv.coords(self.id, self.x, self.y, self.x+PW, self.y+self.h)

    def buff(self, h=PH, spd=PS, ticks=0):
        self.h, self.spd, self.left = h, spd, ticks
        self.move(0)

    def tick(self):
        if self.left:
            self.left -= 1
            if not self.left: self.buff()

    def glow(self, gc):
        gid = self.cv.create_rectangle(self.x-3, self.y-3, self.x+PW+3, self.y+self.h+3, outline=gc, width=3)
        self.cv.after(100, self.cv.delete, gid)

class Game:
    def __init__(self, r):
        self.r = r; r.resizable(False, False); r.title("✨ Neon Ping Pong ✨"); r.geometry(f"{W}x{H}")
        self.ti = self.mi = self.wi = self.s1 = self.s2 = self.tk = self.cmb = self.shk = self.err = 0; self.di = 1
        self.th = TH[0]
        self.cv = tk.Canvas(r, width=W, height=H, bg=self.th[1], highlightthickness=0)
        self.cv.place(x=0, y=0)
        self.ln = [self.cv.create_rectangle(W//2-3, i, W//2+3, i+20, fill=self.th[6], outline="") for i in range(0, H, 30)]
        self.p1, self.p2 = Pad(self.cv, 30, H//2-PH//2, self.th[2]), Pad(self.cv, W-30-PW, H//2-PH//2, self.th[2])
        self.bid = self.cv.create_oval(0, 0, BS, BS, fill=self.th[3], outline="white", width=2); self.rst_b()
        self.pts, self.keys, self.codes, self.pu, self.st = [], set(), set(), None, "menu"
        self.t1 = self.cv.create_text(W//4, 50, text="0", fill=self.th[4], font=("Arial", 48, "bold"))
        self.t2 = self.cv.create_text(3*W//4, 50, text="0", fill=self.th[4], font=("Arial", 48, "bold"))
        self.ct = self.cv.create_text(W//2, 55, text="", fill=self.th[5], font=("Arial", 16, "bold"))
        self.pt = self.cv.create_text(W//2, H//2, text="PAUSED\n[M] Menu", fill=self.th[5], font=("Arial", 40, "bold"), justify="center", state="hidden")
        self.mf = tk.Frame(self.cv, bg=self.th[1]); self.gf = self.gw = None
        self.mt1 = tk.Label(self.mf, text="NEON PING PONG", font=("Arial", 44, "bold")); self.mt1.pack(pady=20)
        self.mt2 = tk.Label(self.mf, font=("Arial", 18), justify="left"); self.mt2.pack(pady=10)
        self.mw = self.cv.create_window(W//2, H//2, window=self.mf); self.upd_m()
        r.bind("<KeyPress>", self.kp); r.bind("<KeyRelease>", self.kr); self.loop()

    def rst_b(self):
        self.bx, self.by, self.hit = W//2, H//2, None
        self.new_err()
        a = random.uniform(-0.78, 0.78) + (math.pi if random.random() > 0.5 else 0)
        self.vx, self.vy = math.cos(a)*BS_I, math.sin(a)*BS_I

    def new_err(self):
        e = [75, 35, 0][self.di]
        self.err = random.uniform(-70, 70) if self.di == 1 else random.choice([-e, e])

    def upd_m(self):
        self.th = TH[self.ti]; bg, pc, bc, tc, gc, lc = self.th[1:]
        self.cv.config(bg=bg); self.mf.config(bg=bg); self.mt1.config(fg=tc, bg=bg); self.mt2.config(fg=tc, bg=bg)
        for l in self.ln: self.cv.itemconfig(l, fill=lc)
        for i, c in [(self.p1.id, pc), (self.p2.id, pc), (self.bid, bc), (self.t1, tc), (self.t2, tc), (self.ct, gc), (self.pt, gc)]:
            self.cv.itemconfig(i, fill=c)
        self.mt2.config(text=f"[1] Mode: {['AI','2P','SOLO'][self.mi]}\n[2] AI Diff: {['EASY','NORMAL','IMPOSSIBLE'][self.di]}\n[3] Theme: {self.th[0]}\n[4] Win Score: {['5','10','INF'][self.wi]}\n\n[5 / SPACE] START  |  [P] PAUSE  |  [M] MENU")

    def kp(self, e):
        self.keys.add(e.keysym); self.codes.add(e.keycode)
        k = e.keysym.lower()
        if self.st == "menu":
            if k in ("1", "2", "3", "4"):
                if k == "1": self.mi = (self.mi+1) % 3
                elif k == "2": self.di = (self.di+1) % 3
                elif k == "3": self.ti = (self.ti+1) % 3
                else: self.wi = (self.wi+1) % 3
                self.upd_m()
            elif k in ("5", "space"):
                self.cv.itemconfig(self.mw, state="hidden"); self.rst("play")
        elif self.st == "over" and k == "space":
            self.rst("play")
        elif self.st in ("play", "pause") and (e.keycode == 80 or k in ("p", "escape")):
            self.st = "pause" if self.st == "play" else "play"
            self.cv.itemconfig(self.pt, state="normal" if self.st == "pause" else "hidden")
            self.cv.tag_raise(self.pt)
        elif e.keycode == 77 or k in ("m", "cyrillic_softsign"):
            self.cv.itemconfig(self.mw, state="normal"); self.rst("menu")

    def kr(self, e):
        self.keys.discard(e.keysym); self.codes.discard(e.keycode)

    def rst(self, nxt):
        self.s1 = self.s2 = self.tk = self.cmb = self.shk = 0
        self.cv.place(x=0, y=0)
        for t, v in [(self.t1, "0"), (self.t2, "0"), (self.ct, "")]: self.cv.itemconfig(t, text=v)
        self.cv.itemconfig(self.pt, state="hidden")
        self.rst_b()
        for p in (self.p1, self.p2):
            p.buff(); p.move(H//2-PH//2-p.y)
        self.del_pu()
        for p in self.pts: self.cv.delete(p.id)
        self.pts, self.st = [], nxt
        if self.gw:
            self.cv.delete(self.gw); self.gf.destroy(); self.gw = self.gf = None

    def del_pu(self):
        if self.pu:
            self.cv.delete(self.pu[0]); self.cv.delete(self.pu[1]); self.pu = None

    def burst(self, x, y):
        self.pts.extend(Part(self.cv, x, y, random.choice(self.th[2:6])) for _ in range(12))

    def move_pads(self, mode):
        u1 = 87 in self.codes or bool(self.keys & {"w", "W", "Cyrillic_tse"})
        d1 = 83 in self.codes or bool(self.keys & {"s", "S", "Cyrillic_yeru"})
        self.p1.move((d1-u1) * self.p1.spd)
        if mode == "2P":
            self.p2.move((("Down" in self.keys) - ("Up" in self.keys)) * self.p2.spd)
        elif mode == "SOLO":
            self.p2.move((d1-u1) * self.p2.spd)
        elif self.vx > 0 and self.bx > [480, 350, 0][self.di]:
            diff = self.by+BS//2+self.err - (self.p2.y+self.p2.h//2)
            ais = [7, 11, 24][self.di]
            if abs(diff) > 10: self.p2.move(max(-ais, min(ais, diff)))

    def step(self):
        self.tk += 1
        mode = ["AI", "2P", "SOLO"][self.mi]; ws = [5, 10, 999][self.wi]
        self.p1.tick(); self.p2.tick()
        if self.tk % 550 == 0 and not self.pu:
            x, y, k = W//2-15, random.randint(100, H-130), random.choice("BF")
            self.pu = (self.cv.create_oval(x, y, x+30, y+30, fill="#ffd700" if k == "B" else "#b464ff", outline="white", width=2),
                       self.cv.create_text(x+15, y+15, text=k, fill=self.th[1], font=("Arial", 12, "bold")), x, y, k)
        self.move_pads(mode)
        if self.tk % 2 == 0: self.pts.append(Part(self.cv, self.bx+3, self.by+3, self.th[3], 10, BS-6, 0))
        self.bx += self.vx; self.by += self.vy
        if self.by <= 0 or self.by >= H-BS:
            self.vy *= -1; self.by = max(0, min(H-BS, self.by)); beep(300, 40)
        cy = self.by+BS//2
        for p, going, nx in [(self.p1, self.vx < 0, self.p1.x+PW), (self.p2, self.vx > 0, self.p2.x-BS)]:
            touch = self.bx <= p.x+PW and self.bx+BS >= p.x
            if going and touch and self.by+BS >= p.y and self.by <= p.y+p.h:
                self.vx = min(24, abs(self.vx)*1.1) * (1 if p == self.p1 else -1)
                self.vy = max(-0.5, min(0.5, (cy-p.y)/p.h-0.5)) * 15
                self.bx, self.hit = nx, p
                if p == self.p1: self.new_err()
                self.cmb += 1; self.shk = min(10, self.cmb)
                p.glow(self.th[5]); self.burst(self.bx+BS//2, cy); beep(450+min(self.cmb, 30)*30, 40)
                self.cv.itemconfig(self.ct, text=f"COMBO x{self.cmb}" if self.cmb > 1 else "")
        self.cv.coords(self.bid, self.bx, self.by, self.bx+BS, self.by+BS)
        if self.pu and self.bx+BS >= self.pu[2] and self.bx <= self.pu[2]+30 and self.by+BS >= self.pu[3] and self.by <= self.pu[3]+30:
            t = self.hit or self.p1
            if self.pu[4] == "B": t.buff(160, t.spd, BUFF_TICKS)
            else: t.buff(t.h, 32, BUFF_TICKS)
            self.del_pu(); beep(800, 60)
        if self.bx < -BS or self.bx > W:
            if self.bx < 0: self.s2 += 1; self.cv.itemconfig(self.t2, text=str(self.s2))
            else: self.s1 += 1; self.cv.itemconfig(self.t1, text=str(self.s1))
            self.cmb = 0; self.shk = 12; self.cv.itemconfig(self.ct, text="")
            beep(200, 100); self.rst_b(); self.burst(W//2, H//2)
        if self.s1 >= ws or self.s2 >= ws:
            self.game_over("Player 1" if self.s1 >= ws else ("AI Bot" if mode == "AI" else "Player 2"))

    def game_over(self, w):
        self.st = "over"
        self.gf = tk.Frame(self.cv, bg=self.th[1])
        tk.Label(self.gf, text=f"{w} wins!", fg=self.th[2] if self.s1 > self.s2 else self.th[3], bg=self.th[1], font=("Arial", 48, "bold")).pack(pady=30)
        tk.Label(self.gf, text="SPACE: New Game  |  M: Menu", fg=self.th[4], bg=self.th[1], font=("Arial", 22)).pack()
        self.gw = self.cv.create_window(W//2, H//2, window=self.gf)

    def loop(self):
        if self.st == "play":
            self.step()
        if self.st != "pause":
            if self.shk > 0:
                self.shk -= 1
                self.cv.place(x=random.randint(-6, 6) if self.shk else 0, y=random.randint(-6, 6) if self.shk else 0)
            self.pts = [p for p in self.pts if p.upd()]
        self.r.after(16, self.loop)

if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()
