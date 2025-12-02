import tkinter as tk
import random
import math
import time

WIDTH, HEIGHT = 700, 700
FPS_DELAY = 16 
INITIAL_LIVES = 3

BG = "#FFF0F6"
PADDLE_COLOR = "#FF66AA"
HEART_FILL = "#FF3B8A"
GLOW_COLOR = "#FFB3DB"
BRICK_COLORS = ["#FFD0E6", "#FFB3DB", "#FF8FCF"]
PARTICLE_COLOR = "#FF66B3"
POWER_COLORS = {"grow": "#FFD1EA", "multi": "#FFB3DB", "slow": "#FFE1F5", "life": "#FF9FCF"}

class HeartBall:
    def __init__(self, canvas, x, y, size=20, speed_mul=1.0):
        self.canvas = canvas
        self.size = size
        self.speed_factor = speed_mul

        angle = random.uniform(-0.6, 0.6)
        base_speed = 4.0 * self.speed_factor
        vx = base_speed * math.cos(angle)
        vy = -abs(base_speed * math.sin(angle)) - 2.0
        self.vx = vx
        self.vy = vy

        self.glow_id = canvas.create_oval(
            x - size - 8, y - size - 8, x + size + 8, y + size + 8,
            fill=GLOW_COLOR, outline="", stipple="gray25"
        )

        points = []
        for t in range(0, 360, 8):
            ang = math.radians(t)
            xr = 16 * math.sin(ang) ** 3
            yr = (13 * math.cos(ang) -
                  5 * math.cos(2 * ang) -
                  2 * math.cos(3 * ang) -
                  math.cos(4 * ang))
            points.append(x + xr * size * 0.06)
            points.append(y - yr * size * 0.06)
        self.heart_id = canvas.create_polygon(points, fill=HEART_FILL, outline="white", width=2)

        self.parts = [self.glow_id, self.heart_id]

        self.tail = []

        self.pulse_phase = random.random() * math.pi

    def bbox(self):
        minx, miny = float("inf"), float("inf")
        maxx, maxy = -float("inf"), -float("inf")
        for p in self.parts:
            coords = self.canvas.coords(p)
            if not coords:
                continue
            xs = coords[0::2]
            ys = coords[1::2]
            minx = min(minx, min(xs))
            miny = min(miny, min(ys))
            maxx = max(maxx, max(xs))
            maxy = max(maxy, max(ys))
        if minx == float("inf"):
            return 0, 0, 0, 0
        return minx, miny, maxx, maxy

    def center(self):
        x1, y1, x2, y2 = self.bbox()
        return (x1 + x2) / 2, (y1 + y2) / 2

    def move(self):
        self.pulse_phase += 0.12
        pulse = 1.0 + 0.06 * math.sin(self.pulse_phase)
        cx, cy = self.center()
        gsize = int(self.size * pulse) + 8
        self.canvas.coords(self.glow_id, cx - gsize, cy - gsize, cx + gsize, cy + gsize)

        if random.random() < 0.28:
            tx, ty = self.center()
            tid = self.canvas.create_oval(tx - 4, ty - 4, tx + 4, ty + 4, fill="#ffd6ef", outline="")
            self.tail.append([tid, 20])

        for p in list(self.parts):
            self.canvas.move(p, self.vx, self.vy)
        for t in list(self.tail):
            tid, life = t
            self.canvas.move(tid, self.vx * 0.18, self.vy * 0.18)
            t[1] -= 1
            if t[1] <= 0:
                try:
                    self.canvas.delete(tid)
                except Exception:
                    pass
                try:
                    self.tail.remove(t)
                except ValueError:
                    pass

        x1, y1, x2, y2 = self.bbox()
        if x1 <= 0 and self.vx < 0:
            self.vx = -self.vx
        if x2 >= WIDTH and self.vx > 0:
            self.vx = -self.vx
        if y1 <= 0 and self.vy < 0:
            self.vy = -self.vy

        return x1, y1, x2, y2

    def bounce(self):
        self.vy = -abs(self.vy)

    def multiply_speed(self, m):
        self.vx *= m
        self.vy *= m

    def reset_to(self, cx, cy):
        curx, cury = self.center()
        dx, dy = cx - curx, cy - cury
        for p in self.parts:
            try:
                self.canvas.move(p, dx, dy)
            except Exception:
                pass
        for t in list(self.tail):
            try:
                self.canvas.move(t[0], dx, dy)
            except Exception:
                pass
        angle = random.uniform(-0.6, 0.6)
        base_speed = 4.0 * self.speed_factor if hasattr(self, "speed_factor") else 4.0
        self.vx = base_speed * math.cos(angle)
        self.vy = -abs(base_speed * math.sin(angle)) - 2.0

    def delete_graphics(self):
        for p in list(self.parts):
            try:
                self.canvas.delete(p)
            except Exception:
                pass
        for t in list(self.tail):
            try:
                self.canvas.delete(t[0])
            except Exception:
                pass
        self.parts.clear()
        self.tail.clear()

class Paddle:
    def __init__(self, canvas):
        self.canvas = canvas
        self.width = 140
        self.height = 16
        left = (WIDTH - self.width) / 2
        top = HEIGHT - 80
        self.id = canvas.create_rectangle(left, top, left + self.width, top + self.height, fill=PADDLE_COLOR, outline="")
        self.vx = 0
        self.bind_keys()
        self.grow_until = 0

    def bind_keys(self):
        root = self.canvas.master
        root.bind_all("<Left>", lambda e: self.set_vx(-8))
        root.bind_all("<Right>", lambda e: self.set_vx(8))
        root.bind_all("<KeyRelease-Left>", lambda e: self.set_vx(0))
        root.bind_all("<KeyRelease-Right>", lambda e: self.set_vx(0))

    def set_vx(self, v):
        self.vx = v

    def move(self):
        self.canvas.move(self.id, self.vx, 0)
        x1, y1, x2, y2 = self.canvas.coords(self.id)
        if x1 < 0:
            self.canvas.move(self.id, -x1, 0)
        if x2 > WIDTH:
            self.canvas.move(self.id, WIDTH - x2, 0)

    def center(self):
        x1, y1, x2, y2 = self.canvas.coords(self.id)
        return (x1 + x2) / 2, (y1 + y2) / 2

    def grow(self, duration=8000):
        cx, cy = self.center()
        self.width = min(260, self.width * 1.6)
        self.canvas.coords(self.id, cx - self.width/2, cy - self.height/2, cx + self.width/2, cy + self.height/2)
        self.grow_until = time.time() + duration/1000.0

    def reset_size(self):
        cx, cy = self.center()
        self.width = 140
        self.canvas.coords(self.id, cx - self.width/2, cy - self.height/2, cx + self.width/2, cy + self.height/2)
        self.grow_until = 0

    def update_grow(self):
        if self.grow_until and time.time() >= self.grow_until:
            self.reset_size()

class Brick:
    def __init__(self, canvas, x, y, w=58, h=26, hits=1, moving=False, speed=1.2):
        self.canvas = canvas
        self.hits = hits
        self.w = w
        self.h = h
        self.moving = moving
        self.dir = 1
        self.speed = speed
        self.id = canvas.create_rectangle(x, y, x + w, y + h, fill=random.choice(BRICK_COLORS), outline="white")

    def coords(self):
        return self.canvas.coords(self.id)

    def hit(self):
        self.hits -= 1
        if self.hits <= 0:
            self.explode()
            try:
                self.canvas.delete(self.id)
            except Exception:
                pass
            return True
        else:
            try:
                idx = max(0, self.hits - 1) % len(BRICK_COLORS)
                self.canvas.itemconfig(self.id, fill=BRICK_COLORS[idx])
            except Exception:
                pass
            return False

    def explode(self):
        x1, y1, x2, y2 = self.coords()
        parts = []
        for _ in range(10):
            px = random.uniform(x1, x2)
            py = random.uniform(y1, y2)
            p = self.canvas.create_oval(px, py, px + 6, py + 6, fill=PARTICLE_COLOR, outline="")
            parts.append([p, random.uniform(-3, 3), random.uniform(-6, -1)])
        def anim():
            for part in parts[:]:
                pid, vx, vy = part
                self.canvas.move(pid, vx, vy)
                part[2] = vy + 0.35 
                coords = self.canvas.coords(pid)
                if not coords:
                    continue
                if coords[1] > HEIGHT:
                    try:
                        self.canvas.delete(pid)
                    except Exception:
                        pass
                    try:
                        parts.remove(part)
                    except ValueError:
                        pass
            if parts:
                self.canvas.after(30, anim)
        anim()

    def update_move(self):
        if not self.moving:
            return
        x1, y1, x2, y2 = self.coords()
        if x1 <= 5:
            self.dir = 1
        if x2 >= WIDTH - 5:
            self.dir = -1
        self.canvas.move(self.id, self.dir * self.speed, 0)

class PowerUp:
    def __init__(self, canvas, x, y, ptype):
        self.canvas = canvas
        self.ptype = ptype
        self.id = canvas.create_oval(x - 10, y - 10, x + 10, y + 10, fill=POWER_COLORS.get(ptype, "#fff"), outline="")
        self.vy = 2.5

    def fall(self):
        self.canvas.move(self.id, 0, self.vy)

    def coords(self):
        return self.canvas.coords(self.id)

    def delete(self):
        try:
            self.canvas.delete(self.id)
        except Exception:
            pass

class Game:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG)
        self.canvas.pack()

        self.level = 1
        self.score = 0
        self.lives = INITIAL_LIVES
        self.paused = False
        self.slow_until = 0

        self.hud_score = self.canvas.create_text(80, 18, text=f"Score: {self.score}", fill="#C2185B", font=("Helvetica", 14, "bold"))
        self.hud_lives = self.canvas.create_text(300, 18, text=f"Lives: {self.lives}", fill="#C2185B", font=("Helvetica", 14, "bold"))
        self.hud_level = self.canvas.create_text(WIDTH - 100, 18, text=f"Level: {self.level}", fill="#C2185B", font=("Helvetica", 14, "bold"))
        self.hud_pause = self.canvas.create_text(WIDTH - 120, HEIGHT - 18, text="Press P to Pause", fill="#A31545", font=("Helvetica", 10, "italic"))

        self.paddle = Paddle(self.canvas)
        self.balls = []
        self.spawn_ball()

        self.bricks = []
        self.powerups = []
        self.setup_level(self.level)

        root.bind("p", lambda e=None: self.toggle_pause())
        root.bind("<space>", lambda e=None: self.launch_all())

        self.running = True
        self.loop()

    def spawn_ball(self, pos=None):
        if pos is None:
            pos = (WIDTH / 2, HEIGHT - 140)
        speed_mul = 1.0 + 0.06 * (self.level - 1)
        b = HeartBall(self.canvas, pos[0], pos[1], size=20, speed_mul=speed_mul)
        b.vy = -abs(b.vy)
        self.balls.append(b)

    def launch_all(self):
        for b in self.balls:
            if b.vy > 0:
                b.vy = -abs(b.vy)

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.canvas.create_text(WIDTH/2, HEIGHT/2, text="PAUSED", fill="#B00057", font=("Helvetica", 36, "bold"), tag="__pause")
        else:
            self.canvas.delete("__pause")

    def setup_level(self, lvl):
        for br in list(self.bricks):
            try:
                self.canvas.delete(br.id)
            except Exception:
                pass
        self.bricks.clear()

        rows = max(2, min(6, 2 + lvl))  
        cols = max(6, min(12, 6 + (lvl - 1)))
        padding_x = 20
        padding_y = 70
        brick_w = (WIDTH - padding_x * 2 - (cols - 1) * 6) / cols
        brick_h = 24

        for r in range(rows):
            for c in range(cols):
                x1 = padding_x + c * (brick_w + 6)
                y1 = padding_y + r * (brick_h + 6)
                hits = 1
                if lvl >= 3 and random.random() < 0.12:
                    hits = 2
                moving = True if (lvl >= 5 and random.random() < 0.22) else False
                br = Brick(self.canvas, x1, y1, w=brick_w, h=brick_h, hits=hits, moving=moving, speed=1.0 + lvl * 0.1)
                self.bricks.append(br)

    def _maybe_spawn_powerup(self, x, y):
        if random.random() < 0.22:
            ptype = random.choice(["grow", "multi", "slow", "life"])
            pu = PowerUp(self.canvas, x, y, ptype)
            self.powerups.append(pu)

    def remove_ball(self, ball):
        try:
            ball.delete_graphics()
        except Exception:
            pass
        try:
            self.balls.remove(ball)
        except Exception:
            pass

        if len(self.balls) == 0:
            self.lives -= 1
            self.canvas.itemconfig(self.hud_lives, text=f"Lives: {self.lives}")
            if self.lives <= 0:
                self.game_over()
                return
            self.spawn_ball((WIDTH/2, HEIGHT - 140))
            self.paddle.reset_size()

    def loop(self):
        if not self.running:
            return
        if self.paused:
            self.root.after(FPS_DELAY, self.loop)
            return

        self.paddle.update_grow()

        self.paddle.move()

        for b in list(self.balls):
            bx1, by1, bx2, by2 = b.move()
            px1, py1, px2, py2 = self.canvas.coords(self.paddle.id)
            if bx2 >= px1 and bx1 <= px2 and by2 >= py1 and by1 <= py2 and b.vy > 0:
                px_mid = (px1 + px2) / 2
                hit_pos = ((bx1 + bx2) / 2 - px_mid) / (self.paddle.width / 2)
                speed = max(3.5, (abs(b.vx) + abs(b.vy)) / 2)
                b.vx = speed * hit_pos * 1.6
                b.vy = -abs(b.vy)

            removed_flag = False
            for brick in list(self.bricks):
                if not brick.id in self.canvas.find_all():
                    try:
                        self.bricks.remove(brick)
                    except Exception:
                        pass
                    continue
                rx1, ry1, rx2, ry2 = brick.coords()
                if bx2 >= rx1 and bx1 <= rx2 and by2 >= ry1 and by1 <= ry2:
                    was_removed = brick.hit()
                    if was_removed:
                        cx = (rx1 + rx2) / 2
                        cy = (ry1 + ry2) / 2
                        self._maybe_spawn_powerup(cx, cy)
                        try:
                            self.bricks.remove(brick)
                        except Exception:
                            pass
                    else:
                        brick.explode()
                    b.vy = -b.vy
                    self.score += 8
                    b.vx *= 1.02; b.vy *= 1.02
                    removed_flag = True
                    break

            if by2 >= HEIGHT:
                self.remove_ball(b)

        for br in self.bricks:
            br.update_move()

        for pu in list(self.powerups):
            pu.fall()
            try:
                px1, py1, px2, py2 = pu.coords()
            except Exception:
                continue
            pcoords = self.canvas.coords(self.paddle.id)
            if px2 >= pcoords[0] and px1 <= pcoords[2] and py2 >= pcoords[1] and py1 <= pcoords[3]:
                if pu.ptype == "grow":
                    self.paddle.grow()
                elif pu.ptype == "multi":
                    cx, cy = self.paddle.center()
                    for _ in range(2):
                        self.spawn_ball((cx + random.uniform(-20, 20), cy - 40))
                elif pu.ptype == "slow":
                    self.slow_until = time.time() + 6.5
                    for bb in self.balls:
                        bb.multiply_speed(0.6)
                elif pu.ptype == "life":
                    self.lives += 1
                    self.canvas.itemconfig(self.hud_lives, text=f"Lives: {self.lives}")
                pu.delete()
                try:
                    self.powerups.remove(pu)
                except Exception:
                    pass
            else:
                if py1 > HEIGHT + 20:
                    pu.delete()
                    try:
                        self.powerups.remove(pu)
                    except Exception:
                        pass

        if self.slow_until and time.time() > self.slow_until:
            for bb in self.balls:
                bb.multiply_speed(1.6667)
            self.slow_until = 0

        if len(self.bricks) == 0:
            self.level += 1
            self.canvas.itemconfig(self.hud_level, text=f"Level: {self.level}")
            flash = self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#ffd6ee", stipple="gray25")
            self.root.after(180, lambda: self.canvas.delete(flash))
            for bb in self.balls:
                bb.multiply_speed(1.08)
            self.setup_level(self.level)
            self.spawn_ball((WIDTH/2, HEIGHT - 140))

       
        self.canvas.itemconfig(self.hud_score, text=f"Score: {self.score}")
        self.canvas.itemconfig(self.hud_lives, text=f"Lives: {self.lives}")

        self.root.after(FPS_DELAY, self.loop)

    def game_over(self):
        self.running = False
        self.canvas.create_text(WIDTH / 2, HEIGHT / 2, text="GAME OVER", font=("Helvetica", 36, "bold"), fill="#D0004C")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Pink Love Breaker")
    game = Game(root)
    root.mainloop()