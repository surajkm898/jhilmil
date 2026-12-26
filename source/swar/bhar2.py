# insaan.py के बनाए टुकड़ों (कैश) को ../awaaz/*.mp3 और ../awaaz.js में भरना. f2/m2/b2 वही वाक्य हल्की अलग आवाज़ में
import subprocess, multiprocessing as mp, pickle, os, json, sys
from path import *; from bhar import saf, hh, O
from insaan import naam
HL = {'f2': ('f1', 1.075), 'm2': ('m1', 1.07), 'b2': ('b1', .93)}
def ek(a):
    v, t, p = a
    if not saf(t.replace('{}', ' ')): return None
    f = naam(v, t)
    if os.path.exists(f): m, lip, d, c = pickle.load(open(f, 'rb')); return v, t, p, m, lip, d
    if v in HL and os.path.exists(naam(HL[v][0], t)):
        m, lip, d, c = pickle.load(open(naam(HL[v][0], t), 'rb')); k = HL[v][1]; m = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-af', f'asetrate={int(24000 * k)},aresample=24000', '-c:a', 'libmp3lame', '-b:a', '64k', '-reservoir', '0', '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=m, stdout=subprocess.PIPE).stdout
        n = len(lip) // 2; q = max(1, int(n / k)); return v, t, p, m, ''.join(lip[2 * min(n - 1, int(i * k)):][:2] for i in range(q)), d / k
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
    open(O + '../awaaz.js', 'w', encoding='utf8').write('// पहले से बनी आवाज़ों की सूची (Kokoro, Apache 2.0): आवाज़ -> वाक्य -> [फ़ाइल, कहाँ से, कितना, होंठ]\nwindow.AWZ = ' + json.dumps({'f': N, 'n': [len(P[p]) for p in N], 'v': M}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(cl, 'आवाज़ें', round(tot / 60, 1), 'मिनट', {p: round(len(P[p]) / 1e6, 2) for p in N}, 'नहीं:', len(nh), [x for x in nh if x[2] != 'naam'][:12], {v for v, t, p in nh if p == 'naam'})
