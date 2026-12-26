# गोल घूमने वाली आवाज़ें (हवा, पानी, भीड़...) और पूरा संगीत, फिर सब कुछ ../awaaz/*.mp3 में
from dhun import *
import multiprocessing as mp, zlib
import vadya as V; from vadya import sitar, tanpura, santoor, bansuri, taar, hornm, taiko, dholak, manjira, ghungroo, tali # सारे साज़ असली रिकॉर्डिंग
def ghant(f, d=3.): return V.ghant(f, d) * .5
def koras(m, d, g=1., v='A'): return taar([m], d, g * 1.6, 2400, .5) # गाने वालों की जगह गज़ वाले तार
W = {}  # नाम -> (आवाज़ [2,n] या [n], लंबाई, गोल?)
def gol(x, L):
    n = int(L * SR); X = np.atleast_2d(x); o = np.zeros((X.shape[0], n))
    for a in range(0, X.shape[1], n): s = X[:, a:a + n]; o[:, :s.shape[1]] += s
    return o if x.ndim == 2 else o[0]
def shor(L): return R.standard_normal(int(L * SR))
def cf(f, L, *a): # छन्ने को गोल शोर पर
    x = shor(L); return f(np.tile(x, 2), *a)[len(x):]
def lhar(L, k, lo=.3, hi=1.): # गोल, धीमी लहर
    t = T(L); s = sum(np.sin(pi2 * j * t / L + R.uniform(0, 6)) / j ** .5 for j in range(1, k)); s = (s - s.min()) / (s.max() - s.min()); return lo + (hi - lo) * s
def mahaul():
    L = 14.; W['paani'] = (gol(np.pad(bulbule(L - .4, 420, 280, 1500, None, .25), (0, 1000)), L) + cf(bp, L, 120, 700, 1) * lhar(L, 14, .25) * .16 + cf(bp, L, 700, 3000, 1) * lhar(L, 22, 0) ** 2 * .06, L)
    L = 18.; W['hawa'] = (sum(cf(bp, L, f, f * 1.5, 1) * lhar(L, 8, .02) ** 1.6 * g for f, g in ((180, .8), (320, .8), (560, .55), (950, .3), (1700, .12))), L)
    L = 12.; n = int(L * SR); d = (R.random(n) < .009) * R.uniform(.2, 1, n) ** 3 * np.sign(shor(L)[:n]); W['barish'] = (cf(hp, L, 1500, 1) * .10 + bp(d, 1800, 9000, 1) * 3.2 + cf(bp, L, 300, 1400, 1) * .05 + gol(np.pad(bulbule(L - .4, 500, 700, 3600, None, .16), (0, 1000)), L), L)
    L = 9.; n = int(L * SR); d = (R.random(n) < .0016) * R.uniform(.3, 1, n) ** 2; W['chhat'] = (res(d, 420, 4) * 9 + res(d, 760, 4) * 6 + bp(d, 900, 4000, 1) * 3 + cf(bp, L, 250, 1100, 1) * .06, L)
    L = 16.; n = int(L * SR); g = gol(np.pad(sum(np.exp(-((T(L - .5) - R.uniform(1, L - 2)) / R.uniform(.3, 1.1)) ** 2) * R.uniform(.3, 1) for _ in range(9)), (0, 100)), L)[:n]; W['patte'] = (cf(bp, L, 1700, 8000, 1) * (.10 + g) * (.7 + .3 * lhar(L, 60)) * .3 + bp((R.random(n) < .002 * (.2 + g)) * shor(L)[:n], 2000, 9000, 1) * 1.4, L)
    L = 11.; W['jharna'] = (cf(lp, L, 900, 1) * .32 + cf(bp, L, 900, 6500, 1) * lhar(L, 30, .75) * .24 + cf(bp, L, 60, 220, 1) * lhar(L, 24, .6) * .5, L); L = 8.; W['fuhara'] = (cf(hp, L, 2200, 1) * .10 + gol(np.pad(bulbule(L - .4, 900, 600, 2800, None, .22), (0, 1000)), L), L)
    L = 5.; W['ghisai'] = (cf(bp, L, 80, 600, 1) * .5 + cf(bp, L, 600, 2400, 1) * .10, L); L = 3.; t = T(L); W['phislan'] = (cf(bp, L, 1500, 2600, 1) * .3 + np.tanh(3 * np.sin(pi2 * 940 * t + 3 * np.sin(pi2 * 7 * t))) * .16 + np.tanh(2 * np.sin(pi2 * 1410 * t + 2 * np.sin(pi2 * 11 * t))) * .10, L)
    L = 16.8; t = T(L); W['raat'] = ((sum(gol(np.pad(np.concatenate([jhingur(f) for _ in range(int(L / 1.2) - 1)]), (int(o * SR), 0)), L) * g for f, o, g in ((4210, 0, .5), (4530, .33, .35), (3870, .7, .3), (5120, .5, .18))))[:len(t)] * lhar(L, 6, .5) + cf(bp, L, 5200, 7800, 2) * .03, L)
    L = 24.; t = T(L); sw = sum(np.exp(-(((t - c + L / 2) % L - L / 2) / 1.7) ** 2) * g for c, g in ((3, 1), (9.4, .8), (15, 1.1), (20.6, .75))); ft = sum(np.exp(-(((t - c - 1.6 + L / 2) % L - L / 2) / 1.3) ** 2) * g for c, g in ((3, 1), (9.4, .8), (15, 1.1), (20.6, .75))); W['samudra'] = (cf(lp, L, 420, 1) * (.15 + sw) * .55 + cf(bp, L, 500, 4500, 1) * (.05 + sw ** 2) * .26 + cf(hp, L, 3000, 1) * ft * .10, L)
    # इंजन: हर चक्कर में धमाके, फिर नली की गूँज
    def engine(fb, k, cyl, rough, bright, L=3.):
        t = T(L); o = np.zeros(len(t)); nC = int(L * fb); amp = 1 + rough * R.standard_normal(nC * cyl); jit = R.normal(0, .02, nC * cyl)
        for c in range(nC * cyl): a = ((c + jit[c]) / cyl / fb) % L; m = int(min(.06, 2.2 / fb) * SR); u = np.arange(m) / SR; p = (np.exp(-u / (.25 / fb)) * np.sin(pi2 * k * u) + R.standard_normal(m) * np.exp(-u / (.12 / fb)) * bright) * amp[c]; i = int(a * SR); q = np.arange(i, i + m) % len(o); o[q] += p
        x = np.tile(o, 2); x = lp(x, 2600, 1) + res(x, 210, 3) * .9 + res(x, 480, 4) * .5; return hp(x, 40)[len(o):]
    W['engine'] = (engine(50, 130, 2, .10, .25), 3.); W['scooter'] = (engine(50, 260, 1, .16, .45), 3.); W['truck'] = (engine(25, 90, 3, .12, .22, 4.), 4.)
    L = 2.; t = T(L); b = (t * 11) % 1; W['heli'] = (cf(lp, L, 520, 1) * np.exp(-b / .16) * 1.5 + np.sin(pi2 * 66 * t) * np.exp(-b / .22) * .9 + cf(bp, L, 700, 3500, 1) * (.10 + np.exp(-b / .1) * .25) + np.sin(pi2 * 1420 * t) * .025, L)
    W['drone'] = (sum(np.tanh(2 * np.sin(pi2 * f * t + R.uniform(0, 6))) * .2 for f in (212, 217, 223.5, 208)) + cf(bp, L, 600, 4000, 1) * .05, L)
def bheed(L=40.): # असली बोलियों से बनी भीड़
    LN = ['सच में? फिर क्या हुआ?', 'कल मेले में चलोगे?', 'आज गर्मी ज़्यादा है।', 'हाहा, तुम भी ना!', 'किराया फिर बढ़ गया।', 'अच्छा, ऐसा क्या?', 'हाँ हाँ, वही तो!', 'थोड़ा कम करो भैया, बहुत महँगा है।', 'ये वाला कितने का है?', 'चलो जल्दी, देर हो रही है।', 'कल सुबह आ जाना, सब ताज़ा मिलेगा।', 'अरे सुनो तो सही!', 'पानी की बोतल देना।', 'माँ ने बुलाया है, मैं चलती हूँ।']; A_ = []
    for s in range(64): f = R.random() < .55; kid = R.random() < .12; V = SW.awaz(k='f' if f else 'm', f0=300 if kid else R.uniform(195, 245) if f else R.uniform(102, 140), sc=1.14 if kid else R.uniform(.96, 1.04), rng=1.25, rate=R.uniform(1.05, 1.25), rd=R.uniform(.8, 1.4)); x = SW.bolo(LN[s % len(LN)], V, s + 50, raw=1)[0]; x = nrm(x.astype(float), 1); near = R.random(); x = lp(x, 1200 + 2600 * near ** 2, 1); A_.append((R.uniform(0, L), x, .10 + .30 * near ** 2, R.uniform(-1, 1)))
    o = gol(st_(L + 8, A_), L); w = gol(hall(o, 1.6, .9, 200, 3000, True), L); return hp(w, 160) + np.stack([cf(bp, L, 250, 900, 1) * .008] * 2)
def koras_purana(m, d, g=1., v='A'): # पुराना, अब इस्तेमाल नहीं
    o = np.zeros((2, int((d + .4) * SR))); F_ = {'A': [(800, 1250, 2850), (690, 1130, 2550)], 'U': [(380, 900, 2700), (340, 780, 2400)]}[v]
    for k in range(7):
        fem = m > 58; f = HZ(m) * 2 ** (R.normal(0, .09) / 12); X = [(i / 40, f * (1 + .008 * np.sin(i / 40 * d * pi2 * R.uniform(5.0, 5.2) + k) * min(1, i / 12))) for i in range(41)]; x = gala(X, F_[0 if fem else 1], [(0, 0), (.18, .8), (.6, 1), (1, 0)], .16, 1.4, d + .3, jit=.004, shm=.02, sp=1180 if fem else 1030, f4=4000 if fem else 3400, seed=k + int(m)); p = R.uniform(0, 1); a = int(R.uniform(0, .05) * SR); n = min(len(x), o.shape[1] - a); o[0, a:a + n] += x[:n] * (1 - p); o[1, a:a + n] += x[:n] * p
    return lp(o[0], 5200, 1) * 0 + 1 if 0 else np.stack([lp(c, 5200, 1) for c in o]) * g * .07
def tan(L, D=62, at0=0., g=1.): # तानपूरा: प सा सा सा
    q = []; a = at0; k = 0; P = [D - 17, D - 12, D - 12, D - 24]
    while a < L: q.append((a, tanpura(HZ(P[k % 4]), 5.5, g), 1, (-.3, .2, .3, -.1)[k % 4])); a += .86 if k % 4 < 3 else 1.1; k += 1
    return q
def master(x, L=None, rev=.22, d=2.2, p=.80):
    w = hall(x, d, rev, 220, 6000, True); w = gol(w, L) if L else w; w = np.stack([hp(.38 * c + .62 * lp(c, 2300, 1), 32) for c in w]); r = np.sqrt((w ** 2).mean()); w = np.tanh(w / r * .17) ; return w / np.abs(w).max() * p
def geet_menu():
    B = .66; L = B * 32 * 4; q = tan(L - 3, 62, 0, .34)
    for c in range(4):
        for b in range(8):
            t = (c * 32 + b * 4) * B; C = CH[b]; full = c == 2; 
            q += [(t + k * .5 * B, santoor(HZ(C[1 + k % 3] + (12 if k & 1 else 0) + (12 if k in (3, 7) else 0)), 1.7), (.30, .42, .42, .30)[c], .5 * np.sin(k + b)) for k in range(8)]
            if c > 0: q += [(t, taar(C[1:], B * 4, 1, (0, 1900, 3400, 2200)[c]), (0, .8, 1.25, .7)[c], 0), (t, taar([C[0], C[0] + 12], B * 4, 1, 1400), (0, .8, 1.3, .8)[c], 0)]
            if c in (0, 3): q += [(t + a * B, bansuri([(0, d * B * .96, HZ(n + 12))]), .55, .15) for a, n, d in TH[b]] if b % 2 == 0 or c == 3 else [(t, bansuri([(a * B, d * B, HZ(n + 12)) for a, n, d in TH[b]]), .55, .15)]
            if c == 1: q += [(t + a * B, sitar(HZ(n), d * B * 1.5 + .6), .9, -.25) for a, n, d in TH[b]]
            if full: q += [(t + a * B, hornm(n, d * B), .55, .2) for a, n, d in TH[b]] + [(t + a * B, hornm(n - 12, d * B), .5, -.2) for a, n, d in TH[b]] + [(t + a * B, taar([n + 12], d * B, 1, 5200, .08), 1.0, 0) for a, n, d in TH[b]] + [(t, koras(C[2] + 12, B * 3.9), .8, 0), (t, koras(C[1], B * 3.9), .7, 0)]
            if c > 0: q += [(t, taiko(), (0, .5, .9, .4)[c], 0), (t + 2.5 * B, taiko(72), (0, .25, .5, .2)[c], .2)]
            if c > 0: q += [(t + k * .5 * B, tabla(s, 1, HZ(62)), (0, .34, .55, .30)[c], .1) for k, s in enumerate(('dha', 'te', 'na', 'te', 'na', 'ke', 'dhin', 'na'))]
            if full and b % 4 == 3: q += [(t + (3 + k * .25) * B, taiko(84 + 6 * k), .3 + .12 * k, 0) for k in range(4)]
            if c > 1: q += [(t + k * B, manjira(1, .6), .25, .5) for k in (0, 2)]
    return master(st_(L + 3, q), L), L
def geet_jung():
    B = .46; L = B * 32 * 3; q = []
    for c in range(3):
        for b in range(8):
            t = (c * 32 + b * 4) * B; C = CH[b]; q += [(t + k * .5 * B, taar([C[0] + 12 + (12 if k in (3, 6) else 0)], B * .26, 1, 4600, .012), 2.6, -.1) for k in range(8)] + [(t + a * B, taiko(56 if a % 1 == 0 else 74),   .42 if a % 2 == 0 else .26, .1) for a in (0, .75, 1.5, 2, 2.75, 3.5)] + [(t + (k * .5 + .25) * B, manjira(1, .12, .4), .30, .5) for k in range(8)]
            q += [(t + k * .25 * B, dholak('Dkttkt kDktkttkk'.replace(' ', 't')[k]), .55 + .15 * (k % 4 == 0), -.35) for k in range(16)]
            if c > 0: q += [(t, taar(C[1:], B * 3.9, 1, 3600, .15), 1.7, 0)]
            if c > 0 and b % 2 == 0: q += [(t, hornm(C[0] + 24, B * 1.4), .7, .1), (t + 1.5 * B, hornm(C[0] + 27, B * .45), .6, .1), (t + 2 * B, hornm(C[0] + 24, B * 1.6), .6, .1)]
            if c == 2: q += [(t + a * B, sitar(HZ(n), d * B + .4), .9, .3) for a, n, d in TH[b]] + [(t, koras(C[2] + 12, B * 3.8, 1, 'A'), .8, 0)]
    return master(st_(L + 3, q), L, .14, 1.4), L
def geet_jeet():
    B = .56; q = []
    for b in range(6):
        t = b * 4 * B; C = [CH[4], CH[5], CH[2], CH[3], CH[4], [38, 54, 57, 62]][b]; q += [(t, taar(C[1:], B * 4, 1, 4200, .2), 1.3, 0), (t, taar([C[0], C[0] + 12], B * 4, 1, 1600), 1.3, 0), (t, taiko(50, 1, 2), .6, 0), (t + 2 * B, taiko(66), .4, .2), (t, koras(C[3] + 12, B * 3.8), 1, 0), (t, koras(C[1], B * 3.8), .8, 0)] + [(t + k * .5 * B, santoor(HZ(C[1 + k % 3] + 12), 1.8), .5, .4 * np.sin(k)) for k in range(8)]
        q += [(t + a * B, hornm(n, d * B), .6, .1) for a, n, d in TH[4 + b % 4]] + [(t + a * B, taar([n + 12], d * B, 1, 5600, .06), 1.1, 0) for a, n, d in TH[4 + b % 4]] + [(t + k * .5 * B, tabla(s, 1, HZ(62)), .5, .1) for k, s in enumerate(('dha', 'te', 'na', 'te', 'na', 'ke', 'dhin', 'na'))]
    q += [(24 * B, taiko(46, 1.2, 2.5), 1, 0), (24 * B, taar([50, 57, 62, 66], 2.5, 1, 4200, .1), 1.4, 0)]; x = master(st_(24 * B + 5, q)); return x, None
def raag(SW_, D, sp, seed): # सुरों के रास्ते पर चलता आलाप: हर वाक्य "सा" के पास लौटता है
    r = np.random.default_rng(seed); o = []; p = 5
    def swar(k): return D + 12 * (k // 5) + SW_[k % 5]
    for ph in range(sp):
        n = r.integers(4, 8); L = []; a = 0
        for i in range(n): p = int(np.clip(p + r.choice([-2, -1, -1, 1, 1, 2]), 1, 12)); d = r.choice([.45, .45, .9, 1.35]) if i < n - 1 else 2.4; p = p if i < n - 1 else int(r.choice([5, 5, 8, 3])); L.append((a, d * .98, HZ(swar(p)))); a += d
        o.append((L, a))
    return o
def geet_din(): # सुबह-दोपहर: भूपाली
    L = 108.; q = tan(L - 4, 62, 0, .42); a = 3.; r = np.random.default_rng(4)
    for k, (P, d) in enumerate(raag([0, 2, 4, 7, 9], 62, 14, 8)):
        if a + d > L - 5: break
        q.append((a, bansuri(P), .75, .1)) if k % 3 != 2 else q.extend((a + x, sitar(h / 2, y * 1.4 + .8, 1), 1, -.3) for x, y, h in P); a += d + r.uniform(1.2, 2.4)
    B = .60
    for b in range(int((84 - 24) / (4 * B))):
        t = 24 + b * 4 * B; g = min(1, b / 3, (25 - b) / 3); q += [(t + k * .5 * B, tabla(s, 1, HZ(62)), .34 * g, .15) for k, s in enumerate(('dha', 'ge', 'na', 'tin', 'na', 'ke', 'dhin', 'na'))] + [(t + k * .5 * B, santoor(HZ([62, 69, 74, 78, 81, 78, 74, 69][k] + (0, 0, -3, 2)[b % 4] * (k in (3, 4))), 1.5), .26 * g, .4) for k in range(8)]
        if b % 2 == 0: q.append((t, taar([[50, 57, 66], [47, 59, 66], [45, 57, 64], [50, 57, 62]][b // 2 % 4], B * 8, 1, 1500, 1.2), .55 * g, 0))
    return master(st_(L + 4, q), L, .32, 2.8, .7), L
def geet_raat(): # रात: मालकौंस
    L = 104.; q = tan(L - 4, 60, 0, .42); a = 4.; r = np.random.default_rng(9)
    for k, (P, d) in enumerate(raag([0, 3, 5, 8, 10], 60, 14, 21)):
        if a + d * 1.2 > L - 5: break
        q.append((a, bansuri([(x * 1.2, y * 1.2, h / 2 if k % 2 else h) for x, y, h in P]), .7, -.1)) if k % 3 else q.extend((a + x * 1.2, sitar(h / 2, y * 1.6 + 1, 1), .95, .3) for x, y, h in P); a += d * 1.2 + r.uniform(1.6, 3)
    q += [(8 * i + 2, taar([[48, 55, 63], [44, 56, 63], [46, 53, 65], [48, 55, 60]][i % 4], 7.6, 1, 1200, 1.8), .6, 0) for i in range(12)] + [(16 * i + 6, koras((60, 63, 65)[i % 3], 6, 1, 'U'), .5, 0) for i in range(6)]
    return master(st_(L + 4, q), L, .36, 3.2, .7), L
def geet_mela(): # मेला: ढोलक, ताली, बाँसुरी
    B = .45; L = B * 64; q = []; m = [0, 2, 4, 5, 4, 2, 3, 1, 0, 2, 4, 7, 5, 4, 2, 1]
    for b in range(64): t = b * B; q += [(t, dholak('D'), .8, -.2), (t + .5 * B, dholak('t'), .5, -.2), (t + .75 * B, dholak('k'), .4, -.2), (t, tali(1), .4 if b % 2 else 0, .3), (t + .5 * B, manjira(1, .3), .35, .5), (t, santoor(HZ(74 + SCI[m[b % 16]]), .9), .45, .3)]
    for c in range(4): q.append((c * 16 * B + (.5 if 0 else 0), bansuri([(i * B * 2, B * 1.9, HZ(74 + SCI[m[(i * 2 + c) % 16]])) for i in range(8)]), .7 if c % 2 == 0 else 0, 0)); q += [] if c % 2 == 0 else [(c * 16 * B + i * B, sitar(HZ(62 + SCI[m[(i + 4) % 16]]), .9), .9, -.2) for i in range(16)]
    return master(st_(L + 2, q), L, .15, 1.2), L
def geet_aarti(): # मंदिर की आरती
    B = .55; L = B * 32; q = [(0, 0 * T(.1), 0, 0)]
    for b in range(32): t = b * B; q += [(t, V.kato(V.hit('hbn', V.IB + 'Hand Bells, Nepalese', 'HB_2'), .5) * .5, .30, .4), (t + B / 2, V.kato(V.hit('hbn', V.IB + 'Hand Bells, Nepalese', 'HB_2'), .25) * .35, .18, .4), (t, dholak('D' if b % 4 in (0, 3) else 't'), .6, -.2), (t + B * .5, dholak('t'), .4, -.2), (t, manjira(1, .8), .4 if b % 2 == 0 else .2, .5)]
    tu = [62, 62, 66, 67, 69, 69, 67, 66, 64, 64, 66, 64, 62, 62, 62, 62]; q += [(i * 2 * B, koras(n, 2 * B * .95, 1.2) + 0 * 1, 1, 0) for i, n in enumerate(tu)] + [(i * 2 * B, koras(n - 12, 2 * B * .95, 1.2), 1, 0) for i, n in enumerate(tu)] + [(16 * B, ghant(262, 5), .35, 0), (0, ghant(262, 5), .35, 0)]
    return master(st_(L + 3, q), L, .35, 2.2, .75), L
def geet_garba(): # नाच वाला खेल: 16 ताल, ठीक .52 पर
    B = .52; L = B * 16; q = []; M_ = [0, 2, 3, 4, 3, 2, 1, 2, 4, 5, 4, 3, 2, 3, 1, 0]
    for b in range(16): t = b * B; q += [(t, dholak('D'), 1, 0), (t + .5 * B, dholak('k'), .6, .1), (t + .75 * B, dholak('t'), .55, .1), (t, tali(1), .6, -.3), (t + .25 * B, dholak('t'), .5 if b % 2 else 0, .1), (t + .5 * B, manjira(1, .3), .4, .5), (t, sitar(HZ(60 + SCI[M_[b]]), .9), 1.1, -.2), (t + .5 * B, santoor(HZ(72 + SCI[(M_[b] + 2) % 9]), .8), .5, .3), (t, ghungroo(1), .35, .4)]
    q += [(k * 4 * B, taar([[48, 55, 64], [45, 57, 60], [53, 57, 60], [43, 55, 59]][k], 4 * B, 1, 2600, .1), .8, 0) for k in range(4)] + [(8 * B, bansuri([(i * B, B * .95, HZ(72 + SCI[M_[8 + i]])) for i in range(8)]), .5, .1)]
    return master(st_(L + 1.4, q), L, .12, 1., .8), L
def geet_dhun(k): # घूमते हुए कभी-कभी आने वाली छोटी धुनें
    B = (1.05, 1.15, 1.)[k]; q = tan(B * 14, 62, 0, .32); I = [(4, 5, 0, 6), (0, 1, 6, 7), (2, 3, 4, 0)][k]
    for i, b in enumerate(I): t = i * 4 * B; C = CH[b]; q += [(t, taar(C[1:], B * 4, 1, 1700, 1.), .9, 0), (t, taar([C[0], C[0] + 12], B * 4, 1, 900, 1.), .8, 0)] + ([(t, bansuri([(a * B, d * B, HZ(n + 12)) for a, n, d in TH[b]]), .6, .1)] if i in (1, 3) or k == 1 else []) + ([(t + a * B, sitar(HZ(n), d * B * 1.3 + .8), .8, -.3) for a, n, d in TH[b]] if i == 2 and k != 1 else []) + [(t + j * .5 * B, santoor(HZ(C[1 + j % 3] + 12), 1.8), .20, .4 * np.sin(j)) for j in range(8)]
    x = st_(B * 16 + 4, q); n = int(3 * SR); x[:, -n:] *= np.linspace(1, 0, n); return master(x, None, .35, 2.8, .6), None
GEET = {'menu': geet_menu, 'jung': geet_jung, 'jeet': geet_jeet, 'din': geet_din, 'raat': geet_raat, 'mela': geet_mela, 'aarti': geet_aarti, 'garba': geet_garba, 'dhun0': lambda: geet_dhun(0), 'dhun1': lambda: geet_dhun(1), 'dhun2': lambda: geet_dhun(2)}
def mp3(x, br, ch=1):
    X = np.atleast_2d(x); return subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', '44100', '-ac', str(X.shape[0]), '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, '-reservoir', '0', '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=(np.clip(X, -1, 1) * 32700).astype('<i2').T.tobytes(), stdout=subprocess.PIPE).stdout
def ghera(x, a=.12, b=.25): X = np.atleast_2d(x); n = X.shape[1]; return np.concatenate([X[:, n - int(a * SR):], X, X[:, :int(b * SR)]], 1)
def ek_geet(n): x, L = GEET[n](); return n, mp3(ghera(x) if L else x, '128k'), L, x.shape[1] / SR
O = '../../awaaz/'
if __name__ == '__main__':
    import asli2 as AD; S = AD.banao(); W = AD.gole(); P = bytearray(); M = {}
    for n, v in S.items():
        M[n] = []
        for x in v: b = mp3(x, '96k'); M[n].append([len(P), len(b)]); P += b
    open(O + 'dhwani.mp3', 'wb').write(P); Q = bytearray(); LM = {}
    for n, (x, L) in W.items(): b = mp3(ghera(x), '96k'); LM[n] = [len(Q), len(b), L]; Q += b
    open(O + '../SOUND_CREDITS.md', 'w').write(AD.credits()); open(O + 'mahaul.mp3', 'wb').write(Q); GM = {}
    with mp.Pool(2) as pool:
        for n, b, L, d in pool.imap_unordered(ek_geet, list(GEET)): open(O + 'geet_' + n + '.mp3', 'wb').write(b); GM[n] = [len(b), L, round(d, 2)]; print(n, round(len(b) / 1e6, 2), L, round(d, 1), flush=True)
    open('../../dhwani_suchi.js', 'w').write('// पहले से बने साउंड की सूची: छोटे साउंड [कहाँ से, कितना], गोल साउंड [.., .., सेकंड], संगीत [बाइट, सेकंड]\nwindow.DHW = ' + json.dumps({'s': M, 'l': LM, 'g': GM}, separators=(',', ':')) + ';\n'); print(len(P) / 1e6, len(Q) / 1e6)
