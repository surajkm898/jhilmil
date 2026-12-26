# सारे डायलॉग बनाना: हर वाक्य के कई टेक, सुनकर सबसे साफ़ और सबसे ज़िंदा टेक चुनना. python3 banao.py <कौन सा> <कुल>
import sys, os, re, time, pickle, zlib, subprocess, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), './lao/st']
import injan as I, tez, pyworld as pw
from insaan import saaf, honth
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
from kokoro_onnx.tokenizer import Tokenizer
C = './lao/bol2/'; os.makedirs(C, exist_ok=True); OUT = 32000; TK = Tokenizer()
def naam(v, t): return C + '%08x_%08x.pk' % (zlib.crc32(v.encode()), zlib.crc32(saaf(t).encode() + (b'@' if t[0] == '@' else b'')))
def saja(x, sr, zor):
    """काट, आवाज़ का स्तर, और किनारे"""
    x = sosfiltfilt(butter(2, 75, 'hp', fs=sr, output='sos'), x); e = np.sqrt(gaussian_filter1d(x * x, .05 * sr) + 1e-9); ref = np.percentile(e, 90); x = x * np.minimum(1.6, (np.maximum(e, ref * .15) / ref) ** -.16); i = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max()); x = x[max(0, i[0] - int(.03 * sr)):i[-1] + int(.11 * sr)]
    # बहुत लंबी चुप्पी छोटी करो
    e = np.sqrt(gaussian_filter1d(x * x, .012 * sr)); q = e < .035 * np.percentile(e, 95); o = []; a = 0; k = 0; M = int(.42 * sr); d = np.flatnonzero(np.diff(np.concatenate([[0], q.astype(int), [0]])))
    for b, c in zip(d[::2], d[1::2]):
        if c - b > M and b > 0 and c < len(x): o.append(x[a:b + M // 2]); a = c - M // 2
    o.append(x[a:]); y = o[0]; F = int(.006 * sr)
    for z in o[1:]: y = np.concatenate([y[:-F], y[-F:] * np.linspace(1, 0, F) + z[:F] * np.linspace(0, 1, F), z[F:]])
    g = np.sqrt((y[np.abs(y) > .03 * np.abs(y).max()] ** 2).mean()); y = np.tanh(y / g * .1418 * (.55 + .45 * zor)) / 1.02; y[-700:] *= np.linspace(1, 0, 700); y[:200] *= np.linspace(0, 1, 200); return y
def ank(t, x, sr):
    """टेक के नंबर: ग़लत अक्षर, सपाट सुर, कटा हुआ आख़िर. कम = अच्छा"""
    g = tez.galti(t, tez.suno(x, sr)); y = resample_poly(x, 1, 2); f, _ = pw.dio(y, sr // 2, f0_floor=60, f0_ceil=600, frame_period=10); f = f[f > 0]; r = 12 * np.log2(np.percentile(f, 92) / np.percentile(f, 8)) if len(f) > 12 else 8; k = int(.02 * sr); kat = np.sqrt((x[-k:] ** 2).mean()) / (np.sqrt((x ** 2).mean()) + 1e-9)
    return 3 * max(0, g - .03) + .035 * max(0, 11 - r) + .03 * max(0, r - 19) + (.4 if kat > .35 else 0), g
chh_ = lambda s: s.startswith('ठीक हूँ, ठीक')  # बहुत छोटे दोहराव मॉडल से साफ़ नहीं निकलते
def bana(v, t, naam_, steps=8):
    d, sh, sp, u = I.CAST[v]; st = I.milao(d); s = saaf(t); b = I.bhaav(t) if not naam_ else [1, 1, 1, 1]; gl = sh * b[1]; s_ = '! '.join(['ठीक हूँ'] * 2) + '!' if chh_(s) else s; bol = s_ if re.search(r'[।.!?,…]$', s) else s + ('!' if naam_ else '।'); chh = len(s) < 16; best = None; N = 6 if chh else 5; sd = zlib.crc32((v + s).encode())
    D = float(I.avdhi(bol, st)) / (1.05 * sp * b[0]) * (1.07 if chh else 1); D = max(D, .42 + len(re.sub(r'[ ़्.,!?।…]', '', s)) / 13.5 / sp) * gl
    for k in range(N):
        x = I.bolo(bol, st, steps=steps, seed=sd + k, garmi=b[2], dur=D); x = resample_poly(x, 1000, int(round(1000 * gl))); n, g = ank(s, x, I.SR)
        if best is None or n < best[0]: best = (n, g, x, k)
        if best[0] < .17 or k and best[1] < .07 or k > 1 and best[1] < .13: break
    n, g, x, k = best; x = I.umra(x, I.SR, u, sd); x = saja(x, I.SR, b[3]); x = resample_poly(x, 320, 441)
    m = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(OUT), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-reservoir', '0', '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=(np.clip(x, -1, 1) * 32700).astype(np.int16).tobytes(), stdout=subprocess.PIPE).stdout
    f = naam(v, t); pickle.dump((m, honth(x, OUT, TK.phonemize(s, 'hi')), len(x) / OUT, g), open(f + '.t', 'wb')); os.replace(f + '.t', f); return g, k
if __name__ == '__main__':
    import path; w, n = int(sys.argv[1]), int(sys.argv[2]); L = []; seen = set()
    for q in path.L:
        if (q[0], q[1]) in seen or q[2] == 'naam' and q[0][:2] == 'मै' or not re.search('[\u0900-\u0963]', saaf(q[1])): continue
        seen.add((q[0], q[1])); L.append(q)
    L.sort(key=lambda q: (q[2][:1] != 'k', q[2] == 'naam', q[2] != 'log1')); t0 = time.time(); c = 0; G = []
    for i, (v, t, P) in enumerate(L):
        if i % n != w or os.path.exists(naam(v, t)): continue
        try: g, k = bana(v, t, P == "naam", 8 if P[0] == "k" else 6); G.append((g, k + 1))
        except Exception as e: print('x', v, t, repr(e)[:160], flush=True)
        c += 1
        if c % 10 == 0: print(i, len(L), round(time.time() - t0), 'ग़लती', round(np.mean([a for a, b in G]), 3), 'टेक', round(np.mean([b for a, b in G]), 1), flush=True)
    print('हो गया', flush=True)
