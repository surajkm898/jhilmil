# "स्वर": झिलमिल का अपना हिंदी आवाज़ इंजन. लिखावट -> ध्वनियाँ -> लय और सुर -> गला (gala.c) -> ऑडियो
import numpy as np, ctypes, re, unicodedata, os
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
from scipy.ndimage import gaussian_filter1d
D = os.path.dirname(os.path.abspath(__file__)); G = ctypes.CDLL(D + '/gala.so'); FS = 44000
# ---------- स्वर: पुरुष और स्त्री के अलग नाप (F1 F2 F3), लंबाई ms
VM = {'a': (560, 1330, 2460, 72), 'A': (715, 1190, 2520, 138), 'i': (385, 1980, 2600, 72), 'I': (285, 2230, 2920, 128), 'u': (395, 1010, 2380, 72), 'U': (315, 820, 2330, 128), 'e': (400, 2060, 2620, 128), 'E': (590, 1780, 2480, 132), 'o': (430, 880, 2420, 128), 'O': (580, 960, 2460, 132)}
VF = {'a': (650, 1580, 2880, 72), 'A': (870, 1420, 2900, 138), 'i': (440, 2300, 3000, 72), 'I': (330, 2680, 3330, 128), 'u': (450, 1160, 2760, 72), 'U': (365, 930, 2700, 128), 'e': (455, 2440, 3020, 128), 'E': (710, 2080, 2920, 132), 'o': (495, 1010, 2800, 128), 'O': (680, 1110, 2830, 132)}
SV = {'अ': 'a', 'आ': 'A', 'इ': 'i', 'ई': 'I', 'उ': 'u', 'ऊ': 'U', 'ए': 'e', 'ऐ': 'E', 'ओ': 'o', 'औ': 'O', 'ऑ': 'O', 'ऍ': 'E', 'ऋ': 'ri', 'ा': 'A', 'ि': 'i', 'ी': 'I', 'ु': 'u', 'ू': 'U', 'े': 'e', 'ै': 'E', 'ो': 'o', 'ौ': 'O', 'ॉ': 'O', 'ॅ': 'E', 'ृ': 'ri'}
MT = {k: v for k, v in SV.items() if ord(k) >= 0x93e}
CN = {}
for s, pl in (('कखगघङ', 'k'), ('चछजझञ', 'c'), ('टठडढण', 'T'), ('तथदधन', 't'), ('पफबभम', 'p')):
    for i, c in enumerate(s): CN[c] = ('n' if i == 4 else 'c' if pl == 'c' else 's', pl, int(i > 1), int(i in (1, 3)))
CN.update({'य': ('y', 'c', 1, 0), 'र': ('r', 't', 1, 0), 'ल': ('l', 't', 1, 0), 'व': ('v', 'p', 1, 0), 'श': ('f', 'S', 0, 0), 'ष': ('f', 'S', 0, 0), 'स': ('f', 's', 0, 0), 'ह': ('h', 'h', 1, 0), 'ळ': ('l', 'T', 1, 0)})
NK = {'ज': ('f', 's', 1, 0), 'फ': ('f', 'F', 0, 0), 'ख': ('f', 'x', 0, 0), 'ग': ('f', 'x', 1, 0), 'क': ('s', 'k', 0, 0), 'ड': ('r', 'T', 1, 0), 'ढ': ('r', 'T', 1, 1)}
# जगह: F2 = m*F2स्वर + c, F3, F1 (पुरुष के नाप में)
LOC = {'p': (.78, 180, 2250, 250), 't': (.45, 900, 2580, 260), 'T': (.42, 960, 1980, 270), 'c': (.25, 1580, 2700, 240), 'k': (.85, 390, 2280, 250), 's': (.42, 930, 2600, 280), 'S': (.30, 1370, 2520, 270), 'F': (.75, 190, 2300, 290), 'x': (.85, 330, 2300, 330)}
BUR = {'k': (1900, 420, 1., 3800, 1400, .16), 'T': (2350, 600, 1., 4200, 1500, .35), 't': (4300, 1500, .7, 6300, 2200, .5), 'p': (900, 900, .35, 2600, 2500, .12), 'c': (3350, 900, 1., 5200, 1700, .5)}
FR = {'S': (2850, 700, 1., 4700, 1500, .55), 's': (5400, 1300, .8, 7900, 2200, 1.), 'F': (3500, 3000, .22, 7500, 4000, .28), 'x': (1600, 500, .7, 3300, 1200, .12), 'c': (3100, 750, 1., 5000, 1600, .6)}
EK = 'शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे'.split()
def ank(n):
    n = int(n)
    if n < 100: return EK[n]
    if 1100 <= n < 2000: return EK[n // 100] + ' सौ' + (' ' + EK[n % 100] if n % 100 else '')
    if n < 1000: return EK[n // 100] + ' सौ' + (' ' + EK[n % 100] if n % 100 else '')
    return ank(n // 1000) + ' हज़ार' + (' ' + ank(n % 1000) if n % 1000 else '')
# अजीब वर्तनी वाले आम शब्द: बोलने वाली वर्तनी ("|" = यहाँ छुपा "अ" बोलो, "्" = मत बोलो)
KH = {'यह': 'ये', 'वह': 'वो', 'नहीं': 'नहीं', 'क्यों': 'क्यों', 'जगह': 'जगैह्', 'तरह': 'तरैह्', 'सुबह': 'सुबैह्', 'वजह': 'वजैह्', 'हुक्म': 'हुकुम्', 'हम्म': 'हम्', 'श्श': 'श्श्', 'हाहा': 'हा हा'.replace(' ', ''), 'मेरी': 'मेरी', 'झिलमिल': 'झिल्मिल्', 'गरबा': 'गर्बा', 'सरसों': 'सर्सों', 'अनाया': 'अनाया', 'सेकंड': 'सेकंड्', 'नख़लिस्तान': 'नख़्लिस्तान्', 'चिट्ठी': 'चिट्ठी', 'उन्हें': 'उन्हें', 'छह': 'छै', 'ग्यारह': 'ग्यारा', 'बारह': 'बारा', 'तेरह': 'तेरा', 'चौदह': 'चौदा', 'पंद्रह': 'पंद्रा', 'सोलह': 'सोला', 'सत्रह': 'सत्रा', 'अठारह': 'अठारा', 'शहर': 'शैहर्', 'शहरों': 'शैह्रों', 'ज़हर': 'ज़ैहर्', 'लहर': 'लैहर्', 'नहर': 'नैहर्', 'ठहरो': 'ठैह्रो', 'पहर': 'पैहर्', 'बहन': 'बैहन्', 'महल': 'मैहल्', 'पहले': 'पैह्ले', 'पहली': 'पैह्ली', 'पहला': 'पैह्ला', 'कहना': 'कैह्ना', 'रहना': 'रैह्ना', 'रहने': 'रैह्ने', 'कहते': 'कैह्ते', 'कहती': 'कैह्ती', 'कहता': 'कैह्ता', 'रहते': 'रैह्ते', 'रहती': 'रैह्ती', 'रहता': 'रैह्ता', 'पहन': 'पैहन्', 'पहनो': 'पैह्नो', 'गहरा': 'गैह्रा', 'गहरी': 'गैह्री', 'चेहरा': 'चैह्रा', 'मेहमान': 'मैह्मान्', 'मेहनत': 'मैह्नत्', 'पहुँचा': 'पहुँचा', 'बहुत': 'बहोत्', 'कहकर': 'कैह्कर्', 'रहकर': 'रैह्कर्', 'लहरें': 'लैह्रें', 'लहरों': 'लैह्रों', 'पहचान': 'पैह्चान्', 'पहचानते': 'पैह्चान्ते', 'सहना': 'सैह्ना', 'पहिया': 'पहिया', 'दोपहर': 'दोपैहर्', 'महक': 'मैहक्', 'चहल': 'चैहल्', 'पहल': 'पैहल्'}
KAM = set('का के की को से ने में पर तक ही भी तो ना न है हैं हो हूँ था थी थे और या कि जो सो ये वो इस उस एक गा गी गे रहा रही रहे गया गई गए कर लिए साथ वाला वाली वाले सा सी से दो लो'.split())
SAWAL = set('क्या क्यों कौन कहाँ कब कैसे कैसा कैसी कितना कितनी कितने किसने किसका किसकी किसे कौनसा किधर'.split())
def dhwani(w):
    """शब्द -> [[व्यंजन, स्वर, नाक, निहित]]"""
    w = KH.get(w, w); w = unicodedata.normalize('NFD', w).replace('\u200c', '').replace('\u200d', ''); U = []; i = 0
    while i < len(w):
        c = w[i]
        if c in CN:
            k = CN[c]
            if w[i + 1:i + 2] == '\u093c': k = NK.get(c, k); i += 1
            q = w[i + 1:i + 2]
            if q == '्': U.append([k, '', 0, 2]); i += 1
            elif q in MT: U.append([k, MT[q], 0, 0]); i += 1
            else: U.append([k, 'a', 0, 1])
        elif c in SV: U.append([None, SV[c], 0, 0])
        elif c in 'ंँ' and U: U[-1][2] = 2 if c == 'ं' else 1
        i += 1
    m = len(U); son = lambda u: u[0] and u[0][0] in 'yrvln'
    if m > 1 and U[-1][3] == 1 and not U[-1][2] and not (U[-2][1] == '' and U[-1][0][0] in ('y', 'v', 'r', 'l', 'n')): U[-1][1] = ''
    elif m > 1 and U[-1][3] == 1 and U[-2][1] == '' and U[-1][0][0] in ('r',): U[-1][1] = 'a'
    for j in range(m - 2, 0, -1):
        if U[j][3] == 1 and not U[j][2] and U[j - 1][1] and U[j + 1][1] and U[j + 1][0]: U[j][1] = ''; U[j][3] = 0
    if m == 1 and U[0][3] == 1: U[0][1] = 'a'
    for j in range(m - 1):
        if U[j][1] == 'a' and U[j + 1][0] and U[j + 1][0][0] == 'h' and U[j + 1][1] == '': U[j][1] = 'E'
    return U
def saaf(t):
    t = re.sub(r'\d+', lambda m: ' ' + ank(m[0]) + ' ', t.translate(str.maketrans('०१२३४५६७८९', '0123456789'))); t = re.sub(r'["“”\'‘’*_#()]', ' ', t); t = re.sub(r'\.{2,}|…', ' ~ ', t); t = re.sub(r'\s*[-–—:;]\s*', ' , ', t); return re.sub(r'\s+', ' ', t).strip()
def vakya(t):
    """वाक्य -> टुकड़े: ([शब्द], अंत का निशान)"""
    o = []; cur = []
    for k in re.findall(r'[।.!?,~]+|[^\s।.!?,~]+', saaf(t)):
        if re.match(r'[।.!?,~]', k):
            p = '?' if '?' in k else '!' if '!' in k else '~' if '~' in k else ',' if k[0] == ',' else '.'
            if cur: o.append([cur, p]); cur = []
            elif o and p in '?!': o[-1][1] = p
        elif re.search('[\u0900-\u097f]', k): cur.append(k)
    if cur: o.append([cur, '.'])
    # लंबे टुकड़ों में साँस जितना हल्का ठहराव
    r = []
    for ws, p in o:
        while len(ws) > 9:
            mid = min(range(3, len(ws) - 2), key=lambda j: abs(j - len(ws) / 2) - (2.2 if ws[j - 1] in KAM else 0) + (3 if ws[j] in KAM else 0)); r.append([ws[:mid], ';']); ws = ws[mid:]
        r.append([ws, p])
    return r
# ---------- आवाज़ें
B = dict(k='m', f0=118, rng=1., sc=1., rd=1.0, br=.05, rate=1., jit=.006, shm=.03, tilt=0, old=0, bass=1., var=0)
def awaz(**k): d = dict(B); d.update(k); return d
def bolo(text, V, seed=1, raw=0):
    rg = np.random.default_rng(seed); fem = V['k'] == 'f'; VW = VF if fem else VM; sc = V['sc']; C = 1.155 if fem else 1.; P = vakya(text)
    pts = {k: [] for k in 'F1 F2 F3 av avs ah af nas rd dip'.split()}; fseg = []; vis = []; f0p = []; t = 40.; ex_all = 1.
    def put(k, tt, v): pts[k].append((tt, v))
    def loc(p, F):
        m, c, f3, f1 = LOC.get(p, LOC['t']); return (f1 * (1.08 if fem else 1), m * F[1] + c * C, (f3 * C) * .7 + F[2] * .3 if p != 'T' else f3 * C, )
    words_t = []
    for pi, (ws, pm) in enumerate(P):
        rate = V['rate'] * (1.05 if pm == '!' else .92 if pm == '~' else 1) * (1 + .03 * rg.standard_normal()); U = []
        for wi, w in enumerate(ws):
            u = dhwani(w); fw = w in KAM; n = len([x for x in u if x[1]])
            for j, x in enumerate(u): U.append(dict(c=x[0], v=x[1], nz=x[2], w=wi, first=j == 0, last=j == len(u) - 1, fw=fw, n=n, vi=sum(1 for y in u[:j] if y[1])))
        if not U: continue
        NV = [i for i, x in enumerate(U) if x['v']]; lastv = NV[-1] if NV else -1; p0 = t; wt = {}
        def Fv(i):
            for j in (i, i + 1, i - 1, i + 2, i - 2):
                if 0 <= j < len(U) and U[j]['v']: return VW['i' if U[j]['v'] == 'ri' else U[j]['v']]
            return VW['a']
        prevF = None
        for i, u in enumerate(U):
            c, v = u['c'], u['v']; F = Fv(i); pv = Fv(i - 1) if i and U[i - 1]['v'] else F; nx = U[i + 1] if i + 1 < len(U) else None; ini = i == 0; dr = 1 / rate; gem = i > 0 and U[i - 1]['v'] == '' and U[i - 1]['c'] and c and U[i - 1]['c'][:2] == c[:2]
            clus = (v == '' and nx and nx['c'] and not nx['first']); w0 = t; endw = (v == '' and i == len(U) - 1)
            if c:
                ty, pl, vo, asp = c; L = loc(pl, F); 
                if gem and ty in 'sc' : pass
                nextsame = nx and nx['c'] and v == '' and nx['c'][:2] == c[:2]
                if ty in 'sc':
                    cl = (62 if vo else 74) * dr * (1.15 if u['first'] else 1) * (.9 if u['fw'] else 1); 
                    if nextsame: cl *= 1.15
                    if ty == 'c': cl *= .72
                    if ini: cl = 45 * dr
                    Lp = loc(pl, pv); put('F1', t + 6, L[0]); put('F2', t + 6, Lp[1]); put('F3', t + 6, Lp[2]); put('av', t - 4, .62 if not ini else 0); put('av', t + 8, 0.); put('ah', t, 0)
                    if vo: put('avs', t, .0 if ini else .5); put('avs', t + 10, .62); put('avs', t + cl - 6, .42); put('avs', t + cl + 6, 0); put('dip', t + cl * .5, -1.1)
                    else: put('avs', t, 0); put('avs', t + cl, 0)
                    t += cl; vis.append((w0, t, 'b' if pl == 'p' else 't'))
                    if nextsame: continue
                    put('F1', t, L[0]); put('F2', t, L[1]); put('F3', t, L[2]); b = BUR[pl]; s = (1 if not vo else .55) * (1.1 if asp else 1) * (.55 if endw or clus else 1)
                    if ty == 'c':
                        d = (52 if not vo else 34) * dr; fseg.append((t, t + d, FR['c'], .30 * (1 if not vo else .62), 6, 14)); 
                        if vo: put('av', t + 4, .12); put('av', t + d - 4, .3)
                        t += d
                    else: bl = {'p': 5, 't': 6, 'T': 6, 'k': 13}[pl]; fseg.append((t - 1, t + bl, b, .44 * s, 1, 6)); t += bl * .8
                    if asp and not (endw):
                        d = (58 if not vo else 52) * dr
                        if vo: put('av', t + 4, .5); put('av', t + d - 4, .72); put('rd', t + d * .5, 1.5); put('ah', t + 5, .5); put('ah', t + d * .7, .42); put('ah', t + d + 24, 0); put('dip', t + d * .4, -1.6)
                        else: put('av', t, 0); put('av', t + d - 10, 0.02); put('ah', t, .42); put('ah', t + 14, .75); put('ah', t + d - 12, .6); put('ah', t + d + 16, 0); put('dip', t + d, .5)
                        t += d
                    elif not vo:
                        d = {'p': 8, 't': 10, 'T': 8, 'k': 18, 'c': 4}[pl] * (1 if v or clus else 1.8); put('av', t, 0); put('ah', t + 2, .34); put('ah', t + d, .22); put('ah', t + d + 16, 0); t += d; put('av', t - 2, .05); put('dip', t + 10, .55)
                    else: put('av', t, .3)
                    if endw: put('av', t + 10, 0); t += 14
                    elif clus: put('av', t + 4, .35 if vo else 0.0)
                elif ty == 'n':
                    d = (66 if pl != 'T' else 48) * dr * (.85 if u['fw'] else 1) * (1.25 if endw else 1); f2 = {'p': 1080, 't': 1480, 'T': 1580, 'c': 2050, 'k': 2150}[pl] * C; Lp = loc(pl, pv)
                    put('F1', t, 270 * C); put('F1', t + d, 275 * C); put('F2', t, Lp[1] * .5 + f2 * .5); put('F2', t + d * .5, f2); put('F2', t + d, L[1] * .6 + f2 * .4); put('F3', t, 2350 * C); put('F3', t + d, 2350 * C)
                    put('nas', t - 28, 0.12); put('nas', t - 2, 1); put('nas', t + d, 1); put('nas', t + d + 34, 0.05); put('av', t + 6, .52); put('av', t + d - 5, .50); put('ah', t, 0); t += d; vis.append((w0, t, 'b' if pl == 'p' else 't'))
                    if endw: put('av', t + 26, 0); t += 26
                elif ty == 'r':
                    if pl == 'T': d = 26 * dr; put('F3', t + d / 2, 1950 * C); put('F2', t + d / 2, L[1]); put('F1', t + d / 2, 360 * C); put('av', t - 6, .75); put('av', t + d / 2, .22); put('av', t + d + 6, .75)
                    else: d = 24 * dr * (1 if v else 1.25); put('F1', t + d / 2, 400 * C); put('F2', t + d / 2, .5 * F[1] + 690 * C); put('F3', t + d / 2, 2350 * C); put('av', t - 6, .75); put('av', t + d / 2, .26); put('av', t + d + 6, .78)
                    if ini or (i and U[i - 1]['v'] == ''): put('F1', t - 20, 450 * C); 
                    if clus or endw: # छोटी सी खुली आवाज़
                        d += 24 * dr; put('F1', t + d - 6, 440 * C); put('F2', t + d - 6, 1380 * C); put('av', t + d - 6, .5)
                    if asp: put('ah', t + d, .4); put('ah', t + d + 40, 0); put('rd', t + d + 10, 1.3)
                    t += d; vis.append((w0, t, 't'))
                    if endw: put('av', t + 24, 0); t += 20
                elif ty in 'lvy':
                    d = {'l': 62, 'v': 56, 'y': 54}[ty] * dr * (.85 if u['fw'] else 1) * (1.2 if endw else 1); f = {'l': (360, .3 * F[1] + 950, 2620, .66), 'v': (340, .45 * F[1] + 430, 2250, .52), 'y': (300, 2130, 2800, .66)}[ty]; f = (f[0] * C, (f[1] if ty != 'l' else f[1]) * (C if ty == 'y' else 1.05 if fem else 1), f[2] * C, f[3])
                    for a in (.3, .72): put('F1', t + d * a, f[0]); put('F2', t + d * a, f[1]); put('F3', t + d * a, f[2]); put('av', t + d * a, f[3])
                    put('dip', t + d / 2, -.4); t += d; vis.append((w0, t, 'v' if ty == 'v' else 'l' if ty == 'l' else 'I'))
                    if endw: put('av', t + 34, 0); t += 30
                elif ty == 'f':
                    d = {'s': 96, 'S': 98, 'F': 82, 'x': 80}[pl] * dr * (.72 if vo else 1) * (.85 if clus or u['fw'] else 1) * (1.15 if endw else 1); Lp = loc(pl, pv)
                    for a, l in ((.12, Lp), (.9, L)): put('F1', t + d * a, l[0]); put('F2', t + d * a, l[1]); put('F3', t + d * a, l[2])
                    put('av', t - 6, .7 if not ini else 0); put('av', t + 12, .34 if vo else 0); put('av', t + d - 10, .34 if vo else 0); put('ah', t, 0)
                    if vo: put('avs', t, .2); put('avs', t + d * .5, .5); put('avs', t + d, 0); put('dip', t + d * .5, -.9)
                    else: put('dip', t + d, .4)
                    fseg.append((t - 6, t + d + 4, FR[pl], {'s': .16, 'S': .24, 'F': .28, 'x': .30}[pl] * (.55 if vo else 1), 26, 22)); t += d; vis.append((w0, t, 'v' if pl == 'F' else 's'))
                    if endw: t += 6
                elif ty == 'h':
                    d = 62 * dr * (.85 if u['fw'] else 1); G1 = pv; 
                    for a, l in ((.2, G1), (.85, F)): put('F1', t + d * a, l[0] * .97); put('F2', t + d * a, l[1]); put('F3', t + d * a, l[2])
                    put('av', t + d * .25, .18 if ini else .42); put('av', t + d * .7, .45); put('rd', t + d * .5, 1.5); put('ah', t + 2, .30); put('ah', t + d * .5, .62); put('ah', t + d + 18, 0); put('dip', t + d * .5, -1.5); t += d; vis.append((w0, t, 'h'))
                    if endw or clus: put('av', t + 20, 0 if endw else .5); t += 16 if endw else 0
            if not v: 
                if endw: put('ah', t, 0)
                continue
            if v == 'ri': put('F1', t + 12, 390 * C); put('F2', t + 12, 1500 * C); put('F3', t + 12, 2200 * C); put('av', t + 12, .3); t += 24
            vv = VW['i' if v == 'ri' else v]; d = vv[3] * dr; fin = i == lastv; wl = i == max([k for k in NV if U[k]['w'] == u['w']])
            if u['fw']: d *= .80
            if u['n'] > 2: d *= .92
            if wl and not fin and vv[3] > 100: d *= .84
            if fin: d *= {'.': 1.42, '?': 1.40, '!': 1.38, ',': 1.34, ';': 1.18, '~': 1.75}[pm]
            if nx and nx['c'] and nx['c'][0] in 'sc' and not nx['c'][2]: d *= .92
            d *= 1 + .05 * rg.standard_normal(); u['t0'] = t; u['t1'] = t + d; stress = not u['fw'] and (vv[3] > 100 or u['n'] == 1) and u['vi'] <= 1
            amp = {'A': 1., 'a': .95, 'E': .97, 'O': .95, 'e': .92, 'o': .92, 'i': .86, 'I': .84, 'u': .84, 'U': .82}['i' if v == 'ri' else v] * (1.06 if stress else .92) * (1 - .14 * i / len(U)); red = .16 if u['fw'] else .05 if vv[3] > 100 else .12; sch = VW['a']; tg = [vv[k] * (1 - red) + sch[k] * red for k in range(3)]; u['tg'] = tg
            hold = min(34 * dr, d * .36); e = max(d - 38 * dr, d * .62); g = {'e': (.96, 1.025), 'o': (.95, .97), 'E': (.95, 1.04), 'O': (.95, .97)}.get(v, (1, 1))
            put('F1', t + hold, tg[0]); put('F2', t + hold, tg[1]); put('F3', t + hold, tg[2]); put('F1', t + e, tg[0] * g[0]); put('F2', t + e, tg[1] * g[1]); put('F3', t + e, tg[2])
            if ini and not c: put('av', t - 16, 0)
            put('av', t + min(22, d * .3), amp); put('av', t + e, amp * .93); 
            if u['nz'] == 1 or (u['nz'] == 2 and not (nx and nx['c'] and nx['c'][0] in 'scn')): put('nas', t + 4, .15); put('nas', t + d * .4, .5); put('nas', t + d - 4, .62); put('nas', t + d + 26, 0)
            wt.setdefault(u['w'], []).append((t, t + d)); vis.append((t, t + d, v)); t += d
            if u['nz'] == 2 and nx and nx['c'] and nx['c'][0] in 'sc': # अनुस्वार = अगले व्यंजन की जगह वाली नाक
                pl = nx['c'][1]; dd = 52 * dr; f2 = {'p': 1080, 't': 1480, 'T': 1580, 'c': 2050, 'k': 2150}[pl] * C; put('nas', t - 34, .15); put('nas', t, 1); put('nas', t + dd, 1); put('nas', t + dd + 20, 0); put('F1', t + 8, 270 * C); put('F2', t + dd * .5, f2); put('F3', t + dd * .5, 2350 * C); put('av', t + 8, .5); put('av', t + dd - 4, .45); vis.append((t, t + dd, 'b' if pl == 'p' else 't')); t += dd
        # ---------- सुर: हर शब्द नीचे से ऊपर (हिंदी की चाल), वाक्य के अंत में गिरावट
        pe = t; ks = sorted(wt); cont = [k for k in ks if ws[k] not in KAM] or ks; grp = []
        for k in ks:
            if ws[k] in KAM and grp: grp[-1][1] = wt[k][-1]; grp[-1][3] = 1
            else: grp.append([wt[k], wt[k][-1], ws[k], 0])
        n = len(grp); rng = V['rng'] * (1.4 if pm == '!' else 1.15 if pm == '?' else .8 if pm == '~' else 1); base = (1.6 if pm == '!' else .6 if pm == '?' else -.6 if pm == '~' else 0) + (1.2 if pi == 0 else .5 * (P[pi - 1][1] in '.?!~')); wh = [j for j, q in enumerate(grp) if q[2] in SAWAL and not (j == 0 and q[2] == 'क्या' and n > 2)]; ds = 1.
        put_f = lambda tt, s: f0p.append((tt, s))
        for j, (sy, ls, w, cl) in enumerate(grp):
            dec = base + 1.6 - 3.4 * j / max(3, n); a = sy[0]; H = 4.0 * rng * ds * (1 + .16 * rg.standard_normal()); ds *= .86; foc = j in wh
            if foc: H *= 1.5
            lastg = j == n - 1
            if j == 0: put_f(a[0] - 30, dec - .4)
            if not lastg: put_f(a[0] + (a[1] - a[0]) * .35, dec - .5); put_f(ls[0] + (ls[1] - ls[0]) * .78, dec + H)
            else:
                e = ls[1]
                if pm == '?' and not wh: put_f(a[0] + 15, dec + .6); put_f(max(a[0] + 40, ls[0] + (e - ls[0]) * .15), dec - 1.6 * rng); put_f(e - 12, dec + 6.6 * rng)
                elif pm in ',;': put_f(a[0] + 20, dec - .6); put_f(ls[0] + (e - ls[0]) * .85, dec + (3.4 if pm == ',' else 2.4) * rng)
                elif pm == '~': put_f(a[0] + 20, dec + .8 * rng); put_f(e - 10, dec - 1.2)
                else:
                    m = a[0] + (a[1] - a[0]) * (.55 if len(sy) > 1 else .3); put_f(a[0] - 10, dec); put_f(m, dec + H * (.95 if not wh or foc else .4)); put_f(max(m + 40, ls[0] + (e - ls[0]) * .55), dec - 2.6 * rng); put_f(e, dec - 4.3 * rng)
        put('av', t + (46 if pm != ';' else 12), 0) if P[pi][1] != ';' or 1 else 0; put('rd', max(p0, t - 170), 0); put('rd', t, .55 if pm in '.~' else .2); put('rd', t + 50, 0); put('ah', t - 60, 0); put('ah', t + 16, .10 if pm in '.~' else .04); put('ah', t + 70, 0)
        gap = {'.': 330, '?': 340, '!': 300, ',': 190, ';': 60, '~': 420}[pm] / rate ** .5 * (1 + .12 * rg.standard_normal()); put('avs', t + 5, 0); t += 40; vis.append((t - 20, t + gap - 40, '_')); w_ = t; t += gap - 40; put('av', t - 14, 0)
        if pi + 1 < len(P) and gap > 230 and len(P[pi + 1][0]) > 4 and rg.random() < .7: # साँस लेना
            put('ah', w_ + 40, 0); put('ah', w_ + gap * .42, .085); put('ah', t - 40, .02); put('ah', t - 20, 0)
    if not vis: return None
    M = int(t + 120); X = np.arange(M, dtype=float)
    def tr(k, d, s):
        q = sorted(pts[k]);
        if not q: return np.full(M, float(d))
        x = np.array([a for a, _ in q]); y = np.array([b for _, b in q]); x = np.maximum.accumulate(x + np.arange(len(x)) * 1e-3); i = np.clip(np.searchsorted(x, X) - 1, 0, len(x) - 2) if len(x) > 1 else np.zeros(M, int)
        if len(x) == 1: return np.full(M, y[0])
        w = np.clip((X - x[i]) / np.maximum(1e-3, x[i + 1] - x[i]), 0, 1); w = .5 * w + .5 * (w * w * (3 - 2 * w)); return gaussian_filter1d(y[i] + (y[i + 1] - y[i]) * w, s, mode='nearest')
    F1, F2, F3 = tr('F1', 500, 7), tr('F2', 1500, 8), tr('F3', 2500, 9); av, avs, ah = np.clip(tr('av', 0, 4), 0, 2), np.clip(tr('avs', 0, 4), 0, 2), np.clip(tr('ah', 0, 5), 0, 2); nas = np.clip(tr('nas', 0, 7), 0, 1); rd = tr('rd', 0, 14); dip = tr('dip', 0, 9) if 0 else sum_dip(pts['dip'], M)
    slow = lambda s, a: gaussian_filter1d(rg.standard_normal(M + 8 * int(s)), s)[4 * int(s):4 * int(s) + M] * a * (2 * s * np.pi ** .5) ** .5
    q = sorted(f0p); x = np.array([a for a, _ in q]); y = np.array([b for _, b in q]); st = gaussian_filter1d(np.interp(X, x, y), 26, mode='nearest') + dip * .55 + slow(110, .32) + slow(28, .10) + V['old'] * .22 * np.sin(2 * np.pi * 5.1 * X / 1000 + slow(200, 2))
    f0 = V['f0'] * 2 ** (st / 12); f0 = np.clip(f0, V['f0'] * .62, V['f0'] * 2.1)
    Q = np.zeros((M, 24), np.float32); Q[:, 0] = f0; eff = np.clip((st + 1) / 7, -1, 1.4); Q[:, 1] = av * (1 + .07 * eff) * (1 + slow(40, .03)); Q[:, 2] = np.clip(V['rd'] + rd - .10 * eff + slow(60, .05) + (.25 * (av < .4)), .35, 2.7); breath = V['br'] * av; Q[:, 3] = ah * .30 + breath * .30
    f1 = np.maximum(F1 * sc, f0 * 1.02 if fem else 0) * (1 + slow(35, .008)); Q[:, 4] = f1; Q[:, 5] = np.maximum(F2 * sc * (1 + slow(35, .008)), f1 + 180); Q[:, 6] = np.maximum(F3 * sc * (1 + slow(35, .007)), Q[:, 5] + 260); Q[:, 7] = (3450 if not fem else 4050) * sc * (1 + slow(50, .010)); Q[:, 22] = (1030 if not fem else 1190) * sc
    asp = np.clip(ah, 0, 1); Q[:, 8] = 52 + 30 * nas + 170 * asp * (av < .5) + (18 if fem else 0) + .02 * F1; Q[:, 9] = 72 + 70 * nas + 60 * asp + .012 * F2; Q[:, 10] = 115 + 90 * nas + 40 * asp
    Q[:, 11] = 265 * (1.08 if fem else 1); Q[:, 12] = Q[:, 11] * (1 - nas) + nas * np.where(nas > .7, 760 + .22 * F2, 470) * 1.; Q[:, 12] = gaussian_filter1d(Q[:, 12], 8)
    for a, b, fr, g, ra, rb in fseg:
        a, b = int(max(0, a)), int(min(M, b + rb)); L = b - a
        if L < 2: continue
        e = np.ones(L); r = min(ra, L); e[:r] *= np.linspace(0, 1, r + 1)[1:]; r = min(rb, L); e[-r:] *= np.linspace(1, 0, r + 1)[1:] ** 1.3; m = g * e > Q[a:b, 13]; Q[a:b, 13] = np.maximum(Q[a:b, 13], g * e)
        k = 1.10 if fem else 1.
        for c, z in ((14, fr[0] * k * sc ** .6), (15, fr[1]), (16, fr[2]), (17, min(15000, fr[3] * k * sc ** .6)), (18, fr[4]), (19, fr[5])): Q[a:b, c][m] = z
    for c, z in ((14, 3000), (15, 1000), (17, 6000), (18, 2000)): Q[:, c][Q[:, c] == 0] = z
    Q[:, 20] = V['jit']; Q[:, 21] = V['shm'] + .10 * V['old'] * (rd > .2); Q[:, 23] = avs * .9
    N = int(M * FS / 1000); out = np.zeros(N, np.float32); G.gala(Q.ctypes.data_as(ctypes.c_void_p), M, ctypes.c_double(FS), out.ctypes.data_as(ctypes.c_void_p), N, ctypes.c_ulonglong(seed * 7919 + 13))
    info = dict(vis=vis, P=Q, M=M, f0=f0, av=av)
    return (out if raw else rang(out, V)), info
def sum_dip(q, M):
    o = np.zeros(M); X = np.arange(M)
    for a, b in q: lo, hi = int(max(0, a - 90)), int(min(M, a + 90)); o[lo:hi] += b * np.exp(-((X[lo:hi] - a) / 26) ** 2)
    return o
# औसत इंसानी आवाज़ का रंग (Byrne 1994, dB) और उससे मिलान
BY = {125: 57, 160: 59, 200: 61, 250: 61, 315: 60.0, 400: 62.1, 500: 62.1, 630: 60.5, 800: 57.3, 1000: 54.7, 1250: 53.5, 1600: 52.0, 2000: 49.2, 2500: 48.6, 3150: 47.3, 4000: 46.1, 5000: 44.9, 6300: 44.3, 8000: 43.4, 10000: 42.4}
_eq = {}
def barabar(V):
    k = (V['k'], V['sc'], V['f0'], V['rd'])
    if k in _eq: return _eq[k]
    from scipy.signal import welch, firwin2
    X = []
    for s, t in enumerate(['आ गई मेरी जान? बैठो, हवा अच्छी है। झिलमिल नगर में सात दीये थे।', 'हर दीया शहर की एक याद सँभालता था। एक-एक करके सब बुझ गए, और रंग भी चले गए।', 'पैर ज़मीन से बात करते हैं, बस सुनना आना चाहिए।', 'ये आम चखो। अगर मीठा न हो तो ठेला तुम्हारा।', 'चाय ठंडी हो जाए, गाड़ी नहीं होनी चाहिए।']): X.append(rang(bolo(t, V, s, raw=1)[0], V, raw_eq=1))
    f, p = welch(np.concatenate(X), FS, nperseg=8192); c = np.array(list(BY)); r = np.array([10 * np.log10(p[(f >= q / 2 ** (1 / 6)) & (f < q * 2 ** (1 / 6))].sum() + 1e-15) for q in c]) - np.array(list(BY.values())); r -= r[5:9].mean(); r[c < V['f0'] * .8] = 0; r = gaussian_filter1d(r, 1.0, mode='nearest'); g = np.clip(-r * .75, -8, 5)
    h = firwin2(1201, np.concatenate([[0], c, [13000, FS / 2]]) / (FS / 2), 10 ** (np.concatenate([[g[0]], g, [g[-1] - 1, g[-1] - 6]]) / 20)); _eq[k] = h; return h
# ---------- रंग: गूँज, बराबरी, गरमाहट
_ir = {}
def rang(x, V, room=.055, raw_eq=None):
    x = x / (np.abs(x).max() + 1e-9); sos = butter(2, 75 if V['k'] == 'm' else 110, 'hp', fs=FS, output='sos'); x = sosfilt(sos, x)
    # आवाज़ की बराबरी (धीमा कंप्रेसर)
    e = np.sqrt(np.maximum(1e-7, sosfilt(butter(1, 9, fs=FS, output='sos'), x * x))); ref = np.percentile(e, 88); g = np.where(e > ref * .12, (np.maximum(e, 1e-4) / ref) ** -.34, (.12) ** -.34); g = np.minimum(g, 2.1); x = x * g
    # शेल्फ़: निचला भरा, ऊपर खुला
    lo = sosfilt(butter(1, 260, fs=FS, output='sos'), x); hi = x - sosfilt(butter(1, 3200, fs=FS, output='sos'), x); x = x + lo * (-.22) + hi * V['tilt']
    if raw_eq is None: x = fftconvolve(x, barabar(V), mode='same')
    if 'ir' not in _ir: r = np.random.default_rng(5); n = int(.16 * FS); h = r.standard_normal(n) * np.exp(-np.arange(n) / (.032 * FS)); h[:int(.004 * FS)] = 0; h = sosfilt(butter(2, [250, 5200], 'bp', fs=FS, output='sos'), h); _ir['ir'] = h / np.sqrt((h * h).sum())
    x = x + room * fftconvolve(x, _ir['ir'])[:len(x)] * 3; e = np.sqrt((x * x).mean() / max(.05, (np.abs(x) > .02 * np.abs(x).max()).mean())); x = x * (.135 / e); x = np.tanh(x * 1.05) / 1.02; n = 300; x[:n] *= np.linspace(0, 1, n); x[-900:] *= np.linspace(1, 0, 900); return x.astype(np.float32)
# होंठ: 25 बार प्रति सेकंड, हर बार (खुलना 0-9, चौड़ाई 0-9)
HV = {'A': (9, 2), 'a': (6, 3), 'i': (3, 7), 'I': (3, 9), 'u': (2, 0), 'U': (2, 0), 'e': (5, 7), 'E': (7, 5), 'o': (5, 0), 'O': (7, 1), 'b': (0, 2), 't': (3, 4), 'v': (1, 2), 'l': (4, 4), 's': (2, 6), 'h': (5, 4), '_': (0, 3), 'ri': (3, 6)}
def honth(info):
    M = info['M']; o = np.zeros(M); w = np.full(M, 3.)
    for a, b, k in info['vis']: a, b = int(a), int(b); o[a:b] = HV[k][0]; w[a:b] = HV[k][1]
    o = gaussian_filter1d(o, 16); w = gaussian_filter1d(w, 30); i = np.arange(0, M, 40); return ''.join(str(int(round(min(9, max(0, o[j]))))) + str(int(round(min(9, max(0, w[j]))))) for j in i)
