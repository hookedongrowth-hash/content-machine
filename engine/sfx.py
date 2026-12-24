"""Sound effects made from scratch, so nothing needs a licence."""
import numpy as np
SR = 24000
def _t(d): return np.arange(int(SR*d)) / SR
def pop(p=1.):
    t=_t(.12); return np.sin(2*np.pi*(420*p*t+900*p*t*t))*np.exp(-t*38)*.5
def thud():
    t=_t(.35); return (np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*13)+np.random.default_rng(1).normal(0,.25,len(t))*np.exp(-t*60))*.8
def whoosh(d=.45):
    t=_t(d); n=np.random.default_rng(2).normal(0,1,len(t)); k=np.ones(14)/14
    return np.convolve(n,k,'same')*np.sin(np.pi*t/d)**2*.55
def ding():
    t=_t(.9); return (np.sin(2*np.pi*1180*t)+.5*np.sin(2*np.pi*1770*t))*np.exp(-t*6)*.28
def hum(d):
    t=_t(d); return (np.sin(2*np.pi*58*t)+.5*np.sin(2*np.pi*116*t))*np.minimum(1,np.minimum(t/.2,(d-t)/.3))*.13
def bubble(seed=0):
    t=_t(.09); f=500+np.random.default_rng(seed).random()*500; return np.sin(2*np.pi*(f*t+2600*t*t))*np.sin(np.pi*t/.09)*.22
def sad():
    out=[]
    for f in (311,293,277,233):
        t=_t(.26 if f!=233 else .8); out.append((np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*5*t)*(f==233))+.35*np.sin(4*np.pi*f*t))*np.minimum(1,t/.02)*np.exp(-t*2.2)*.3)
    return np.concatenate(out)
