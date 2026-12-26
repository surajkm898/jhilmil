# असली बजाए हुए साज़ (VCSL, CC0): dhun.py के गणित वाले साज़ों की जगह. संगीत का हर सुर अब रिकॉर्डिंग है
import numpy as np, glob, os, subprocess, re
from scipy.signal import resample, butter, sosfiltfilt, resample_poly
from scipy.ndimage import gaussian_filter1d
V = './lao/sound/src/VCSL/'; SR = 44100; RG = np.random.default_rng(7)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ar', '44100', '-ac', '1', '-f', 'f32le', '-'], stdout=subprocess.PIPE).stdout, np.float32).astype(float)
def shuru(x, th=.02): e = np.sqrt(gaussian_filter1d(x * x, .002 * SR)); k = np.flatnonzero(e > th * e.max()); return x[max(0, k[0] - int(.004 * SR)):]
def sur(x, lo=50, hi=1800): # सुर नापना (FFT + autocorrelation)
    a = int(.12 * SR); y = x[a:a + int(.5 * SR)]; 
    if len(y) < 4000: y = x[:int(.4 * SR)]
    y = y * np.hanning(len(y)); n = 1 << 17; S = np.abs(np.fft.rfft(y, n)) ** 2; r = np.fft.irfft(S)[:SR // lo]; d = np.arange(len(r)); w = len(y) / np.maximum(1, len(y) - d); r = r * w; m = r[SR // hi:].max(); i = SR // hi
    while i < len(r) - 1 and not (r[i] > .86 * m and r[i] >= r[i - 1] and r[i] >= r[i + 1]): i += 1
    a, b, c = r[i - 1], r[i], r[i + 1] if i + 1 < len(r) else r[i]; return SR / (i + .5 * (a - c) / (a - 2 * b + c + 1e-12))
NT = {n: i for i, n in enumerate(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'))}; _B = {}
def bank(k, d, pat, lo=50, hi=1800): # [(Hz, नमूना)]
    if k in _B: return _B[k]
    o = []
    for f in sorted(glob.glob(glob.escape(V + d) + '/**/*.wav', recursive=True)):
        n = os.path.basename(f)
        if not re.search(pat, n): continue
        x = shuru(rd(f)); m = re.search(r'(?:^|_)([A-G]#?)(\d)(?:_|\b)', n); g = 440 * 2 ** ((NT[m[1]] + 12 * (int(m[2]) + 2) - 69) / 12); h = sur(x, lo, hi); q = np.log2(h / g) * 12; k_ = round(q / 12) * 12; h2 = h if abs(q - k_) < 1.2 else g * 2 ** (k_ / 12); o.append((h2, x / (np.abs(x).max() + 1e-9)))
    o.sort(key=lambda a: a[0]); _B[k] = o; return o
def tan_(x, r): # r गुना ऊँचा सुर
    if abs(r - 1) < 1e-4: return x
    n = int(len(x) / r); return np.interp(np.arange(n) * r, np.arange(len(x)), x)
def le(B, f): h, x = min(B, key=lambda a: abs(np.log2(a[0] / f))); return tan_(x, f / h)
def kato(x, d, rel=.12): n = min(len(x), int((d + rel) * SR)); x = x[:n].copy(); m = min(n, int(rel * SR)); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x
def flt(x, k, f): return sosfiltfilt(butter(1, f, k, fs=SR, output='sos'), x)
def sitar(f, d, g=1., mind=0.): x = kato(le(bank('ss', 'Chordophones/Composite Chordophones/Strumstick', r'Finger.*vl[23]'), f), d, .25); y = kato(le(bank('dt', 'Chordophones/Zithers/Dan Tranh', r'^[A-G]#?\d_f_'), f), d, .25); n = max(len(x), len(y)); return (np.pad(x, (0, n - len(x))) * .35 + np.pad(y, (0, n - len(y))) * .65) * g * .55
def tanpura(f, d, g=1.): return flt(kato(le(bank('ss', 'Chordophones/Composite Chordophones/Strumstick', r'Finger.*vl[23]'), f), d, .9), 'lp', 2600) * g * .30
def santoor(f, d=1.6, g=1.): x = le(bank('ps', 'Chordophones/Zithers/Psaltery, Bowed and Plucked', r'Pluck'), f); y = le(bank('dm', 'Chordophones/Zithers/Dan Tranh', r'^[A-G]#?\d_mf_'), f); x, y = kato(x, d, .3), kato(y, d, .3); n = max(len(x), len(y)); return (np.pad(x, (0, n - len(x))) * .6 + np.pad(y, (0, n - len(y))) * .4) * g * .42
def bansuri(L, bpm=60, vib=5.1): # असली बाँसुरी जैसी लकड़ी की फ़्लूट (बैरोक टेनर और आल्टो)
    B = bank('fl', 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder', r'SusVib') + bank('fa', 'Aerophones/Edge-blown Aerophones/Baroque Alto Recorder', r'SusVib'); e = max(a + d for a, d, _ in L) + .5; o = np.zeros(int(e * SR)); K = sorted(L); 
    for i, (a, d, h) in enumerate(K):
        x = le(B, h); n = int((d + .16) * SR)
        if len(x) < n: # लंबा सुर: बीच का हिस्सा मुलायम जोड़ से दोहराओ
            s, t = int(.35 * len(x)), int(.75 * len(x)); m = int(.12 * SR); seg = x[s:t]
            while len(x) < n and len(seg) > 2 * m: q = np.linspace(0, 1, m); y = x[:t]; x = np.concatenate([y[:-m], y[-m:] * np.cos(q * np.pi / 2) + seg[:m] * np.sin(q * np.pi / 2), seg[m:]]); t = len(x)
        x = x[:n].copy(); jud = i and a - (K[i - 1][0] + K[i - 1][1]) < .06; A = int((.05 if jud else .03) * SR); x[:A] *= np.linspace(0, 1, A); R_ = min(len(x), int(.16 * SR)); x[-R_:] *= np.linspace(1, 0, R_) ** 1.4; p = int(a * SR); m = min(len(x), len(o) - p); o[p:p + m] += x[:m]
    return flt(o, 'lp', 4200) * .42
def taar(M_, d, g=1., cut=2600, att=.45, st=6): # हार्प के तार + काँच के प्यालों की गूँज
    H = bank('hp', 'Chordophones/Composite Chordophones/Folk Harp', r'_v2_'); W = bank('wg', 'Idiophones/Friction Idiophones/Wine Glasses', r'[Mm]ain'); BW = bank('bw', 'Chordophones/Zithers/Psaltery, Bowed and Plucked', r'LongBow'); n = int((d + .5) * SR); o = np.zeros((2, n))
    for i, m in enumerate(M_):
        f = 440 * 2 ** ((m - 69) / 12); pn = .2 + .6 * (i % 3) / 2; x = kato(le(H, f), d, .5); a = int(.035 * i * SR * (att > .1)); k = min(len(x), n - a); o[0, a:a + k] += x[:k] * (1 - pn) * .9; o[1, a:a + k] += x[:k] * pn * .9
        fb = f * (2 if f < 200 else 1); y = le(BW, fb); r = int(np.ceil(n / max(1, len(y)))); 
        if r > 1: z = np.zeros(n + len(y)); hop = int(len(y) * .6); wn = np.sin(np.linspace(0, np.pi, len(y))) ** .8; [z.__setitem__(slice(p, p + len(y)), z[p:p + len(y)] + y * wn) for p in range(0, n, hop)]; y = z[:n]
        y = flt(y[:n], 'lp', min(cut, 2400)); e = np.minimum(1, np.arange(n) / SR / max(.08, att)) * np.clip((n / SR - np.arange(n) / SR) / .45, 0, 1); o[0] += y * e * pn * .22; o[1] += y * e * (1 - pn) * .22
    return o * g * .30 / max(1, len(M_) ** .5)
def hornm(m, d, g=1.): return kato(flt(le(bank('bw', 'Chordophones/Zithers/Psaltery, Bowed and Plucked', r'LongBow'), 440 * 2 ** ((m - 69) / 12)), 'lp', 3000), d, .15) * g * .22
_H = {}
def hit(k, d, pat, i=None):
    if k not in _H: _H[k] = [(lambda x: x / np.abs(x).max())(shuru(rd(f), .03)) for f in sorted(glob.glob(glob.escape(V + d) + '/**/*.wav', recursive=True)) if re.search(pat, os.path.basename(f))]; assert _H[k], (k, pat)
    L = _H[k]; return L[RG.integers(len(L)) if i is None else i % len(L)]
MB = 'Membranophones/Struck Membranophones/'; IB = 'Idiophones/Struck Idiophones/'
def taiko(f=58, g=1., d=1.5): return kato(tan_(hit('bd', MB + 'Bass Drum 1', r'v[57]'), np.clip(f / 58, .75, 1.5)), d, .3) * g * .75
def dholak(k, g=1.): x = {'D': lambda: hit('fd', MB + 'Frame Drum', r'HDrumL_Hit_v3'), 't': lambda: hit('d2', MB + 'Darbuka', r'Darbuka_2_hit_vl2'), 'k': lambda: hit('d4', MB + 'Darbuka', r'Darbuka_4_hit_vl2')}[k](); return kato(x, .45, .12) * g * (.62 if k == 'D' else .45)
def manjira(g=1., d=.5, o=1): return kato(hit('fc', IB + 'Finger Cymbals', '.'), max(.10, d), .15) * g * .22
def ghungroo(g=1.): return kato(hit('sb', IB + 'Sleigh Bells', 'Hit|hit'), .3, .12) * g * .3
def tali(g=1.): return kato(hit('cl', IB + 'Claps', 'Clap_rr'), .3, .08) * g * .6
def ghant(f, d=3.): return kato(le(bank('tb', IB + 'Tubular Bells 1', r'_ff|_f_|fff', 90, 900), f), d, .6)
def chime(f, d=2.): return kato(le(bank('hc', IB + 'Hand Chimes', 'main', 90, 1800), f), d, .4)
if __name__ == '__main__':
    for k, d, p in (('ss', 'Chordophones/Composite Chordophones/Strumstick', r'Finger.*vl[23]'), ('dt', 'Chordophones/Zithers/Dan Tranh', r'^[A-G]#?\d_f_'), ('ps', 'Chordophones/Zithers/Psaltery, Bowed and Plucked', r'Pluck'), ('fl', 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder', r'SusVib'), ('fa', 'Aerophones/Edge-blown Aerophones/Baroque Alto Recorder', r'SusVib'), ('hp', 'Chordophones/Composite Chordophones/Folk Harp', r'_v2_'), ('tb', IB + 'Tubular Bells 1', r'_ff|_f_|fff'), ('hc', IB + 'Hand Chimes', 'main')): b = bank(k, d, p); print(k, len(b), [(round(12 * np.log2(h / 440) + 69, 1), round(len(x) / SR, 1)) for h, x in b])
