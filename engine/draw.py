"""Drawing helpers on top of cairo. Everything is drawn from code: no stock, no clips."""
import math, random, cairocffi as cairo
W, H = 1080, 1920
def hexc(h, a=1.): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))+(a,)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def back(x): x=clamp(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def lerp(a,b,x): return a+(b-a)*x
def mix(h1,h2,x): return tuple(lerp(a,b,clamp(x)) for a,b in zip(hexc(h1),hexc(h2)))
def col(c,h,a=1.):
    r=h if isinstance(h,tuple) else hexc(h); c.set_source_rgba(r[0],r[1],r[2],(r[3] if len(r)>3 else 1)*a)
def rrect(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path()
    for cx,cy,a in ((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)): c.arc(cx,cy,r,math.radians(a),math.radians(a+90))
    c.close_path()
def fill(c,h,a=1.,keep=False): col(c,h,a); (c.fill_preserve if keep else c.fill)()
def stroke(c,h,w,a=1.): col(c,h,a); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def circle(c,x,y,r): c.new_sub_path(); c.arc(x,y,r,0,2*math.pi)
def font(c,name,size): c.select_font_face(name); c.set_font_size(size)
def text(c,s,x,y,size,color,name="Fredoka Light SemiBold",a=1.,align="c"):
    font(c,name,size); w=c.text_extents(s)[4]; c.move_to(x-(w/2 if align=="c" else w if align=="r" else 0),y); col(c,color,a); c.show_text(s); return w
def polyline(pts):
    d=[0.]
    for a,b in zip(pts,pts[1:]): d.append(d[-1]+math.dist(a,b))
    return d
def along(pts,d,s):
    s=s%d[-1]
    for i in range(1,len(d)):
        if s<=d[i]:
            f=(s-d[i-1])/max(1e-6,d[i]-d[i-1]); return lerp(pts[i-1][0],pts[i][0],f),lerp(pts[i-1][1],pts[i][1],f)
class Pen:
    """A wobbly hand-drawn line that 'boils' a few times a second."""
    def __init__(s,c,t,ink="#26222B",w=9,amp=2.6): s.c=c; s.k=int(t*7); s.ink=ink; s.w=w; s.amp=amp; s.n=0
    def _j(s): s.n+=1; return random.Random(s.k*7919+s.n*104729)
    def path(s,pts,close=False):
        r=s._j(); out=[]
        P=list(pts)+([pts[0]] if close else [])
        for a,b in zip(P,P[1:]):
            m=max(1,int(math.dist(a,b)/55))
            for i in range(m): out.append((lerp(a[0],b[0],i/m)+r.uniform(-1,1)*s.amp,lerp(a[1],b[1],i/m)+r.uniform(-1,1)*s.amp))
        if not close: out.append(P[-1])
        c=s.c; c.new_path(); q=out
        if close:
            c.move_to((q[-1][0]+q[0][0])/2,(q[-1][1]+q[0][1])/2)
            for i,p in enumerate(q): n=q[(i+1)%len(q)]; s._q(p,((p[0]+n[0])/2,(p[1]+n[1])/2))
            c.close_path()
        else:
            c.move_to(*q[0])
            for i in range(1,len(q)-1): s._q(q[i],((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2))
            c.line_to(*q[-1])
    def _q(s,p,e):
        x,y=s.c.get_current_point(); s.c.curve_to(x+2/3*(p[0]-x),y+2/3*(p[1]-y),e[0]+2/3*(p[0]-e[0]),e[1]+2/3*(p[1]-e[1]),*e)
    def line(s,*pts,w=None,ink=None): s.path(pts); stroke(s.c,ink or s.ink,w or s.w)
    def shape(s,pts,paint=None,w=None,ink=None):
        s.path(pts,True)
        if paint: fill(s.c,paint,keep=True)
        stroke(s.c,ink or s.ink,w or s.w)
    def box(s,x,y,bw,bh,paint=None,**k):
        e=min(bw,bh)*.08; s.shape([(x+e,y),(x+bw-e,y),(x+bw,y+e),(x+bw,y+bh-e),(x+bw-e,y+bh),(x+e,y+bh),(x,y+bh-e),(x,y+e)],paint,**k)
    def blob(s,x,y,rx,ry,paint=None,n=14,**k): s.shape([(x+rx*math.cos(i*2*math.pi/n),y+ry*math.sin(i*2*math.pi/n)) for i in range(n)],paint,**k)
def captions(c,E,t,style):
    """Three or so words at a time, the spoken one lit up, clear of the Shorts buttons."""
    g=E.chunk(t)
    if not g: return
    size=style.get("size",74); f=style["font"]; font(c,f,size)
    ws=[w for w,_,_ in g]; sp=size*.27; wid=[c.text_extents(w)[4] for w in ws]; tot=sum(wid)+sp*(len(ws)-1)
    if tot>860: size*=860/tot; font(c,f,size); wid=[c.text_extents(w)[4] for w in ws]; sp=size*.27; tot=sum(wid)+sp*(len(ws)-1)
    x=(W-tot)/2-20; y=style.get("y",1470)
    for (w,a,b),wd in zip(g,wid):
        c.move_to(x,y); c.text_path(w); c.set_line_join(cairo.LINE_JOIN_ROUND); col(c,style["edge"]); c.set_line_width(size*.2); c.stroke_preserve()
        col(c,style["hot"] if a<=t else style["base"]); c.fill(); x+=wd+sp
