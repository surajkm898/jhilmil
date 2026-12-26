# सारे वाक्य बोलकर ../awaaz/*.mp3 और ../awaaz.js बनाता है
import sys, os, json, subprocess, numpy as np, multiprocessing as mp, zlib
from path import *; from swar import bolo, FS, honth
O = '../../awaaz/'; os.makedirs(O, exist_ok=True)
def saf(t): return re.sub(r'\s+', ' ', re.sub(r'[^\u0900-\u097f?! ]', ' ', t)).strip()
def hh(t):
    h = 2166136261
    for c in t: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return np.base_repr(h, 36).lower()
def ek(a):
    v, t, p = a; s = t.replace('{}', ' ').replace('@', ''); s = re.sub(r'^[\s,।]+', '', s); s = re.sub(r'।\s*।', '।', s)
    if not saf(s): return None
    if t[0] == '@': s += ','
    x, i = bolo(s, V[v], zlib.crc32((v + t).encode()) % 100000)
    pcm = (np.clip(x, -1, 1) * 32700).astype(np.int16).tobytes(); m = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(FS), '-ac', '1', '-i', '-', '-ar', '32000', '-c:a', 'libmp3lame', '-b:a', '64k', '-reservoir', '0', '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=pcm, stdout=subprocess.PIPE).stdout
    return v, t, p, m, honth(i), len(x) / FS, float(np.abs(x).max()), bool(np.isfinite(x).all())
if __name__ == '__main__':
    P = {}; M = {}; bad = []; tot = 0; cl = 0
    LL = [(v, t, 'log_' + v if p == 'log2' else 'saathi' if p == 'log1' else p) for v, t, p in L]
    with mp.Pool(2) as pool:
        for r in pool.imap(ek, LL, 8):
            if not r: continue
            v, t, p, m, lip, d, pk, okk = r; b = P.setdefault(p, bytearray()); key = hh(saf(t.replace('{}', ' ')) if t[0] != '@' else t); q = M.setdefault(v, {})
            if key in q: bad.append(('dup', v, t)); continue
            q[key] = [p, len(b), len(m), lip]; b += m; tot += d; cl += 1
            if not okk or pk > .999 or d > 25: bad.append((v, t, pk, d))
    N = sorted(P); 
    for p in N: open(O + p + '.mp3', 'wb').write(P[p])
    for v in M:
        for k in M[v]: M[v][k][0] = N.index(M[v][k][0])
    open('../awaaz.js', 'w', encoding='utf8').write('// "स्वर" इंजन से पहले से बनी आवाज़ों की सूची: आवाज़ -> वाक्य -> [फ़ाइल, कहाँ से, कितना, होंठ]\nwindow.AWZ = ' + json.dumps({'f': N, 'n': [len(P[p]) for p in N], 'v': M}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(cl, 'आवाज़ें', round(tot / 60, 1), 'मिनट', {p: round(len(P[p]) / 1e6, 2) for p in N}, bad[:10], os.path.getsize('../awaaz.js'))
