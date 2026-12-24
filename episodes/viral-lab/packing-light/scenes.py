import math
from engine.draw import *
from engine import sfx
F = "Patrick Hand"
PAPER, INK, HOT, SOFT = "#FBF7EE", "#26222B", "#FF6B57", "#FFD9D1"
CAPTIONS = dict(font=F, size=92, y=1500, edge="#FBF7EE", hot="#FF6B57", base="#26222B")
def man(c, t, x, y, s=1., mood="calm", look=0., arms=((-70, 60), (70, 60)), walk=0., sweat=False, tilt=0.):
    """Our one character: round head, three hairs, coral scarf. y is where the feet are."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); p = Pen(c, t, INK, 10, 2.4); br = 4*math.sin(t*2.6)
    hip, neck = (0, -150), (0, -330+br)
    for k in (-1, 1):
        sw = 46*math.sin(walk+math.pi*(k > 0)) if walk else 0; p.line(hip, (k*22+sw*.5, -78), (k*34+sw, 0)); p.line((k*34+sw, 0), (k*34+sw+24, 0))
    p.line(hip, (4, -240), neck)
    for (ax, ay), k in zip(arms, (-1, 1)): p.line((0, -300+br), (ax*.55+k*10, -300+ay*.45+br), (ax, -300+ay+br))
    p.blob(0, -425+br, 92, 86, "#FFFFFF", 16)
    for a in (-.35, 0., .4): p.line((60*math.sin(a), -508+br), (88*math.sin(a)+6*math.sin(t*3+a), -556+br+12*abs(a)))
    ex = 18*look
    for k in (-1, 1):
        circle(c, k*30+ex, -432+br, 9 if mood != "shock" else 16); fill(c, INK)
        if mood == "shock": circle(c, k*30+ex+4, -436+br, 5); fill(c, "#FFFFFF")
    if (t % 3.1) < .1 and mood != "shock": c.rectangle(-60+ex, -445+br, 120, 26); fill(c, "#FFFFFF"); p.line((-40+ex, -430+br), (-20+ex, -430+br), w=7); p.line((20+ex, -430+br), (40+ex, -430+br), w=7)
    if mood == "smug": p.line((-26+ex, -392+br), (4+ex, -384+br), (34+ex, -402+br), w=8)
    elif mood == "calm": p.line((-22+ex, -390+br), (22+ex, -390+br), w=8)
    elif mood == "strain": p.line((-30+ex, -388+br), (-10+ex, -396+br), (10+ex, -386+br), (30+ex, -394+br), w=8)
    else: circle(c, ex, -384+br, 15); fill(c, INK)
    p.shape([(-52, -352+br), (52, -352+br), (58, -318+br), (-56, -316+br)], HOT, w=8); p.shape([(30, -322+br), (62, -326+br), (74+10*math.sin(t*2), -246+br), (42+10*math.sin(t*2), -240+br)], HOT, w=8)
    if sweat:
        for i in range(3): f = (t*1.3+i/3) % 1; c.move_to(100+30*f+i*8, -480+90*f); c.line_to(104+30*f+i*8, -462+90*f); stroke(c, "#4AA3D8", 8, 1-f)
    c.restore()
def bag(c, t, x, y, w, h, bulge=0., color=HOT):
    p = Pen(c, t, INK, 10, 2.6); b = bulge*30
    p.line((x-w*.18, y-h-6), (x-w*.16, y-h-46), (x+w*.16, y-h-46), (x+w*.18, y-h-6), w=11)
    p.shape([(x-w/2, y-h), (x, y-h-b), (x+w/2, y-h), (x+w/2+b, y-h/2), (x+w/2, y), (x, y+b*.2), (x-w/2, y), (x-w/2-b, y-h/2)], color)
    p.line((x-w/2-b*.8, y-h*.62), (x, y-h*.58), (x+w/2+b*.8, y-h*.62), w=6)
    for k in (-1, 1): p.box(x+k*w*.27-14, y-h*.7, 28, 34, "#FFD36B", w=6)
def umbrella(c, t):
    p = Pen(c, t, INK, 9, 2); p.line((0, -150), (0, 110), w=9); p.line((0, 110), (12, 132), (34, 118), w=9); p.shape([(-130, -40), (-100, -110), (0, -160), (100, -110), (130, -40), (66, -58), (0, -40), (-66, -58)], "#7CB7E8")
def torch(c, t, on=False):
    p = Pen(c, t, INK, 9, 2)
    if on: c.move_to(70, -32); c.line_to(190, -78); c.line_to(190, 78); c.line_to(70, 32); c.close_path(); fill(c, "#FFE48A", .75)
    p.box(-110, -26, 130, 52, "#8A8794"); p.shape([(20, -30), (70, -46), (70, 46), (20, 30)], "#FFD36B"); p.box(-60, -36, 34, 14, HOT, w=6)
def boots(c, t):
    p = Pen(c, t, INK, 9, 2)
    for dx in (-74, 30): p.shape([(dx, -110), (dx+62, -110), (dx+64, 0), (dx+118, 18), (dx+120, 62), (dx-4, 62)], "#A9713F"); p.box(dx-10, -134, 84, 40, "#FFFFFF", w=7)
def charger(c, t, k):
    p = Pen(c, t, INK, 8, 2); p.box(-34, -40, 68, 72, "#FFFFFF"); p.line((-14, -40), (-14, -66), w=8); p.line((14, -40), (14, -66), w=8)
    p.line((0, 32), (24, 66), (-26, 92), (22, 120), (0, 146), w=6, ink=("#FF6B57", "#4AA3D8", "#5CB074")[k % 3])
def passport(c, t):
    p = Pen(c, t, INK, 8, 2); p.box(-62, -84, 124, 168, "#8E2C3B"); circle(c, 0, -14, 28); stroke(c, "#F2C766", 7); c.move_to(-34, 44); c.line_to(34, 44); stroke(c, "#F2C766", 7)
def toss(c, t, t0, src, dst, fn, s=1., spin=1., dur=.62):
    f = (t-t0)/dur
    if f < 0 or f >= 1: return
    x, y = lerp(src[0], dst[0], f), lerp(src[1], dst[1], f)-420*f*(1-f)*1.6; c.save(); c.translate(x, y); c.rotate(spin*f*3.2); q = s*(1-.45*f); c.scale(q, q); fn(c, t); c.restore()
def room(c, t, floor=1230):
    Pen(c, t, "#CFC8B8", 7, 2).line((40, floor), (1040, floor))
def draw(c, t, E):
    at, s = E.at, E.starts; L = E.line(t); col(c, PAPER); c.paint()
    packs = [(at(1, "umbrella,")+.05, umbrella, 1.), (at(2, "torch.")-.1, lambda c, t: torch(c, t), 1.05), (at(2, "second")+.25, lambda c, t: torch(c, t), 1.05), (at(3, "boots.")-.15, boots, 1.)] + [(at(4, "chargers,")-.35+i*.24, (lambda k: lambda c, t: charger(c, t, k))(i), 1.05) for i in range(3)]
    size = sum(ease((t-a[0]-.55)/.18) for a in packs)
    if L <= 4:
        room(c, t); jolt = 0
        for a in packs:
            q = t-a[0]-.6
            if 0 < q < .3: jolt = math.sin(q*42)*(1-q/.3)
        w, h = 230+size*50, 170+size*62; bx = 690
        # the picture on the wall changes nothing; the table quietly holds the real joke
        if L == 0:
            k = back((t-.05)/.4); bag(c, t, bx, 1230, 230*k+1, 170*k+1)
        else: bag(c, t, bx, 1230, w*(1+.05*jolt), h*(1-.07*jolt), min(1, size/6))
        holding = next((a for a in packs if a[0]-.55 < t < a[0]), None)
        arms = ((-70, 60), (150, -40)) if holding else ((-78, 70), (78, 70))
        man(c, t, 290, 1230, 1.06, "smug" if L in (0, 3) else "calm", .8, arms)
        if holding:
            k = back((t-holding[0]+.55)/.3); c.save(); c.translate(430, 880); c.scale(k, k); holding[1](c, t); c.restore()
        for a in packs: toss(c, t, a[0], (440, 880), (bx, 1230-h), a[1], a[2])
        if L == 0:
            a = at(0, "small"); k = back((t-a)/.35)
            if k > .02:
                p = Pen(c, t, HOT, 9, 3); c.save(); c.translate(bx, 1130); c.scale(k, k); p.blob(0, 0, 200, 175, None, 18); c.restore()
        if L == 2 and t > at(2, "lonely.")-.75:
            k = back((t-at(2, "lonely.")+.75)/.35); c.save(); c.translate(bx, 560); c.scale(k, k); Pen(c, t, INK, 8, 2).blob(0, 0, 225, 130, "#FFFFFF", 18)
            for i, y in enumerate((-34, 40)): c.save(); c.translate((-70, 10)[i], y); c.scale(.66, .66); torch(c, t, True); c.restore()
            c.restore()
        if L == 3 and t > at(3, "Portugal.")-.15:
            k = back((t-at(3, "Portugal.")+.15)/.4); c.save(); c.translate(780, 440); c.scale(k, k); p = Pen(c, t, INK, 9, 2)
            for i in range(12): a = i*math.pi/6+t*.5; p.line((135*math.cos(a), 135*math.sin(a)), (185*math.cos(a), 185*math.sin(a)), ink="#F5A623", w=13)
            p.blob(0, 0, 108, 108, "#FFD36B", 16); text(c, "34°", 6, 28, 92, INK, F); c.restore()
        if L == 4 and t > at(4, "two"):
            k = back((t-at(4, "two"))/.35); c.save(); c.translate(720, 420); c.scale(k, k); p = Pen(c, t, INK, 9, 2); p.box(-170, -110, 120, 210, "#FFFFFF"); p.box(-150, -86, 80, 150, "#BFE0F5", w=6); p.box(10, -70, 220, 150, "#FFFFFF"); p.box(30, -50, 180, 110, "#BFE0F5", w=6); text(c, "2", -110, 14, 74, INK, F); text(c, "3?", 120, 30, 84, HOT, F); c.restore()
    elif L == 5:
        room(c, t); d = ease((t-at(5, "weighs"))/.55); wob = math.sin(max(0, t-at(5, "weighs")-.5)*9)*.03*math.exp(-max(0, t-at(5, "weighs")-.5)*2)
        a = lerp(-.02, .27, d)+wob; p = Pen(c, t, INK, 11, 2); p.shape([(540, 1040), (610, 1230), (470, 1230)], "#FFD36B")
        c.save(); c.translate(540, 1040); c.rotate(a); Pen(c, t, INK, 16, 2).line((-420, 0), (420, 0)); bag(c, t, 270, -8, 330, 420, .9); c.restore()
        mx, my = 540-330*math.cos(a), 1040-330*math.sin(a); man(c, t, mx, my-8, .92, "shock" if d > .3 else "strain", .8, ((-120, -90), (120, -90)) if d > .3 else ((-70, 60), (70, 60)), sweat=True)
    elif L == 6 or t < s[7]-.05:
        room(c, t); p = Pen(c, t, INK, 11, 2)
        p.box(640, 900, 380, 330, "#DCE8EE"); text(c, "CHECK-IN", 830, 1090, 74, INK, F); man_y = 1230
        p.blob(850, 640, 84, 80, "#FFFFFF", 16); p.shape([(752, 602), (948, 602), (924, 548), (776, 548)], "#35506B"); circle(c, 822, 648, 9); fill(c, INK); circle(c, 868, 648, 9); fill(c, INK); p.line((826, 688), (874, 688), w=8)
        p.shape([(765, 900), (780, 745), (920, 745), (935, 900)], "#35506B"); hand = lerp(770, 600, ease((t-s[6])/.4)); p.line((790, 800), (hand+60, 830), (hand, 820), w=12); p.line((hand, 820), (hand-26, 806), w=9)
        bag(c, t, 120, 1230, 330, 470, .9); q = t-at(6, "please.", True); pat = 10*math.sin(t*26) if q > .1 else 0
        man(c, t, 400, 1230, 1.0, "shock" if q > .1 else "calm", .8 if q < .1 else .2*math.sin(t*9), ((-46+pat, 130), (46-pat, 130)) if q > .1 else ((-78, 70), (78, 70)), sweat=q > .35)
    else:
        tb = at(7, "table."); nx = at(7, "Next"); z = lerp(1.0, 1.42, ease((t-nx)/1.1)); c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -lerp(900, 930, ease((t-nx)/1.1)))
        room(c, t); p = Pen(c, t, INK, 11, 2)
        p.box(330, 330, 420, 330, "#CFE6F5"); p.line((540, 330), (540, 660), w=9); p.line((330, 495), (750, 495), w=9)
        for sx in (300, 780): p.line((sx, 990), (sx-14*(1 if sx < 500 else -1), 1230))
        p.box(210, 960, 660, 38, "#E9C893")
        k = back((t-at(7, "home.")+.2)/.4)
        if k > .02: c.save(); c.translate(420, 860); c.rotate(-.12); c.scale(k*1.05, k*1.05); passport(c, t); c.restore()
        k = back((t-at(7, "small")+.1)/.35)
        if k > .02: bag(c, t, 660, 958, 230*k+1, 170*k+1)
        c.restore()
def sounds(E):
    at, s = E.at, E.starts
    th = [at(1, "umbrella,")+.05, at(2, "torch.")-.1, at(2, "second")+.25, at(3, "boots.")-.15] + [at(4, "chargers,")-.35+i*.24 for i in range(3)]
    return [(.05, sfx.pop(.9), .8)] + [(a, sfx.whoosh(.4), .6) for a in th] + [(a+.58, sfx.thud(), .45) for a in th] + \
        [(at(3, "Portugal.")-.1, sfx.ding(), .7), (at(2, "lonely.")-.75, sfx.pop(1.4), .6), (at(5, "weighs")+.1, sfx.whoosh(.5), .9), (at(5, "weighs")+.5, sfx.thud(), 1.), (at(6, "please.", True)+.12, sfx.sad(), .55), (at(7, "home.")-.2, sfx.pop(.8), .7), (at(7, "small")-.1, sfx.pop(1.1), .8), (E.total-1.35, sfx.ding(), .6)]
