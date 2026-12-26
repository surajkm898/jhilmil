# इंसान जैसी आवाज़: खुला मॉडल Kokoro (Apache 2.0) से हर वाक्य, हर किरदार की अपनी मिली-जुली आवाज़. हर टुकड़ा कैश होता है
import sys, os, json, zlib, subprocess, numpy as np, re, pickle, time
sys.path.insert(0, './lao'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
C = './lao/bol/'; os.makedirs(C, exist_ok=True)
A = dict
CAST = {'नानी': (A(hf_beta=.55, bf_emma=.45), .87, .95), 'तारा': (A(hf_alpha=.55, af_bella=.45), 1.05, 1.06), 'मीरा': (A(hf_alpha=.6, af_sarah=.4), 1.1, 1.03), 'रज़िया': (A(hf_beta=.55, af_kore=.45), .95, 1.), 'चिंकी': (A(hf_alpha=.55, jf_alpha=.45), 1.08, 1.08), 'कैप्टन अनाया': (A(hf_beta=.55, af_sarah=.45), 1.02, 1.), 'ज़ोया': (A(hf_alpha=.6, af_nicole=.4), 1., 1.), 'मैंf': (A(hf_alpha=.6, af_heart=.4), 1., 1.03),
 'नूरी': (A(hf_beta=.6, bf_isabella=.4), .9, .97),
 'कबीर': (A(hm_omega=.55, bm_george=.45), 1., 1.02), 'भोलू': (A(hm_omega=.6, am_santa=.4), .87, .92), 'राजन': (A(hm_omega=.55, am_michael=.45), 1.03, 1.), 'देवा': (A(hm_omega=.55, am_onyx=.45), .92, .97), 'विक्रम': (A(hm_psi=.6, bm_lewis=.4), .97, .96), 'सूबेदार बलवंत': (A(hm_psi=.6, am_fenrir=.4), 1.05, 1.), 'जोसेफ़ चाचा': (A(hm_omega=.55, bm_lewis=.45), .86, .94), 'मैंm': (A(hm_psi=.65, am_michael=.35), 1.03, 1.04),
 'f1': (A(hf_alpha=1.), 1.04, 1.), 'f2': (A(hf_beta=.6, if_sara=.4), 1.06, 1.05), 'f3': (A(hf_beta=.6, af_kore=.4), .87, .95), 'm1': (A(hm_psi=1.), 1.04, 1.), 'm2': (A(hm_omega=.6, am_puck=.4), 1.08, 1.06), 'm3': (A(hm_omega=.6, am_santa=.4), .88, .94), 'b1': (A(hf_alpha=.55, jf_alpha=.45), 1., 1.24), 'b2': (A(hf_beta=.55, jf_alpha=.45), 1., 1.27)}
def saaf(t): t = t.replace('{}', ' ').replace('@', '').replace('*', ' '); t = re.sub(r'^[\s,।]+', '', t); t = re.sub(r'।\s*।', '।', t); return re.sub(r'\s+', ' ', t).strip()
def naam(v, t): return C + '%08x_%08x.pk' % (zlib.crc32(v.encode()), zlib.crc32(saaf(t).encode() + (b'@' if t[0] == '@' else b'')))
VOW = {'a': (8, 3), 'aː': (9, 2), 'ʌ': (6, 3), 'ə': (5, 3), 'i': (3, 8), 'iː': (3, 9), 'ɪ': (3, 7), 'u': (2, 0), 'uː': (2, 0), 'ʊ': (2, 1), 'e': (5, 7), 'eː': (5, 7), 'ɛ': (7, 5), 'o': (5, 0), 'oː': (5, 0), 'ɔ': (7, 1), 'æ': (7, 5)}
def honth(x, sr, p):
    n = int(len(x) / sr / .04) + 1; e = np.sqrt(np.maximum(0, gaussian_filter1d(x * x, .016 * sr))); e = e[np.minimum(len(e) - 1, (np.arange(n) * .04 * sr).astype(int))]; e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1.15) ** .7; S = []
    for c in re.findall(r'[aʌəiɪuʊeɛoɔæ]ː?|[pbmfʋvtdʈɖnɳszʃɟcʰrɾɽljkɡŋhɦ]|[ ,.!?।]', p): S.append(VOW[c] + (3 if 'ː' in c else 2,) if c in VOW else (0, 2, 1.3) if c in 'pbm' else (1, 2, 1) if c in 'fʋv' else (4, 4, .4) if c in 'h ' else (0, 3, 2.) if c in ',.!?।' else (3, 4, 1))
    if not S: S = [(5, 3, 1)]
    act = e > .10; cum = np.cumsum(act * 1.); cum /= max(1, cum[-1]); w = np.cumsum([s[2] for s in S]); w = w / w[-1]; o = []
    for k in range(n): s = S[min(len(S) - 1, int(np.searchsorted(w, cum[k])))]; o.append((min(9, s[0] * min(1.1, e[k] * 1.15)) if act[k] else 0, s[1] if act[k] else 3))
    return ''.join(f'{int(round(a))}{int(round(b))}' for a, b in o)
def bana(K2, styles, v, t):
    d, sp, sh = CAST[v]; s = saaf(t); st = styles.setdefault(v, K2.mix(d)); p = K2.ph(s).replace('ʌi', 'ʌiː').replace('iːː', 'iː'); best = None
    for k in range(3 if len(s) > 14 and t[0] != '@' else 1):
        x, sr = K2.bolo(s, st if k == 0 else K2.mix({q: (w * (2.2 if k == 1 else 5) if q[0] == 'h' else w) for q, w in d.items()}), sp / sh, p)
        if len(s) <= 14 or 'log' in PK: best = (0, x, sr); break
        c = SUN.cer(s, SUN.suno(x, sr)); 
        if best is None or c < best[0]: best = (c, x, sr)
        if c < .34: break
    c, x, sr = best; r = int(round(sh * 100)); x = resample_poly(x, 100, r) if r != 100 else x
    x = sosfiltfilt(butter(2, 70, 'hp', fs=sr, output='sos'), x); e = np.sqrt(gaussian_filter1d(x * x, .05 * sr) + 1e-9); ref = np.percentile(e, 90); x = x * np.minimum(1.8, (np.maximum(e, ref * .15) / ref) ** -.22); a = np.abs(x) > .02 * np.abs(x).max(); i = np.flatnonzero(a); x = x[max(0, i[0] - int(.03 * sr)):i[-1] + int(.10 * sr)]; g = np.sqrt((x[np.abs(x) > .03 * np.abs(x).max()] ** 2).mean()); x = np.tanh(x / g * .135 * 1.05) / 1.02; x[-600:] *= np.linspace(1, 0, 600)
    m = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-reservoir', '0', '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=(np.clip(x, -1, 1) * 32700).astype(np.int16).tobytes(), stdout=subprocess.PIPE).stdout
    pickle.dump((m, honth(x, sr, p), len(x) / sr, c), open(naam(v, t) + '.t', 'wb')); os.replace(naam(v, t) + '.t', naam(v, t))
if __name__ == '__main__':
    import path; import k2 as K2, sun as SUN
    w, n = int(sys.argv[1]), int(sys.argv[2]); HL = {'f2': 'f1', 'm2': 'm1', 'b2': 'b1'}; S1 = {(q[0], q[1]) for q in path.L}; L = sorted([q for q in path.L if not (q[0] in HL and (HL[q[0]], q[1]) in S1) and not (q[2] == 'naam' and q[0][:2] == 'मै')], key=lambda q: (q[2][:1] != 'k', q[2] != 'log1', q[2] == 'naam')); st = {}; t0 = time.time(); k = 0
    for i, (v, t, PK) in enumerate(L):
        if i % n != w or not re.search('[\u0900-\u0963]', saaf(t)) or os.path.exists(naam(v, t)): continue
        try: bana(K2, st, v, t)
        except Exception as e: print('x', v, t, repr(e)[:120], flush=True)
        k += 1
        if k % 25 == 0: print(i, len(L), round(time.time() - t0), flush=True)
    print('हो गया', flush=True)
