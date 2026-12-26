# "बोल" इंजन: झिलमिल का अपना आवाज़ बनाने वाला. लिखावट -> भाव -> साँस, ठहराव -> बोली -> कमरा
# अंदर का दिमाग़ Supertonic 3 के खुले वज़न हैं (Supertone, OpenRAIL-M); चलाने का पूरा कोड यहीं लिखा है
import numpy as np, onnxruntime as ort, json, re, unicodedata, os
D = os.environ.get('BOL_MODEL', './lao/st/s3/'); SR = 44100; CH = 3072
_o = ort.SessionOptions(); _o.intra_op_num_threads = int(os.environ.get('BOL_T', '1')); _S = {k: ort.InferenceSession(D + k + '.int8.onnx', _o) for k in ('duration_predictor', 'text_encoder', 'vector_estimator', 'vocoder')}
IDX = np.fromfile(D + 'unicode_indexer.bin', np.int32); _v = np.fromfile(D + 'voice.bin', np.uint8); _h = np.frombuffer(_v[:48].tobytes(), np.int64); _f = np.frombuffer(_v[48:].tobytes(), np.float32)
TTL = _f[:_h[0] * _h[1] * _h[2]].reshape(_h[:3]); DP = _f[TTL.size:].reshape(_h[3:6])
def milao(d): s = sum(d.values()); return sum(TTL[k] * (w / s) for k, w in d.items())[None].astype(np.float32), sum(DP[k] * (w / s) for k, w in d.items())[None].astype(np.float32)
def ank(t, lang='hi'):
    t = unicodedata.normalize('NFKD', t.replace('।', '.').replace('…', '...')); t = re.sub(r'\s+', ' ', re.sub(r' ([,.!?])', r'\1', t)).strip()
    if not re.search(r'[.!?,]$', t): t += '.'
    return np.array([[IDX[ord(c)] for c in f'<{lang}>{t}</{lang}>' if ord(c) < 65536 and IDX[ord(c)] >= 0]], np.int64)
def avdhi(t, st, lang='hi'): ids = ank(t, lang); return _S['duration_predictor'].run(None, {'text_ids': ids, 'style_dp': st[1], 'text_mask': np.ones((1, 1, ids.shape[1]), np.float32)})[0].ravel()[0]
def bolo(t, st, speed=1.05, steps=10, seed=0, garmi=1.0, dur=None, lang='hi'):
    """garmi: शोर की मात्रा, ज़्यादा = ज़्यादा उतार-चढ़ाव"""
    ids = ank(t, lang); m = np.ones((1, 1, ids.shape[1]), np.float32); d = float(_S['duration_predictor'].run(None, {'text_ids': ids, 'style_dp': st[1], 'text_mask': m})[0].ravel()[0]) / speed if dur is None else dur
    e = _S['text_encoder'].run(None, {'text_ids': ids, 'style_ttl': st[0], 'text_mask': m})[0]; L = int(np.ceil(d * SR / CH)); x = (np.random.default_rng(seed).standard_normal((1, 144, L)) * garmi).astype(np.float32); lm = np.ones((1, 1, L), np.float32); T = np.array([steps], np.float32)
    for k in range(steps): x = _S['vector_estimator'].run(None, {'noisy_latent': x, 'text_emb': e, 'style_ttl': st[0], 'text_mask': m, 'latent_mask': lm, 'current_step': np.array([k], np.float32), 'total_step': T})[0]
    return _S['vocoder'].run(None, {'latent': x})[0].ravel()[:int(d * SR)].astype(np.float64)
# ---------- किरदार: आवाज़ों का मेल, गला (1 से ऊपर = छोटा गला), चाल, उम्र (0..1 = काँपती बूढ़ी आवाज़)
CAST = {'नानी': ({4: 1.}, .93, .88, .8), 'तारा': ({1: 1.}, 1.09, 1.04, 0), 'मीरा': ({2: 1.3, 4: -.3}, 1.13, 1.05, 0), 'रज़िया': ({2: 1.}, .98, .98, 0), 'चिंकी': ({0: 1.3, 4: -.3}, 1.20, 1.05, 0), 'कैप्टन अनाया': ({0: 1.}, .98, 1.08, 0), 'ज़ोया': ({4: 1.35, 2: -.35}, 1.10, 1.02, 0), 'नूरी': ({1: 1.3, 3: -.3}, .92, .93, .3), 'मैंf': ({0: .7, 1: .3}, 1.09, 1.03, 0),
 'f1': ({2: 1.35, 3: -.35}, 1.05, 1.05, 0), 'f2': ({1: .7, 2: .3}, 1.03, 1.08, 0), 'f3': ({0: 1.3, 4: -.3}, .90, .9, .7), 'b1': ({2: 1.3, 1: -.3}, 1.22, 1.02, 0), 'b2': ({0: .5, 4: .5}, 1.27, 1.02, 0),
 'कबीर': ({5: 1.}, 1.02, 1.04, 0), 'मैंm': ({8: 1.}, 1.04, 1.04, 0), 'राजन': ({7: 1.}, 1., 1.02, 0), 'विक्रम': ({6: 1.}, .97, 1., 0), 'देवा': ({9: 1.}, 1.01, .97, 0), 'भोलू': ({9: 1.3, 7: -.3}, .92, .96, 0), 'सूबेदार बलवंत': ({7: .5, 8: .5}, .90, 1.08, .15), 'जोसेफ़ चाचा': ({5: 1.3, 8: -.3}, .94, .9, .7),
 'm1': ({6: 1.3, 9: -.3}, 1.05, 1.06, 0), 'm2': ({5: .5, 9: .5}, 1.07, 1.08, 0), 'm3': ({8: 1.3, 6: -.3}, .92, .9, .75)}
# ---------- भाव: वाक्य पढ़कर तय होता है कि कैसे बोलना है -> (चाल, गला, गर्मी, ज़ोर)
def bhaav(t):
    v = [1., 1., 1., 1.]
    def l(a, b, c, d): v[0] *= a; v[1] *= b; v[2] *= c; v[3] *= d
    if re.search(r'श्श|धीरे|चुपके|फुसफुस|चुप रह|आवाज़ मत', t): l(.93, .985, .96, .78)
    elif re.search(r'भागो|जल्दी|बचाओ|पकड़ो|हटो|रुको!|संभल|ख़तरा|दौड़', t): l(1.07, 1.03, 1.05, 1.12)
    elif re.search(r'वाह|शाबाश|कमाल|मज़ा|जीत|मुबारक|हा हा|ही ही|अरे वाह', t): l(1.02, 1.03, 1.07, 1.06)
    elif re.search(r'काश|रो |रोई|रोया|बुझ|खो गय|खो द|अकेल|याद आ|नहीं रह|माफ़|दुख|डर लग', t): l(.92, .985, 1., .9)
    elif t.count('!') : l(1.02, 1.012, 1.04, 1.05)
    if t.count('...') + t.count('…') > 1: l(.96, 1., 1., .96)
    return v
def umra(x, sr, u, seed):
    """बुज़ुर्ग गला: सुर हल्का काँपता है और साँस थोड़ी टूटती है (समय को बहुत थोड़ा आगे-पीछे खींचकर)"""
    if u <= 0: return x
    n = len(x); r = np.random.default_rng(seed); t = np.arange(n) / sr; w = np.interp(t, np.arange(0, t[-1] + .4, .2), r.uniform(.4, 1., int((t[-1] + .4) / .2) + 1)[:len(np.arange(0, t[-1] + .4, .2))]); ph = 2 * np.pi * np.cumsum(5.1 + .5 * np.sin(2 * np.pi * .37 * t)) / sr
    y = np.interp(np.arange(n) + sr * u * .013 / (2 * np.pi * 5.1) * w * np.sin(ph), np.arange(n), x); return y * (1 - .10 * u * w * (.5 + .5 * np.sin(ph + 1.1)))
