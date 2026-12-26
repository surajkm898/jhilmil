# banao.py के बनाए टुकड़ों (कैश) को ../awaaz/*.mp3 और ../awaaz.js में भरना.
import subprocess, multiprocessing as mp, pickle, os, json, sys
from path import *; from bhar import saf, hh, O
from banao import naam, C
def ek(a):
    v, t, p = a
    if not saf(t.replace('{}', ' ')): return None
    f = naam(v, t)
    if os.path.exists(f): m, lip, d, c = pickle.load(open(f, 'rb')); return v, t, p, m, lip, d
    return v, t, p, None, '', 0
if __name__ == '__main__':
    P = {}; M = {}; nh = []; tot = cl = 0; LL = [(v, t, 'log_' + v if p == 'log2' else 'saathi' if p == 'log1' else p) for v, t, p in L]
    with mp.Pool(2) as pool:
        for r in pool.imap(ek, LL, 8):
            if not r: continue
            v, t, p, m, lip, d = r
            if m is None: nh.append((v, t, p)); continue
            key = hh(saf(t.replace('{}', ' ')) if t[0] != '@' else t); q = M.setdefault(v, {})
            if key in q: continue
            b = P.setdefault(p, bytearray()); q[key] = [p, len(b), len(m), lip]; b += m; tot += d; cl += 1
    for v in KAUN: M.setdefault(v, {})
    for f in os.listdir(O):
        if f[:4] in ('log_', 'saat', 'naam') or re.match(r'k\d', f): os.remove(O + f)
    N = sorted(P)
    for p in N: open(O + p + '.mp3', 'wb').write(P[p])
    for v in M:
        for k in M[v]: M[v][k][0] = N.index(M[v][k][0])
    open(O + '../awaaz.js', 'w', encoding='utf8').write('// पहले से बनी आवाज़ों की सूची (बोल इंजन): आवाज़ -> वाक्य -> [फ़ाइल, कहाँ से, कितना, होंठ]\nwindow.AWZ = ' + json.dumps({'f': N, 'n': [len(P[p]) for p in N], 'v': M}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(cl, 'आवाज़ें', round(tot / 60, 1), 'मिनट', {p: round(len(P[p]) / 1e6, 2) for p in N}, 'नहीं:', len(nh), [x for x in nh if x[2] != 'naam'][:12], {v for v, t, p in nh if p == 'naam'})
