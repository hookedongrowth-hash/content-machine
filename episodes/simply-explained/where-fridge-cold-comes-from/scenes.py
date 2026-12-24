import math
from engine.draw import *
from engine import sfx
F = "Fredoka Light SemiBold"
BG, INK, COLD, HOT, CREAM = "#102B37", "#0A1C25", "#8DD8F7", "#FF8A4C", "#FFF6E5"
CAPTIONS = dict(font=F, size=78, y=1500, edge="#071319", hot="#FFD36B", base="#FFFFFF")
# the pipe, as one closed loop: inside coil (down), pump, outside coil (up), back through the wall
IN = [(610, 470)] + [p for i in range(6) for p in ((525, 505+i*62), (610, 536+i*62))] + [(610, 900), (610, 1110)]
PUMP = [(800, 1110)]
OUTC = [(800, 1062)] + [p for i in range(7) for p in ((880, 955-i*68), (800, 921-i*68))] + [(800, 440)]
PATH = IN + PUMP + OUTC + [(610, 440), (610, 470)]
D = polyline(PATH); A = polyline(IN)[-1]; B = polyline(IN + PUMP)[-1]; Cc = polyline(IN + PUMP + OUTC)[-1]
def heat(c, x, y, r, a=1.):
    circle(c, x, y, r*1.7); fill(c, HOT, .22*a); circle(c, x, y, r); fill(c, HOT, a)
def snow(c, x, y, r, a, rot):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(6):
        c.rotate(math.pi/3); c.move_to(0, 0); c.line_to(0, -r); c.move_to(-r*.22, -r*.85); c.line_to(0, -r*.6); c.line_to(r*.22, -r*.85)
    stroke(c, "#2E9CCB", r*.13, a); c.restore()
def pipe(c, pts, color, w=22):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; stroke(c, INK, w+10)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; stroke(c, color, w)
def food(c, warm):
    # shelves
    for y in (720, 930): rrect(c, 262, y, 236, 10, 5); fill(c, "#B9D3DC")
    # milk
    m = mix("#FFFFFF", "#FFD9BF", warm)
    c.move_to(290, 720); c.line_to(290, 585); c.line_to(315, 540); c.line_to(365, 540); c.line_to(390, 585); c.line_to(390, 720); c.close_path(); fill(c, m)
    rrect(c, 290, 625, 100, 58, 2); fill(c, "#3E8FB0"); text(c, "MILK", 340, 667, 32, "#FFFFFF")
    rrect(c, 312, 520, 56, 24, 6); fill(c, "#3E8FB0")
    circle(c, 445, 690, 30); fill(c, "#E2584E"); c.move_to(445, 662); c.line_to(452, 642); stroke(c, "#5B3A24", 6)
    c.move_to(285, 930); c.line_to(425, 930); c.line_to(425, 880); c.line_to(285, 905); c.close_path(); fill(c, "#FFD36B")
    for x, y, r in ((330, 916, 7), (385, 905, 9)): circle(c, x, y, r); fill(c, "#E0A93B")
    rrect(c, 290, 1040, 90, 110, 14); fill(c, "#7BBF6A"); rrect(c, 300, 1022, 70, 24, 6); fill(c, "#4E8C41")
    rrect(c, 405, 1075, 78, 75, 12); fill(c, "#C98BD9"); rrect(c, 400, 1060, 88, 20, 6); fill(c, "#8F55A0")
def fridge(c, t, E, pipes, flow, warm):
    rrect(c, 90, 1210, 900, 18, 9); fill(c, "#1D4454")                    # floor
    rrect(c, 205, 370, 490, 840, 46); fill(c, CREAM); rrect(c, 235, 402, 430, 776, 26); fill(c, "#DCEFF5")
    rrect(c, 188, 560, 22, 210, 10); fill(c, "#C9B99B")
    food(c, warm)
    if pipes > 0:
        c.push_group()
        pipe(c, OUTC + [(610, 440), (610, 470)], mix("#4A6B78", "#F0713A", flow)); pipe(c, IN, mix("#4A6B78", "#58B9E6", flow)); pipe(c, [(610, 1110), (800, 1110)], mix("#4A6B78", "#C98F7C", flow))
        rrect(c, 735, 1040, 175, 150, 40); fill(c, INK); rrect(c, 745, 1050, 155, 130, 32); fill(c, "#56707C")
        sq = .5+.5*math.sin(t*11*flow); rrect(c, 770, 1072+34*sq, 105, 26, 8); fill(c, "#C7D6DC"); rrect(c, 815, 1062, 15, 36*sq+14, 4); fill(c, "#C7D6DC")
        n = 34
        for i in range(n):
            s = (i*D[-1]/n + t*170*flow) % D[-1]; x, y = along(PATH, D, s)
            if s < A: r = 5+4*(s/A); circle(c, x, y, r); fill(c, "#FFFFFF" if s < A*.45 else "#FFD9BF")
            elif s < Cc: r = 9-4*max(0, (s-B)/(Cc-B)); circle(c, x, y, r); fill(c, "#FFE9A8")
            else: circle(c, x, y, 5); fill(c, "#FFFFFF")
        c.pop_group_to_source(); c.paint_with_alpha(pipes)
def tag(c, s, x, y, k, color):
    if k <= 0: return
    c.save(); c.translate(x, y); q = max(.01, back(k)); c.scale(q, q); font(c, F, 54); w = c.text_extents(s)[4]
    rrect(c, -w/2-34, -52, w+68, 88, 44); fill(c, color); text(c, s, 0, 12, 54, INK, F); c.restore()
def cam(c, cx, cy, z): c.translate(W/2, 860); c.scale(z, z); c.translate(-cx, -cy)
def draw(c, t, E):
    L = E.line(t); s = E.starts; at = E.at
    col(c, BG); c.paint()
    for i in range(9): circle(c, 540, 790, 180+i*110); stroke(c, "#17394A", 3, .8-i*.07)
    steal = at(0, "steals")
    keys = [(0, 450, 800, 1.12), (steal-.2, 450, 800, 1.12), (steal+.5, 545, 830, 1.0), (s[2]-.2, 545, 830, 1.0), (s[2]+.7, 520, 720, 1.62), (s[3]-.2, 520, 720, 1.62), (s[3]+.5, 800, 1090, 1.9),
            (s[4]-.2, 800, 1090, 1.9), (s[4]+.7, 790, 760, 1.28), (at(4, "gas")-.1, 790, 760, 1.28), (at(4, "gas")+.9, 545, 830, 1.0), (s[5], 545, 830, 1.0), (s[5]+1.2, 640, 800, 1.12), (99, 640, 800, 1.12)]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]: k = ease((t-a[0])/max(.01, b[0]-a[0])); cx, cy, z = (lerp(a[i], b[i], k) for i in (1, 2, 3)); break
    c.save(); cam(c, cx, cy, z)
    pipes = ease((t-at(1, "pulling")+.2)/.6); flow = ease((t-s[2])/.8)
    fridge(c, t, E, pipes, flow, 1-ease((t-steal)/6))
    # line 1: the snowflake that gets cancelled, then heat walking out
    k = back((t-.05)/.4)*(1-ease((t-at(0, "cold")-.5)/.3))
    if k > .01 and L == 0:
        snow(c, 450, 800, 170*k, 1, t*.5); x = ease((t-at(0, "doesn't")-.1)/.3)
        c.move_to(300, 650); c.line_to(300+300*x, 650+300*x); stroke(c, "#E2584E", 34, k if x > .03 else 0)
    def stream(t0, t1, src, dst, n, rate):
        for i in range(n):
            q = (t-t0)*rate-i/n
            if q <= 0 or t > t1+.6: continue
            f = q % 1; a = min(1, f*6, (1-f)*5)*(1-ease((t-t1)/.5)); u = ease(f)
            sx, sy = src[i % len(src)]; dx, dy = dst[i % len(dst)]
            heat(c, lerp(sx, dx, u)+14*math.sin(f*9+i), lerp(sy, dy, u)-60*math.sin(math.pi*u), 13, a)
    if L == 0: stream(steal, s[1], [(340, 600), (445, 690), (350, 900)], [(860, 520), (900, 760), (870, 980)], 9, .8)
    # line 2: the wrong guess
    if L == 1:
        k = back((t-s[1])/.35)*(1-ease((t-at(1, "Really,"))/.3))
        if k > .01:
            for i in range(12):
                f = (t*1.1+i/12) % 1; y = 500+(i % 4)*185; x = 640-330*f; c.move_to(x+60, y); c.line_to(x, y); c.move_to(x+20, y-18); c.line_to(x, y); c.line_to(x+20, y+18); stroke(c, "#2E9CCB", 13, k*min(1, f*5, (1-f)*4))
            rrect(c, 598, 455, 50, 640, 20); fill(c, "#2E9CCB", k)
        stream(at(1, "pulling"), s[2], [(340, 600), (445, 690), (350, 900), (430, 1100)], [(890, 520), (930, 760), (900, 980)], 10, .8)
    # line 3: heat soaks into the inside pipe, bubbles show it boiling
    if L == 2:
        b = at(2, "boils")
        if t > b:
            for i in range(26):
                f = ((t-b)*1.3+i*.387) % 1; x, y = along(IN, polyline(IN), 60+(i*97) % 560); circle(c, x+math.sin(i+f*6)*7, y-26*f, 3+7*f); stroke(c, "#1F7FAB", 4, 1-f)
        stream(at(2, "soaks"), s[3], [(340, 610), (440, 690), (350, 905)], [(550, 560), (560, 690), (550, 800)], 11, .95)
    # line 4: thermometer by the pump
    if L == 3:
        k = back((t-s[3]-.25)/.4)
        if k > .01:
            c.save(); c.translate(985, 1090); c.scale(k, k); lv = ease((t-at(3, "squeezes"))/(at(3, "kitchen")-at(3, "squeezes")))
            rrect(c, -22, -130, 44, 200, 22); fill(c, "#FFFFFF"); circle(c, 0, 80, 38); fill(c, "#FFFFFF"); circle(c, 0, 80, 26); fill(c, HOT); rrect(c, -10, 70-170*lv-16, 20, 170*lv+26, 10); fill(c, HOT)
            c.move_to(26, -40); c.line_to(48, -40); stroke(c, "#FFFFFF", 6); c.restore()
    if L == 4: stream(s[4]+.3, s[5], [(880, 520), (880, 650), (880, 790), (880, 920)], [(1010, 430), (1050, 600), (1060, 760), (1020, 900)], 14, .9)
    # line 6: a hand feels it
    if L == 5:
        stream(s[5], 99, [(880, 560), (880, 720), (880, 880)], [(960, 620), (965, 720), (960, 820)], 9, .8)
        x = lerp(1200, 905, ease((t-s[5]-.2)/.8)); c.save(); c.translate(x, 740)
        for i, (dy, ln) in enumerate(((-78, 92), (-36, 116), (6, 112), (46, 92))): rrect(c, 60-ln, dy-18, ln+40, 38, 19); fill(c, "#D9A07A")
        rrect(c, 40, -96, 130, 172, 46); fill(c, "#D9A07A"); rrect(c, 60, 62, 40, 74, 20); fill(c, "#D9A07A"); rrect(c, 160, -70, 260, 120, 20); fill(c, "#FFD36B"); c.restore()
        m = at(5, "milk", True)-.35
        if t > m-.2: k = back((t-m+.2)/.4); circle(c, 340, 630, 150*k); stroke(c, "#FFD36B", 14)
    c.restore()
    if L == 1: tag(c, "THE USUAL GUESS", 540, 300, (t-s[1])/.3*(t < at(1, "Really,")), "#8DD8F7"); tag(c, "WHAT HAPPENS", 540, 300, (t-at(1, "Really,"))/.3, "#FFB07F")
    if L == 2: tag(c, "BOILING, BUT COLD", 540, 300, (t-at(2, "boils"))/.3, "#8DD8F7")
    if L == 3: tag(c, "SQUEEZED = HOT", 540, 300, (t-at(3, "squeezes")-.2)/.3, "#FFB07F")
    if L == 4: tag(c, "HEAT OUT", 540, 300, (t-at(4, "escape,"))/.3, "#FFB07F")
def sounds(E):
    at = E.at; s = E.starts; b = at(2, "boils")
    return [(0, sfx.pop(.8), .7), (at(0, "doesn't")+.1, sfx.whoosh(.3), .8), (at(0, "steals"), sfx.pop(1.3), .7), (s[1], sfx.whoosh(.5), .5), (at(1, "pulling")-.1, sfx.whoosh(), .6), (s[2]-.1, sfx.whoosh(.7), .6)] + \
        [(b+i*.11, sfx.bubble(i), .7) for i in range(16)] + [(s[3]-.1, sfx.whoosh(.6), .6), (s[3], sfx.hum(E.ends[3]-s[3]), .7), (s[4]-.1, sfx.whoosh(.7), .6), (at(4, "escape,"), sfx.ding(), .5), (s[5]+.9, sfx.pop(.9), .7), (at(5, "milk")+.05, sfx.ding(), .8)]
