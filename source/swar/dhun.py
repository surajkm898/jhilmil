# ध्वनि स्टूडियो: खेल का हर साउंड और संगीत पहले से बनाकर फ़ाइल में. सब गणित से, किसी की रिकॉर्डिंग नहीं
import numpy as np, ctypes, sys, os, subprocess, json
from scipy.signal import butter, sosfilt, lfilter, fftconvolve, resample_poly
from scipy.ndimage import gaussian_filter1d
import swar as SW
SR = 44100; R = np.random.default_rng(11); pi2 = 2 * np.pi
T = lambda d: np.arange(int(d * SR)) / SR
def flt(x, k, f, o=2): return sosfilt(butter(o, np.clip(f, 15, SR * .49), k, fs=SR, output='sos'), x)
bp = lambda x, a, b, o=2: flt(x, 'bp', [a, b], o); lp = lambda x, f, o=2: flt(x, 'lp', f, o); hp = lambda x, f, o=2: flt(x, 'hp', f, o)
nz = lambda n: R.standard_normal(int(n)); env = lambda t, a, d: np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def res(x, f, q): b = f / q; r = np.exp(-np.pi * b / SR); return lfilter([1 - r], [1, -2 * r * np.cos(pi2 * f / SR), r * r], x)
def mix(n, L):
    o = np.zeros(int(n)); 
    for at, x, g in L: a = int(at * SR); m = min(len(x), len(o) - a); o[a:a + m] += x[:m] * g if m > 0 else 0
    return o
def modes(d, F, seed=0): # धातु, लकड़ी, चमड़ा: [अनुपात Hz, ताक़त, गूँज]
    t = T(d); o = np.zeros(len(t))
    for f, g, q in F: o += g * np.sin(pi2 * f * t + R.uniform(0, 6)) * np.exp(-t / q)
    return o * np.minimum(1, t / .0008)
def nrm(x, p=.9): return x / (np.abs(x).max() + 1e-9) * p
def ant(x, d=.02): n = min(len(x), int(d * SR)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
_v = {}
def hall(x, d=1.6, g=.3, lo=200, hi=5000, st=False, pre=.012):
    k = (d, lo, hi, st)
    if k not in _v: n = int(d * 1.3 * SR); q = []; rr = np.random.default_rng(3 + int(d * 10)); 
    if k not in _v:
        for c in range(2 if st else 1): h = rr.standard_normal(n) * np.exp(-np.arange(n) / SR / d * 6.9); h[:int(pre * SR)] = 0; h = bp(h, lo, hi, 1); q.append(h / np.sqrt((h * h).sum()))
        _v[k] = q
    q = _v[k]; X = x if x.ndim == 2 else np.stack([x] * len(q)) if st else x[None]; o = [np.pad(X[c], (0, len(q[c]))) + g * fftconvolve(X[c], q[c])[:X.shape[1] + len(q[c])] if 0 else np.pad(X[c], (0, len(q[c]) - 1)) + g * fftconvolve(X[c], q[c]) for c in range(len(q))]
    return np.stack(o) if st else o[0]
def gala(f0, F, av=1., br=.05, rd=1., d=1., noise=0, jit=.01, shm=.05, B=(80, 110, 160), sp=1000, f4=3500, seed=1, bw=1.):
    """जानवर, हँसी, शंख: वही गला, अलग नाप. f0, F, av, br: संख्या या (समय 0..1, मान) की सूची"""
    M = int(d * 1000); X = np.linspace(0, 1, M); c = lambda v: np.interp(X, [a for a, _ in v], [b for _, b in v]) if isinstance(v, list) else np.full(M, float(v)); P = np.zeros((M, 24), np.float32); P[:, 0] = gaussian_filter1d(c(f0), 6); P[:, 1] = gaussian_filter1d(c(av), 5); P[:, 2] = c(rd); P[:, 3] = c(br) * .5
    for k in range(3): P[:, 4 + k] = c(F[k]); P[:, 8 + k] = B[k] * bw
    P[:, 7] = f4; P[:, 11] = P[:, 12] = 250; P[:, 14] = 2500; P[:, 15] = 1500; P[:, 16] = 1; P[:, 17] = 5000; P[:, 18] = 2500; P[:, 13] = c(noise); P[:, 20] = jit; P[:, 21] = shm; P[:, 22] = sp; n = int(M * 44); o = np.zeros(n, np.float32); SW.G.gala(P.ctypes.data_as(ctypes.c_void_p), M, ctypes.c_double(44000.), o.ctypes.data_as(ctypes.c_void_p), n, ctypes.c_ulonglong(seed)); x = ant(o.astype(float), .015); return nrm(x)
S = {}  # नाम -> [रूप]
def rakh(n, *x, p=.85, cut=1): S[n] = [ant(nrm(np.asarray(y), p)) if cut else y for y in x]
# ---------- क़दम: एड़ी की धमक + तले की रगड़ + कण
def kadam(k, i):
    n = int(.34 * SR); t = T(.34)[:n]; q = R.uniform(.9, 1.12)
    def kan(num, a, b, sp, dec, g): # छोटे-छोटे कण
        o = np.zeros(n); at = np.abs(R.normal(0, sp, num)) + .004
        for z in at: j = int(z * SR); m = int(R.uniform(.0008, .004) * SR); m = min(m, n - j); o[j:j + m] += nz(m)[:m] * np.linspace(1, 0, m) * R.uniform(.2, 1) if m > 2 else 0
        return bp(o, a, b) * np.exp(-t / dec) * g
    dham = lambda f, g, d: g * np.sin(pi2 * f * q * t * (1 - .3 * t / .1 * (t < .1))) * env(t, .002, d); toe = lambda x: x + np.roll(x, int(R.uniform(.07, .10) * SR)) * .38 * (np.arange(n) > int(.07 * SR))
    if k == 'patthar': x = dham(88, .55, .022) + kan(26, 900, 5200, .012, .05, 1.6) + modes(.34, [(520 * q, .16, .010), (1240 * q, .12, .006), (2900 * q, .06, .003)]); x = toe(x)
    elif k == 'sadak': x = dham(80, .6, .024) + kan(42, 500, 3400, .018, .06, 1.5); x = toe(x)
    elif k == 'ghaas': x = dham(66, .5, .030) + bp(nz(n), 1400, 7000) * env(t, .035, .045) * .20 * (1 + .6 * lp(nz(n), 60)) + kan(70, 1800, 9000, .05, .09, 1.1)
    elif k == 'ret': x = dham(58, .45, .035) + bp(nz(n), 700, 4200) * env(t, .04, .055) * .34 + kan(110, 900, 5200, .06, .10, .8)
    elif k == 'lakdi': x = dham(104, .7, .035) + modes(.34, [(182 * q, .5, .040), (328 * q, .34, .026), (610 * q, .18, .014), (1130 * q, .08, .007)]) + kan(14, 700, 3600, .01, .04, .9); x = toe(x)
    elif k == 'chhat': x = dham(74, .7, .040) + modes(.34, [(146 * q, .35, .032), (268 * q, .2, .020)]) + kan(30, 700, 3000, .016, .05, 1.1); x = toe(x)
    else: # पानी: छपाक + बुलबुले
        x = bp(nz(n), 500, 5200) * env(t, .012, .060) * .5
        for z in range(14): f = R.uniform(420, 1500); a = R.uniform(0, .20); d = R.uniform(.012, .04); u = t - a; x += np.where(u > 0, np.sin(pi2 * f * u * (1 + u * 7)) * np.exp(-np.maximum(u, 0) / d), 0) * R.uniform(.05, .22)
    return x
for k in 'patthar sadak ghaas ret lakdi chhat paani'.split(): rakh('q_' + k, *[kadam(k, i) for i in range(6)], p=.7)
def bulbule(d, num, f0=400, f1=1600, sp=None, g=1.):
    n = int(d * SR); o = np.zeros(n)
    for z in range(num): f = np.exp(R.uniform(np.log(f0), np.log(f1))); a = R.uniform(0, d - .06) if sp is None else min(d - .06, R.exponential(sp)); q = R.uniform(.008, .05); m = int(min(.25, q * 7) * SR); m = min(m, n - int(a * SR)); u = np.arange(m) / SR; o[int(a * SR):int(a * SR) + m] += np.sin(pi2 * f * u * (1 + u * R.uniform(1, 9))) * np.exp(-u / q) * np.minimum(1, u / .002) * R.uniform(.1, 1)
    return o * g
t = T(.25); rakh('kood', bp(nz(len(t)), 500, 3000) * env(t, .05, .05) + .3 * np.sin(pi2 * 120 * t) * env(t, .01, .03), p=.35)
for nme, f, d in (('girna_n', 58, .07), ('girna_k', 74, .05)): t = T(.45); rakh(nme, *[np.sin(pi2 * f * R.uniform(.9, 1.1) * t * (1 - t)) * env(t, .002, d) + lp(nz(len(t)), 500) * env(t, .002, .05) * .8 + bp(nz(len(t)), 900, 4500) * env(t, .01, .05) * .16 for i in range(3)])
t = T(1.1); chr_ = np.sin(pi2 * np.cumsum(170 + 60 * t + 12 * np.sin(pi2 * 3 * t)) / SR); rakh('khulo', hall(mix(1.2 * SR, [(0, modes(.12, [(900, .7, .012), (2100, .4, .007)]), .8), (.10, bp(np.sign(chr_) * (R.random(len(t)) < .3), 500, 2600) * env(t, .15, .25), .5), (.55, modes(.5, [(110, 1, .09), (215, .6, .06), (420, .3, .03)]), .8)]), .5, .25), p=.6)
rakh('band', hall(mix(.7 * SR, [(0, modes(.5, [(96, 1, .10), (190, .7, .07), (370, .4, .03), (800, .2, .012)]), 1), (.05, modes(.1, [(1500, .5, .01)]), .4)]), .5, .25), p=.6)
for a in (1,): 
    L = []
    for i in range(3): t = T(1.6); x = bp(nz(len(t)), 300, 6000) * (env(t, .006, .16) + .35 * env(np.maximum(0, t - .12), .05, .22)) * .9 + lp(nz(len(t)), 260) * env(t, .004, .10) * 1.6 + bulbule(1.6, 70, 300, 1500, .35, .20); L.append(hall(x, .5, .12))
    rakh('chhapak', *L)
mani = lambda f, d, g=1: modes(d, [(f, g, d * .28), (f * 2.76, g * .35, d * .12), (f * 5.4, g * .14, d * .05), (f * 1.003, g * .5, d * .26)])
SCI = [0, 2, 4, 7, 9, 12, 14, 16, 19]; nt = lambda b, k: b * 2 ** (k / 12)
rakh('taara', hall(mix(1.9 * SR, [(i * .075, mani(nt(784, k), 1.4), .6 + .05 * i) for i, k in enumerate((0, 4, 7, 12, 16))]), 1.4, .30), p=.45)
rakh('ui', modes(.12, [(740, .8, .018), (1480, .3, .010), (2200, .1, .005)]), p=.30); rakh('tik', modes(.05, [(2100, .7, .006), (3800, .4, .003)]), p=.28)
ghant = lambda f, d: modes(d, [(f * .5, .35, d * .34), (f, 1, d * .26), (f * 1.19, .55, d * .22), (f * 1.505, .35, d * .16), (f * 2.0, .6, d * .15), (f * 2.51, .25, d * .10), (f * 2.66, .22, d * .09), (f * 3.01, .3, d * .07), (f * 4.17, .2, d * .05), (f * 5.43, .12, d * .03), (f * 6.8, .08, d * .02), (f * 1.004, .5, d * .26)])
rakh('ghantaghar', hall(ghant(262, 6), 2.4, .25), p=.7)
rakh('mandir', *[hall(modes(3.2, [(f, 1, .9), (f * 1.004, .6, .85), (f * 2.32, .55, .5), (f * 3.63, .35, .30), (f * 5.2, .2, .16), (f * 7.1, .1, .08)]), 1.6, .25) for f in (523, 587, 660)], p=.6); rakh('saikil', mix(.9 * SR, [(i * .13, modes(.6, [(2350, .8, .14), (2480, .5, .12), (4700, .3, .05), (7100, .15, .02)]), 1 if i % 2 == 0 else .7) for i in range(3)]), p=.45)
rakh('chaar', *[hall(ghant(f, 3.4), 1.8, .25) for f in (330, 371, 412, 495)], p=.6)
# शंख: होंठों की थरथराहट + लंबी घूमी नली
rakh('shankh', hall(lp(gala([(0, 205), (.08, 236), (.8, 240), (1, 222)], (470, 940, 1420), [(0, 0), (.10, .8), (.45, 1), (.85, .9), (1, 0)], .16, 1.6, 3.2, jit=.004, shm=.02, B=(60, 80, 110), sp=480, f4=1900), 3800), 2.6, .5), p=.7)
rakh('photo', mix(.3 * SR, [(0, modes(.05, [(2600, .6, .006), (4100, .5, .004)]) + bp(nz(.05 * SR), 2000, 9000) * np.linspace(1, 0, int(.05 * SR)) ** 3, .8), (.085, modes(.06, [(1500, .7, .008), (3300, .4, .005)]) + bp(nz(.06 * SR), 1200, 7000) * np.linspace(1, 0, int(.06 * SR)) ** 3, 1)]), p=.55)
rakh('moti', hall(mix(.9 * SR, [(0, modes(.5, [(1760, .7, .10), (4400, .25, .04), (6900, .1, .02)]), .8), (.075, modes(.8, [(2349, .8, .20), (5870, .25, .06), (9100, .1, .02)]), 1)]), .8, .18), p=.38)
def patakha(): t = T(2.4); x = lp(nz(len(t)), 420) * env(t, .002, .22) * 2.2 + bp(nz(len(t)), 700, 5000) * env(t, .001, .05) * .8; c = (R.random(len(t)) < .012 * np.exp(-t / .5) * (t > .25)) * nz(len(t)); return hall(x + bp(c, 2500, 11000) * 2.4, 2.2, .5, 120, 4000)
rakh('patakha', patakha(), patakha(), patakha(), p=.75)
rakh('sidhi', *[modes(.2, [(f, .8, .030), (f * 1.9, .4, .018), (f * 3.4, .2, .008)]) + np.pad(bp(nz(.05 * SR), 500, 2600), (0, int(.2 * SR) - int(.05 * SR))) * .06 for f in (190, 212, 176, 230)], p=.45)
rakh('tairo', *[(lambda t: bp(nz(len(t)), 300, 2600) * np.sin(np.pi * t / .9) ** 2 * .6 + bulbule(.9, 26, 300, 1100, None, .16))(T(.9)) for i in range(3)], p=.45)
t = T(.3); rakh('uthao', bp(nz(len(t)), 500, 2400) * env(t, .03, .05) * .5 + modes(.3, [(140, .7, .05), (260, .3, .03)]), p=.4); t = T(.42); s_ = np.sin(np.pi * np.minimum(1, t / .30)) ** 2; rakh('phenko', sum(bp(nz(len(t)), f, f * 1.7) * np.exp(-((t - .09 - .02 * j) / .05) ** 2) for j, f in enumerate((500, 900, 1600, 2600))) * .5, p=.45)
def taali(d=2.2, log=16):
    L = []
    for i in range(log):
        f = R.uniform(700, 1700); a = R.uniform(0, .5); dt = R.uniform(.20, .30)
        while a < d - .1: m = int(.05 * SR); u = np.arange(m) / SR; c = res(nz(m) * np.exp(-u / .004), f, 2.2) * 3 + bp(nz(m), 1500, 7000) * np.exp(-u / .006) * .4; L.append((a, c, R.uniform(.25, 1) * min(1, (d - a) / .8))); a += dt * R.uniform(.92, 1.08)
    return mix(d * SR, L)
def hansi(v, n=6, seed=0): # हँसी: हा-हा-हा, हर बार हल्की और नीची
    f = {'f': 330, 'm': 175, 'b': 420}[v]; A = {'f': (900, 1500, 2900), 'm': (740, 1250, 2500), 'b': (1050, 1750, 3300)}[v]; f0 = []; av = []; br = []
    for i in range(n): a, b = i / n, (i + .55) / n; top = f * (1.25 - .06 * i) * R.uniform(.95, 1.05); f0 += [(a, top), (b, top * .80)]; g = 1 - .11 * i; av += [(a, .05), (a + .12 / n, g), (b, .5 * g), (b + .1 / n, 0)]; br += [(a, .5), (a + .15 / n, .2), (b, .3), (b + .2 / n, .45)]
    return gala(f0, A, av, br, 1.5, n * .17, seed=seed + 1, sp=1150 if v != 'm' else 1000, f4=3900 if v != 'm' else 3400)
rakh('hansi', hall(hansi('b', 6, 1), .8, .15), hall(hansi('f', 5, 2), .8, .15), hall(hansi('m', 5, 3), .8, .15), hall(hansi('b', 7, 4), .8, .15), p=.6)
vah = [SW.bolo(q, SW.awaz(k=k, f0=f, rng=1.5), s)[0] for s, (q, k, f) in enumerate((('वाह!', 'f', 235), ('वाह वाह!', 'm', 130), ('शाबाश!', 'm', 118), ('वाह!', 'f', 215)))]
rakh('taali', hall(mix(2.4 * SR, [(0, taali(), 1)] + [(.15 + .28 * i, x, .55) for i, x in enumerate(vah)]), .9, .2), p=.7)
# ---------- साज़
def sitar(f, d, g=1., mind=0.):
    t = T(d); fr = f * 2 ** (mind / 12 * (1 - np.exp(-t / .06)) if mind else 0 * t); ph = np.cumsum(fr) / SR; o = np.zeros(len(t)); K = 3 + 24 * np.exp(-t / (.55 * d ** .4))
    for k in range(1, int(min(34, 11000 / f)) + 1): a = (np.exp(-((k - K) / 5.5) ** 2) * .9 / k ** .45 + .34 / k ** .8) * np.exp(-t * (.7 + .10 * k) / max(.35, d * .55)); o += a * np.sin(pi2 * k * ph * (1 + .00006 * k * k) + k * k * .7)
    return ant(o * np.minimum(1, t / .0015) + bp(nz(len(t)), 1500, 6000) * np.exp(-t / .003) * .3, .08) * g * .22
def tanpura(f, d, g=1.):
    t = T(d); o = np.zeros(len(t)); K = 4 + 22 * np.exp(-t / 1.3)
    for k in range(1, int(min(40, 8000 / f)) + 1): o += (np.exp(-((k - K) / 6) ** 2) / k ** .5 + .35 / k) * np.exp(-t * (.35 + .035 * k)) * np.sin(pi2 * f * k * (1 + .00003 * k * k) * t + R.uniform(0, 6))
    return ant(o * np.minimum(1, t / .012), .3) * g * .10
def santoor(f, d=1.6, g=1.): t = T(d); return ant(sum(np.sin(pi2 * f * m * b * t) * np.exp(-t / (d * .30 / m ** .8)) / m ** 1.1 for m in (1, 2, 3, 4, 5.02, 7.05) for b in (.9988, 1.0012)) * np.minimum(1, t / .001), .05) * g * .22
def bansuri(L, bpm=60, vib=5.1): # L: [(शुरू, लंबाई, सुर Hz)] एक ही साँस में, मींड के साथ
    e = max(a + d for a, d, _ in L) + .25; t = T(e); f = np.zeros(len(t)); a_ = np.zeros(len(t)); v = np.zeros(len(t)); last = L[0][2]
    for a, d, h in L: i, j = int(a * SR), int((a + d) * SR); f[i:] = h; u = t[i:j] - a; a_[i:j] = np.minimum(1, u / .07) * np.minimum(1, (d - u) / .10).clip(0) * (.75 + .25 * np.sin(np.pi * u / d)); v[i:j] = np.clip((u - .28) / .5, 0, 1)
    f[f == 0] = L[0][2]; lf = gaussian_filter1d(np.log(f), .028 * SR); f = np.exp(lf + v * .0085 * np.sin(pi2 * vib * t + 1.5 * np.sin(t))); a_ = gaussian_filter1d(a_, .012 * SR); ph = np.cumsum(f) / SR; H = [1, .42, .26, .10, .06, .03]; w = 1 + .10 * lp(nz(len(t)), 7); o = sum(h * a_ ** (1 + .35 * k) * np.sin(pi2 * (k + 1) * ph) for k, h in enumerate(H)) * w; hawa = bp(nz(len(t)), 700, 5200, 1) * a_ * .055 + bp(nz(len(t)), 250, 1200, 1) * a_ * .03; return (o * .5 + hawa) * .55
def taar(M_, d, g=1., cut=2600, att=.45, st=6): # तार वाला समूह, स्टीरियो
    t = T(d + .5); o = np.zeros((2, len(t))); 
    for m in M_:
        f = 440 * 2 ** ((m - 69) / 12)
        for k in range(st): h = f * 2 ** (R.normal(0, .055) / 12); vb = 1 + .003 * np.sin(pi2 * R.uniform(4.6, 5.8) * t + R.uniform(0, 6)); ph = (np.cumsum(h * vb) / SR + R.random()) % 1; s = 2 * ph - 1; pn = R.uniform(.15, .85); o[0] += s * (1 - pn); o[1] += s * pn
    e = np.minimum(1, t / att) * np.clip((d + .45 - t) / .45, 0, 1); sw = .82 + .18 * np.sin(np.pi * np.clip(t / d, 0, 1)); return np.stack([hp(lp(c, cut, 2), 70) for c in o]) * e * sw * g * .035 / max(1, len(M_) ** .5)
def hornm(m, d, g=1.): # पीतल: ज़ोर के साथ चमक
    t = T(d + .12); f = 440 * 2 ** ((m - 69) / 12) * (1 + .002 * np.sin(pi2 * 5 * t) * np.clip(t - .3, 0, 1)) * (1 - .02 * np.exp(-t / .03)); ph = np.cumsum(f) / SR; e = np.minimum(1, t / .06) * np.clip((d + .1 - t) / .14, 0, 1) * (.8 + .2 * np.exp(-t / .3)); b = e * (.6 + .5 * np.exp(-t / .25)); o = sum(np.sin(pi2 * k * ph) / k ** .55 * np.exp(-k * .20 / (.25 + b)) for k in range(1, 20)); return o * e * g * .13
def taiko(f=58, g=1., d=1.5): t = T(d); return (np.sin(pi2 * np.cumsum(f * (1 + .55 * np.exp(-t / .035))) / SR) * np.exp(-t / .38) + .45 * np.sin(pi2 * f * 1.59 * t) * np.exp(-t / .16) + .25 * np.sin(pi2 * f * 2.3 * t) * np.exp(-t / .09) + lp(nz(len(t)), 900) * np.exp(-t / .018) * 1.1) * g * .6
def tabla(k, g=1., f=277.): # ना, तिन, ते, घे, धा, धिन, के
    if k == 'dha': return mix(.9 * SR, [(0, tabla('na', 1, f), 1), (0, tabla('ge'), 1)]) * g
    if k == 'dhin': return mix(.9 * SR, [(0, tabla('tin', 1, f), 1), (0, tabla('ge'), .9)]) * g
    t = T(.8)
    if k == 'na': o = modes(.8, [(f * 2, .55, .11), (f * 3, .8, .10), (f * 4, .35, .06), (f, .18, .10), (f * 5, .15, .03)]) + bp(nz(len(t)), 2200, 8000) * np.exp(-t / .004) * .5
    elif k == 'tin': o = modes(.8, [(f, .85, .22), (f * 2, .5, .15), (f * 3, .12, .06)]) + bp(nz(len(t)), 1500, 5000) * np.exp(-t / .004) * .22
    elif k == 'te': o = bp(nz(len(t)), 700, 3800) * np.exp(-t / .012) * 1.1 + modes(.8, [(f * 1.5, .3, .02)])
    elif k == 'ke': o = lp(nz(len(t)), 900) * np.exp(-t / .016) * 1.2
    else: h = 78 + 34 * (1 - np.exp(-t / .09)); o = np.sin(pi2 * np.cumsum(h) / SR) * np.exp(-t / .22) * 1.1 + lp(nz(len(t)), 500) * np.exp(-t / .010) * .6
    return ant(o, .05) * g * .5
_tb = tabla
def tabla(k, g=1., f=277.):
    try: import asli_dhwani as AD; return AD.tabla(k) * g * .5
    except Exception: return _tb(k, g, f)
def dholak(k, g=1.):
    t = T(.6)
    if k == 'D': o = np.sin(pi2 * np.cumsum(86 + 40 * np.exp(-t / .04)) / SR) * np.exp(-t / .16) * 1.2 + lp(nz(len(t)), 700) * np.exp(-t / .012) * .7
    elif k == 't': o = modes(.6, [(330, .8, .06), (520, .6, .045), (790, .4, .03), (1250, .2, .015)]) + bp(nz(len(t)), 1500, 6000) * np.exp(-t / .005) * .7
    else: o = bp(nz(len(t)), 500, 2600) * np.exp(-t / .022) * 1.2 + modes(.6, [(240, .3, .03)])
    return ant(o, .05) * g * .6
manjira = lambda g=1., d=.5, o=1: modes(d, [(3350, .6, .16 * o), (3372, .5, .15 * o), (5210, .4, .10 * o), (7930, .3, .06 * o), (9900, .2, .04 * o)]) * g * .25
ghungroo = lambda g=1.: mix(.25 * SR, [(R.uniform(0, .05), modes(.12, [(R.uniform(3800, 7500), .5, .03), (R.uniform(6000, 11000), .3, .015)]), R.uniform(.3, 1)) for _ in range(9)]) * g * .3
tali = lambda g=1.: taali(.3, 1)[:int(.3 * SR)] * 0 + mix(.3 * SR, [(R.uniform(0, .012), res(nz(.05 * SR) * np.exp(-np.arange(int(.05 * SR)) / SR / .004), R.uniform(900, 1500), 2) * 3, .5) for _ in range(5)]) * g
HZ = lambda n: 440 * 2 ** ((n - 69) / 12)
# ---------- छोटे-छोटे पल
CH = [[38, 53, 57, 62], [34, 53, 58, 62], [41, 53, 57, 60], [36, 52, 55, 60], [38, 53, 57, 65], [34, 50, 58, 62], [31, 50, 55, 58], [33, 52, 57, 61]]
TH = [[[0, 62, 1.5], [1.5, 69, .5], [2, 67, 1], [3, 65, 1]], [[0, 62, 2.5], [3, 58, 1]], [[0, 60, 1.5], [1.5, 65, .5], [2, 69, 2]], [[0, 67, 3]], [[0, 69, 1.5], [1.5, 74, .5], [2, 72, 1], [3, 69, 1]], [[0, 70, 2], [2, 65, 2]], [[0, 67, 1], [1, 65, 1], [2, 62, 2]], [[0, 64, 3.5]]]
def st_(n, L): # स्टीरियो मिक्स: (समय, आवाज़, ताक़त, कहाँ -1..1)
    o = np.zeros((2, int(n * SR)))
    for at, x, g, p in L:
        a = int(at * SR); X = x if x.ndim == 2 else np.stack([x * np.cos((p + 1) * np.pi / 4) * 1.2, x * np.sin((p + 1) * np.pi / 4) * 1.2]); m = min(X.shape[1], o.shape[1] - a)
        if m > 0: o[:, a:a + m] += X[:, :m] * g
    return o
rakh('jaago', hall(mix(4.6 * SR, [(0, (lambda t: lp(nz(len(t)), 1400) * np.clip(t / 1.2, 0, 1) ** 2.5 * (t < 1.2) * .5)(T(1.4)), 1), (1.15, taiko(46, 1, 2), 1.1)] + [(1.15 + .10 * i, santoor(HZ(n), 2.8), .9) for i, n in enumerate((62, 69, 74, 78, 81, 86))] + [(1.15, taar([50, 57, 62, 66], 2.4, 1, 3400, .12)[0], 5)]), 2.4, .4), p=.75)
rakh('haar', hall(mix(1.8 * SR, [(0, hornm(62, .4), .6), (.38, hornm(61, .4), .6), (.76, hornm(57, .8), .7)]), 1.2, .25), p=.45)
rakh('naya', hall(mix(2.8 * SR, [(0, taiko(55, 1), .8)] + [(i * .09, santoor(HZ(n), 1.8), 1) for i, n in enumerate((62, 66, 69, 74, 78, 81))] + [(.5, taar([50, 57, 62, 66], 1.2, 1, 3600, .10)[0], 4)]), 1.8, .35), p=.6)
def uth(a, b, d, c=.5): t = T(d); u = t / d; f = a * (b / a) ** (u ** c); return np.sin(pi2 * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.2
def hawa(d, a, b, k=.3): t = T(d); u = t / d; F = a * (b / a) ** u; L = np.geomspace(min(a, b), max(a, b), 9); x = sum(bp(nz(len(t)), f, f * 1.35) * np.exp(-(np.log(F / f) / .28) ** 2) for f in L); return x * np.minimum(1, t / (d * k)) * np.clip((d - t) / (d * .5), 0, 1)
rakh('shakti0', hall(mix(1.6 * SR, [(0, bulbule(1.2, 60, 500, 2200, .35, .4), 1), (0, uth(320, 900, .8), .35), (.05, hawa(.9, 400, 2400), .4)]), 1, .3), p=.55)
def bijli(d=.9): t = T(d); c = np.sign(np.sin(pi2 * np.cumsum(90 + 30 * lp(nz(len(t)), 40) * 8) / SR)); return (hp(c * nz(len(t)), 900) * .3 * (lp(R.random(len(t)), 90) > .5) + (R.random(len(t)) < .02) * nz(len(t)) * 1.6) * np.exp(-t / .28)
rakh('shakti1', hall(mix(1.4 * SR, [(0, bijli(), 1), (0, hawa(.5, 300, 5000, .1), .8), (.02, taiko(60, 1, .8), .6)]), .8, .2), p=.6)
t = T(1.9); rakh('shakti2', hall(sum(np.sin(pi2 * np.cumsum(f * 2 ** (-2.2 * (t / 1.9) ** 1.5)) / SR) * g for f, g in ((880, .5), (1320, .3), (1767, .2))) * np.clip((1.9 - t) / 1, 0, 1) * np.minimum(1, t / .02) + hawa(1.9, 3400, 200)[:len(t)] * .35, 1.6, .4), p=.5)
rakh('shakti3', hall(mix(1.2 * SR, [(0, hawa(.7, 500, 3600, .15), .9), (0, uth(240, 760, .5), .5)] + [(.06 * i, ghungroo(), .9) for i in range(5)]), .9, .25), p=.55)
rakh('shakti4', hall(mix(2.2 * SR, [(0, hawa(1.0, 200, 1500, .5), 1), (.7, hawa(1.3, 1500, 260, .2), .8)]), 1.2, .25), p=.65); rakh('shakti5', hall(mix(2 * SR, [(0, taiko(42, 1.3, 1.8), 1), (0, lp(nz(.6 * SR), 1600) * np.exp(-T(.6) / .10), .9), (.12, bp((R.random(int(1.2 * SR)) < .02) * nz(int(1.2 * SR)), 400, 4000) * np.exp(-T(1.2)[:int(1.2 * SR)] / .35), 1.6)]), 1.2, .3), p=.85)
rakh('shakti6', hall(mix(1.8 * SR, [(R.uniform(0, .7), mani(R.uniform(1400, 3200), .7), R.uniform(.15, .5)) for _ in range(16)]), 1.4, .4), p=.4); rakh('khatam', hall(uth(620, 240, .5, 1), .7, .25), p=.3)
# ---------- जानवर (वही गला, उनकी नाप)
rakh('jan0', *[hall(gala([(0, f), (.25, f * 1.25), (.7, f * 1.1), (1, f * .8)], ([(0, 300), (.3, 560), (.8, 480), (1, 320)], [(0, 700), (.4, 1000), (1, 750)], 1900), [(0, 0), (.12, .7), (.4, 1), (.8, .7), (1, 0)], .12, .9, d, jit=.02, shm=.10, sp=640, f4=2500), 1, .2) for f, d in ((118, 1.7), (132, 1.4))])
def bhau(f, n): return mix((n * .34 + .3) * SR, [(i * .34 * R.uniform(.92, 1.1), gala([(0, f), (.2, f * 1.7), (1, f * .75)], ([(0, 500), (.3, 1050), (1, 600)], [(0, 1300), (.3, 1750), (1, 1300)], 2900), [(0, 0), (.08, 1), (.45, .7), (1, 0)], .5, .7, .17, .10, .05, .2, sp=1300, f4=4000, seed=i + 2), R.uniform(.8, 1)) for i in range(n)])
rakh('jan1', *[hall(bhau(f, n), .7, .15) for f, n in ((300, 2), (270, 3), (360, 1))])
def mimi(f, d, r=9): X = [(i / 60, f * (1 + .06 * np.sin(i / 60 * d * pi2 * r))) for i in range(61)]; A_ = [(i / 60, max(0, np.sin(np.pi * min(1, i / 60 * 1.02)) ** .4 * (1 + .35 * np.sin(i / 60 * d * pi2 * r)))) for i in range(61)]; return X, A_
def bakri(f, d): a, b = mimi(f, d); return gala(a, (720, 1750, 2900), b, .10, .8, d, sp=1150, f4=3900, jit=.015)
rakh('jan2', hall(bakri(330, .9), .7, .15), hall(bakri(390, .7), .7, .15))
def haathi(d=1.5, s=1): return gala([(0, 320), (.12, 560), (.45, 640), (.7, 600), (1, 380)], ([(0, 700), (.4, 1150), (1, 800)], [(0, 1700), (.4, 2300), (1, 1800)], 3300), [(0, 0), (.06, .9), (.5, 1), (.85, .8), (1, 0)], .8, .45, d, .14, .05, .35, B=(120, 200, 300), sp=900, f4=4200, seed=s)
rakh('jan3', hall(haathi(1.5, 3), 1.6, .3), hall(haathi(1.1, 5), 1.6, .3), p=.8)
rakh('jan4', hall(gala([(0, 900), (.3, 1250), (1, 700)], (1300, 2500, 3900), [(0, 0), (.1, 1), (1, 0)], .4, 1, .28, .08, sp=1800, f4=5200), .9, .2), p=.55)
def mor(n): return mix((n * .62 + .4) * SR, [(i * .62, gala([(0, 560), (.25, 900), (.6, 860), (1, 560)], ([(0, 900), (.4, 1350), (1, 1000)], [(0, 1900), (.4, 2700), (1, 2100)], 3700), [(0, 0), (.1, 1), (.7, .8), (1, 0)], .15, .6, .52, .03, sp=1500, f4=4700, jit=.01), 1) for i in range(n)])
rakh('jan5', hall(mor(3), 1.4, .3), hall(mor(2), 1.4, .3), p=.6); rakh('jan6', hall(gala([(0, 150), (.3, 230), (1, 130)], (520, 1050, 2100), [(0, 0), (.15, 1), (1, 0)], .3, .7, 1.1, .05, .03, .15, sp=760, f4=2800), 1.2, .25)); rakh('jan7', hall(gala([(0, 82), (.4, 108), (1, 76)], ([(0, 380), (.5, 620), (1, 420)], 880, 1900), [(0, 0), (.2, .9), (.7, 1), (1, 0)], .35, .8, 1.9, .04, .06, .35, sp=620, f4=2400), 1, .2))
def ghoda(): X = [(i / 80, (900 - 520 * (i / 80) ** .8) * (1 + .10 * np.sin(i / 80 * 1.5 * pi2 * 12))) for i in range(81)]; A_ = [(i / 80, max(0, np.sin(np.pi * min(1, .04 + i / 80 * .96)) ** .35 * (.75 + .35 * np.sin(i / 80 * 1.5 * pi2 * 12)))) for i in range(81)]; return gala(X, (900, 1900, 3000), A_, .25, .8, 1.5, .05, .02, .15, sp=1100, f4=3700)
rakh('jan8', hall(ghoda(), 1.2, .25)); rakh('jan9', hall(gala([(0, 60), (.2, 92), (.6, 78), (1, 46)], ([(0, 380), (.25, 720), (1, 420)], [(0, 900), (.25, 1300), (1, 900)], 2200), [(0, 0), (.12, .9), (.4, 1), (1, 0)], .9, .5, 2.1, .16, .09, .5, sp=720, f4=2900, B=(130, 200, 300)), 1.8, .35), p=.9)
rakh('jan10', hall(mix(1.4 * SR, [(i * .17, gala([(0, 420 + 40 * i), (.5, 640 + 50 * i), (1, 420)], (800, 1800, 3000), [(0, 0), (.2, 1), (1, 0)], .4, .8, .15, .05, sp=1300, f4=4100, seed=i), .6 + .08 * i) for i in range(6)]), .9, .2), p=.6)
rakh('jan11', hall(gala([(0, 560), (.25, 760), (.7, 700), (1, 480)], ([(0, 500), (.35, 1150), (.8, 900), (1, 550)], [(0, 2500), (.35, 2000), (1, 1500)], 3700), [(0, 0), (.15, .8), (.6, 1), (1, 0)], .08, 1, .75, sp=1500, f4=4700), .6, .12), p=.45)
# ---------- पक्षी, झींगुर, मेंढक
def chidiya(L, br=.02): return mix((max(a + d for a, d, *_ in L) + .1) * SR, [(a, (lambda t, u: (np.sin(pi2 * np.cumsum(f0 + (f1 - f0) * u + dv * np.sin(pi2 * vr * t)) / SR) + br * bp(nz(len(t)), 2000, 9000)) * np.sin(np.pi * u) ** .7)(T(d), T(d) / d), g) for a, d, f0, f1, g, dv, vr in L])
rakh('koel', *[hall(chidiya([(i * .72 + (.0 if j == 0 else .22), .20 if j == 0 else .34, (950 if j == 0 else 1250) + 60 * i, (1150 if j == 0 else 1620) + 70 * i, .5 + .12 * i, 0, 1) for i in range(n) for j in (0, 1)]), 1.8, .35) for n in (3, 4)], p=.40)
rakh('gaur', *[hall(chidiya([(i * R.uniform(.09, .14), R.uniform(.035, .07), R.uniform(3300, 4600), R.uniform(2900, 5200), R.uniform(.4, 1), 180, 60) for i in range(R.integers(5, 11))]), .8, .2) for _ in range(6)], p=.28); rakh('bulbul', *[hall(chidiya([(i * .17 + R.uniform(0, .04), R.uniform(.08, .16), R.uniform(1800, 2900), R.uniform(1700, 3300), R.uniform(.5, 1), 90, 25) for i in range(R.integers(4, 7))]), 1.2, .28) for _ in range(4)], p=.30)
rakh('tota', *[hall(mix(.8 * SR, [(i * .19, gala([(0, 1300), (.4, 1700), (1, 1100)], (1900, 3300, 4700), [(0, 0), (.15, 1), (1, 0)], .3, .6, .13, .10, .06, .3, sp=2200, f4=6400, seed=i + s), .9) for i in range(3)]), .9, .2) for s in (1, 5)], p=.32); rakh('kabu', hall(gala([(i / 20, 300 + 35 * np.sin(i * .9)) for i in range(21)], (330, 700, 2200), [(i / 20, max(0, .5 + .5 * np.sin(i * 1.9 - 1))) for i in range(21)], .05, 2, 1.7, sp=1500), .7, .15), p=.32)
rakh('ullu', hall(mix(2.4 * SR, [(a, (lambda t: np.sin(pi2 * (330 - 25 * t / d) * t) * np.sin(np.pi * t / d) ** .6 + .10 * np.sin(pi2 * 660 * t) * np.sin(np.pi * t / d))(T(d)), g) for a, d, g in ((0, .28, .7), (.55, .22, .5), (.85, .8, 1))]), 2.2, .5), p=.40)
def jhingur(f): t = T(1.2); return np.sin(pi2 * f * t) * np.maximum(0, np.sin(pi2 * 31 * t)) ** 2 * ((t % .42) < .22) * np.sin(np.pi * t / 1.2) ** .5
rakh('mendhak', *[hall(mix(1.5 * SR, [(i * .42, gala([(k / 24, 150 + 15 * i) for k in range(25)], (520, 1150, 2400), [(k / 24, max(0, np.sin(k / 24 * np.pi) * (.55 + .45 * np.sin(k * 2.1)))) for k in range(25)], .1, .7, .3, shm=.3, sp=1200, seed=i + s), 1) for i in range(3)]), 1, .25) for s in (1, 7)], p=.35)
# ---------- बाज़ार और शहर की चीज़ें
rakh('chudi', *[hall(mix(1 * SR, [(R.uniform(0, .55), modes(.35, [(f := R.uniform(2300, 3900), .6, .07), (f * 2.4, .3, .03), (f * 1.01, .4, .06)]), R.uniform(.3, 1)) for _ in range(12)]), .5, .12) for _ in range(2)], p=.30); rakh('jhaadu', mix(2.2 * SR, [(i * .52, bp(nz(.42 * SR), 1600, 7500, 1) * np.sin(np.pi * T(.42) / .42) ** 1.4, 1) for i in range(4)]), p=.25); rakh('horn_door', hall(lp(modes(.45, [(440, .8, 9), (554, .8, 9), (880, .3, 9), (1108, .3, 9)]), 2200) * np.clip((.45 - T(.45)) / .05, 0, 1), 1.4, .6), p=.25)
def horn(f, g2=1.26, d=.42): t = T(d); return lp(sum(np.tanh(3 * np.sin(pi2 * f * m * t)) for m in (1, g2)), f * 7) * np.minimum(1, t / .012) * np.clip((d - t) / .04, 0, 1)
for i, f in enumerate([440, 0, 392, 520, 262, 349, 700]): 
    if f: rakh(f'horn{i}', hall(horn(f), .6, .12), p=.5)
rakh('loha', *[hall(modes(1.2, [(f, .8, .22), (f * 1.51, .6, .18), (f * 2.74, .5, .10), (f * 4.1, .3, .05), (f * 5.9, .2, .03)]) + np.pad(bp(nz(.02 * SR), 1500, 9000), (0, int(1.2 * SR) - int(.02 * SR))) * .5, .7, .15) for f in (1180, 1240, 1130)], p=.5)
def tootna(): return hall(mix(1.1 * SR, [(0, bp(nz(.12 * SR), 500, 5200) * np.exp(-T(.12) / .02), 1.2)] + [(R.exponential(.10), modes(.18, [(f := R.uniform(900, 2800), .6, .022), (f * 2.2, .3, .010)]), R.uniform(.2, .9)) for _ in range(26)]), .5, .12)
rakh('matka', tootna(), tootna(), p=.7); rakh('rang', *[mix(.6 * SR, [(0, bp(nz(.5 * SR), 400, 4500) * np.exp(-T(.5) / .05), 1), (.02, bulbule(.5, 16, 400, 1500, .1, .4), 1)]) for _ in range(2)], p=.55); rakh('takkar', hall(mix(1.4 * SR, [(0, taiko(64, 1.2, .8), 1), (0, bp(nz(.4 * SR), 600, 5000) * np.exp(-T(.4) / .05), .9)] + [(R.exponential(.12), modes(.4, [(f := R.uniform(500, 2600), .5, .07), (f * 1.63, .4, .04)]), R.uniform(.2, .7)) for _ in range(18)]), .7, .15), p=.75); rakh('dhakka', mix(.5 * SR, [(0, taiko(70, 1, .5), 1), (0, lp(nz(.2 * SR), 900) * np.exp(-T(.2) / .03), .6)]), p=.65); rakh('thud', *[mix(.4 * SR, [(0, taiko(f, 1, .4), .8), (0, bp(nz(.1 * SR), 400, 2500) * np.exp(-T(.1) / .012), .5)]) for f in (90, 105, 80)], p=.55)
rakh('gaadi_shuru', mix(1.5 * SR, [(0, modes(.2, [(160, .8, .05), (420, .4, .02)]) + np.pad(bp(nz(.05 * SR), 600, 3000), (0, int(.2 * SR) - int(.05 * SR))) * .1, .8), (.18, (lambda t: lp(np.sign(np.sin(pi2 * np.cumsum(11 + 0 * t) / SR)) * .3 + nz(len(t)) * .2, 900) * (t < .5))(T(.5)), .5), (.62, (lambda t: lp(np.tanh(3 * np.sin(pi2 * np.cumsum(38 + 34 * np.exp(-((t - .25) / .18) ** 2)) / SR)) + nz(len(t)) * .15, 700) * np.clip((.85 - t) / .4, 0, 1))(T(.85)), .8)]), p=.55)
# ---------- सेना
t = T(1.3); rakh('goli', *[hall(mix(1.2 * SR, [(0, bp(nz(.10 * SR), 700, 9000) * np.exp(-T(.10) / .008), 1.6), (0, taiko(R.uniform(80, 95), 1, .4), .9), (.004, lp(nz(.4 * SR), 1300) * np.exp(-T(.4) / .06), .9)]), 1.4, .35, 200, 3500) for _ in range(3)], p=.75); rakh('thak', *[hall(modes(.6, [(f, .8, .09), (f * 1.62, .5, .05), (f * 2.7, .3, .025)]), .5, .12) for f in (1420, 1520)], p=.5); rakh('phoota', hall(mix(1.6 * SR, [(0, lp(nz(.8 * SR), 1100) * np.exp(-T(.8) / .13), 1.3), (0, taiko(55, 1, 1), .9), (.05, bijli(.8), .7)] + [(R.exponential(.2), modes(.3, [(R.uniform(900, 3600), .5, .04)]), .4) for _ in range(12)]), 1.3, .3), p=.8)
t = T(.6); rakh('siti', hall((np.sin(pi2 * np.cumsum(2650 + 130 * np.sign(np.sin(pi2 * 34 * t)) * .8) / SR) + .16 * bp(nz(len(t)), 2000, 6500)) * np.minimum(1, t / .015) * np.clip((.6 - t) / .08, 0, 1), .9, .2), p=.42); rakh('khatra', hall(mix(1 * SR, [(i * .28, horn(740 if i % 2 == 0 else 560, 1.5, .24), .8) for i in range(3)]), .8, .2), p=.42); rakh('bip0', modes(.09, [(980, .8, 9)]) * np.clip((.09 - T(.09)) / .01, 0, 1), p=.35); rakh('bip1', modes(.10, [(1560, .8, 9)]) * np.clip((.1 - T(.1)) / .01, 0, 1), p=.35)
rakh('ginti', hall(modes(.4, [(587, .8, .07), (1174, .3, .04)]), .4, .1), p=.45); rakh('shuru', hall(modes(.9, [(880, .8, .20), (1760, .4, .10), (1174, .5, .2)]), .6, .15), p=.5); rakh('taal0', santoor(HZ(72), 1), p=.4); rakh('taal1', santoor(HZ(76), 1), p=.4); rakh('taal2', santoor(HZ(79), 1), p=.4)
def garaj(): t = T(6); e = sum(np.exp(-((t - R.uniform(0, 3.2)) / R.uniform(.12, .7)) ** 2) * R.uniform(.3, 1) for _ in range(9)) * np.exp(-t / 3) + np.exp(-t / .5) * .6; c = bp(nz(len(t)), 300, 5000) * np.exp(-t / .10) * R.uniform(.2, .7); return hall((lp(nz(len(t)), 110, 2) * 7 + lp(nz(len(t)), 420, 1) * .7) * e + c, 3, .4, 60, 1200)
rakh('garaj', garaj(), garaj(), garaj(), p=.9)
