# असली रिकॉर्डिंग (सब CC0 या CC BY): dhun.py के बनाए साउंड की जगह. स्रोत: SOUND_CREDITS.md
import subprocess, glob, json, os, numpy as np, fnmatch
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
Q = './lao/sound/src/'; SR = 44100; CR = {}; ESC = json.load(open('./lao/sound/tools/esc_ok.json'))
def rd(p, ch=1): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ar', '44100', '-ac', str(ch), '-f', 'f32le', '-'], stdout=subprocess.PIPE).stdout, np.float32).astype(float); return x if ch == 1 else x.reshape(-1, ch).T
def flt(x, k, f): return sosfiltfilt(butter(2, f, k, fs=SR, output='sos'), x)
AN = {}
for l in open(Q + 'antum/sources.md', encoding='utf8'):
    if l.startswith('|'):
        c = [z.strip() for z in l.strip().strip('|').split('|')]
        if len(c) > 2: AN[c[0].split(']')[0].split('[2-4')[0].strip('[*').rstrip('*. [')] = (c[1], c[2])
def an(pat):
    o = []
    for f in sorted(glob.glob(Q + f'antum/sounds/sounds_{pat}.ogg')):
        n = os.path.basename(f)[7:-4]; k = next((q for q in sorted(AN, key=len, reverse=True) if q and (n.startswith(q) or n.replace('node_', '').startswith(q))), None); lic = AN[k] if k else ('?', '?')
        if 'SA' in lic[1] or not lic[1].startswith('CC'): print('छोड़ा', n, lic); continue
        CR[n] = (*lic, 'AntumDeluge/mod_sounds'); o.append(rd(f))
    return o
def esc(cat, *t):
    o = []
    for w in t:
        q = next((e for e in ESC if e['cat'] == cat and w.lower() in e['title'].lower()), None)
        if not q: print('नहीं मिला', cat, w); continue
        x = rd(Q + 'ESC-50/audio/' + q['file']); nzr = np.flatnonzero(np.abs(x) > 1e-4); CR[q['title']] = (q['author'], q['lic'], q['url']); o.append(x[:nzr[-1]] if len(nzr) else x)
    return o
def amb(f): return rd(Q + 'ambience/sounds/' + f)
def saaf(x, hp=60, top=.012, mx=3., pre=.01, tail=.18):
    x = flt(x, 'hp', hp); e = np.sqrt(gaussian_filter1d(x * x, .006 * SR)); k = np.flatnonzero(e > top * e.max() * 3); a, b = max(0, k[0] - int(pre * SR)), min(len(x), k[-1] + int(tail * SR)); x = x[a:b][:int(mx * SR)].copy(); n = min(len(x) // 3, int(.12 * SR)); x[-n:] *= np.linspace(1, 0, n); x[:60] *= np.linspace(0, 1, 60); return x / (np.abs(x).max() + 1e-9)
def tukde(x, gap=.25, L=.38, thr=.28, n=6, hp=70): # लगातार आवाज़ में से एक-एक चोट अलग
    x = flt(x, 'hp', hp); e = np.sqrt(gaussian_filter1d(x * x, .004 * SR)); m = e.max(); o = []; i = int(.02 * SR)
    while i < len(x) - int(L * SR) and len(o) < 40:
        if e[i] > thr * m and e[i] > 2.2 * e[max(0, i - int(.03 * SR))]:
            s = x[i - int(.012 * SR):i + int(L * SR)].copy(); s[:80] *= np.linspace(0, 1, 80); k = int(.14 * SR); s[-k:] *= np.linspace(1, 0, k); o.append(s / np.abs(s).max()); i += int(gap * SR)
        i += 60
    o.sort(key=lambda s: -np.abs(s[:int(.05 * SR)]).mean()); return o[:n]
def jod(L, xf=1.2, gain=True): # कई टुकड़े मुलायम जोड़ से एक गोल लंबी आवाज़
    n = int(xf * SR); L = [l / (np.sqrt((l * l).mean()) + 1e-9) * .1 if gain else l for l in L]; tot = sum(len(l) - n for l in L); o = np.zeros(tot); at = 0; w = np.sin(np.linspace(0, np.pi / 2, n))
    for l in L: l = l.copy(); l[:n] *= w; l[-n:] *= w[::-1]; ix = (np.arange(len(l)) + at) % tot; np.add.at(o, ix, l); at += len(l) - n
    return o, tot / SR
def lagao(S, rakh):
    R = lambda n, L, p=.85, **k: L and rakh(n, *[saaf(x, **k) for x in L], p=p); T = lambda n, L, p=.7: L and rakh(n, *L, p=p)
    pv = [tukde(x, .28) for x in esc('footsteps', 'sfalt', 'Walking on pavement')]; T('q_patthar', [saaf(x, mx=.4) for x in an('node_step_hard*')] + sum(pv, [])[:5]); T('q_sadak', pv[0][:7] if pv else []); T('q_ghaas', sum([tukde(x, .3, .42, .2) for x in esc('footsteps', 'long grass', 'Fotsteg i p')], [])[:7], .6); T('q_ret', [saaf(x, mx=.5) for x in an('node_step_sand*')]); T('q_lakdi', sum([tukde(x, .3) for x in esc('footsteps', 'footsteps on wood', 'Footsteps - Wood')], [])[:7]); T('q_paani', [saaf(x, mx=.6) for x in an('node_step_water*')]); T('q_barf', [saaf(x, mx=.5) for x in an('node_step_snow*')], .6); T('q_bajri', sum([tukde(x, .28) for x in esc('footsteps', 'gravel pavement', 'grus.wav')], [])[:6])
    R('khulo', an('door_open') + an('door_creak'), .7, mx=2.2); R('band', an('door_close*'), .7, mx=1.4); R('chhapak', [amb('big_splash.ogg')] + esc('water_drops', 'Water splash 1', 'Water splash 2', 'Water splash 6'), .85, mx=1.8); CR['big_splash'] = ('qubodup', 'CC0', 'freesound 442773')
    R('jan0', an('cow_moo*') + esc('cow', 'Cow.wav', 'Mooing cow'), mx=2.6); R('jan1', an('dog_bark') + esc('dog', 'Dog Bark 4', 'Big_dog_bark', 'rose_bark', 'Dog Barks.wav'), mx=1.6); R('jan2', an('goat_bleat*'), mx=1.6); R('jan3', an('elephant_trumpet'), .95, mx=3.5); R('jan5', an('peacock*'), .7, mx=2.4); R('jan7', an('camel*'), mx=2.4); R('jan8', an('horse_neigh*') + an('horse_snort*'), mx=2.4); R('jan9', an('tiger_roar*') + an('tiger_snarl*'), .95, mx=2.6); R('jan10', an('monkey*'), .7, mx=1.8); R('jan11', an('cat_meow') + esc('cat', 'cat meow 01', 'Cat Wants Food', 'Hungry cats'), .55, mx=1.6)
    b = an('bird_*') + an('canary*'); R('gaur', b, .35, mx=2.2); R('bulbul', esc('chirping_birds', 'Wren and other', 'Song thrush', 'bird chirps', 'Sylvia communis'), .32, mx=3.2); R('tota', an('parrot*'), .45, mx=1.6); R('kabu', an('pigeon'), .5, mx=2.6); R('ullu', an('owl_hoot'), .6, mx=3.); R('mendhak', an('frog') + esc('frog', 'tree frog', 'Water frogs'), .45, mx=2.2); R('kauwa', an('crow_caw') + esc('crow', 'Crow.WAV', 'crow 1'), .45, mx=2.2); R('murga', an('rooster') + esc('rooster', 'Cock-a-doodle', 'Rooster_Mono'), .6, mx=2.8)
    R('hansi', esc('laughing', 'Child Laughing', 'FemaleLaughing', 'Laughing Man', 'girl-laugh', 'laugh5_woman'), .6, mx=2.6); R('taali', esc('clapping', 'audience clapping 02', 'Small Crowd Clapping', 'applause'), .75, mx=3.2, top=.004); R('garaj', an('thunder*') + esc('thunderstorm', '20120720Thunder', 'Thunder.wav'), .95, mx=7, hp=25, tail=.6); R('goli', an('rifle_fire_0[134]'), .9, mx=1.6, hp=40); R('phoota', an('explosion_0*'), .95, mx=2.6, hp=30); R('siti', an('whistle'), .5, mx=1.2); R('phenko', an('woosh*'), .5, mx=.8); R('patakha', an('fireworks_pop*') + an('explosion_distant*'), .75, mx=2.2, hp=40); R('moti', an('coin'), .4, mx=1.); R('saikil', an('bicycle_bell'), .45, mx=1.6); R('loha', an('node_dug_metal*') + an('node_dig_metal'), .5, mx=1.2); R('matka', an('node_dug_glass*'), .7, mx=1.4)
    h = esc('car_horn', 'car horn 1 - 11.4.11', 'MITSUBISHI', '2 Car Horns') + an('vehicle_horn*'); [R(f'horn{i}', [h[k % len(h)]], .55, mx=.75) for k, i in enumerate((0, 2, 3, 4, 5, 6)) if h]; R('gaadi_shuru', esc('engine', '1953 Studebaker', 'Triumph start'), .6, mx=2.); R('tairo', esc('water_drops', 'Splashing Water'), .45, mx=1.); g = esc('wind', 'howling 4', 'howl.furious'); rakh('jhonka', *[(lambda y: flt(y, 'hp', 90) / np.abs(y).max() * np.concatenate([np.linspace(0, 1, int(1.5 * SR)) ** 1.6, np.linspace(1, 0, len(y) - int(1.5 * SR)) ** 1.2]))(x[int(.6 * SR):int(4.2 * SR)]) for x in g], p=.8); print('असली साउंड', len(CR))
def gol_lagao(W, nrm, bheed=None):
    def G(n, L, xf=1.2, hp=45, **k): x, d = jod([flt(q, 'hp', hp) for q in L], xf, **k); W[n] = (x, d)
    bl = lambda f, a=0, d=30: rd(Q + 'blanket/data/resources/sounds/' + f)[int(a * SR):int((a + d) * SR)]
    for f, au, li in (('wind', 'felix.blume', 'CC0'), ('rain', 'alex36917', 'CC BY'), ('waves', 'Luftrum', 'CC BY'), ('stream', 'gluckose', 'CC0'), ('birds', 'kvgarlic', 'CC0'), ('summer-night', 'Lisa Redfern', 'Public Domain'), ('coffee-shop', 'stephan', 'Public Domain'), ('storm', 'Digifish music', 'CC BY'), ('fireplace', 'ezwa', 'Public Domain')): CR['blanket/' + f] = (au, li, 'rafaelmardojai/blanket')
    G('hawa', [bl('wind.ogg', 2, 26)], 3); G('hawa_tez', esc('wind', 'through rocks 1', 'through rocks 2', 'wind.strong', 'through power cables'), 1.6, 40); G('hawa_barf', esc('wind', 'howl.furious', 'howling 4', 'howling wind'), 1.4, 60); G('hawa_ret', [amb('desertwind.ogg')[:26 * SR]], 2.5); CR['desertwind'] = ('Proxima4', 'CC0', 'freesound 104320'); G('barish', [bl('rain.ogg', 2, 24)], 2.5); G('barish_tez', esc('rain', 'Heavy rain.wav', 'Rain very heavy', 'Heavy rain - some people 1'), 1.3); G('chhat', esc('rain', 'Plastic Roof', 'on car roof', 'on canvas'), 1.3); G('samudra', [bl('waves.ogg', 1, 34)], 3); G('paani', [bl('stream.ogg', 1, 22)], 2.5); G('jharna', [amb('waterfall.ogg')], .8); CR['waterfall'] = ('volivieri', 'CC BY', 'freesound 38390'); G('patte', [bl('birds.ogg', 2, 34)], 3); G('raat', [bl('summer-night.ogg', 1, 26)], 2.5)
    G('engine', [an('vehicle_motor_idle')[0][:8 * SR]], .5, 35); G('scooter', [an('motorbike_idle')[0][:6 * SR]], .4, 35); G('truck', esc('engine', 'Diesel Truck Idling'), .6, 30); G('heli', esc('helicopter', 'helicopter1.wav', 'Helicopter.wav'), 1.2, 30); G('aag', [bl('fireplace.ogg', 1, 14)], 1.5)
def credits():
    s = '# असली साउंड: किसने रिकॉर्ड किया\n\nसब CC0, CC BY या पब्लिक डोमेन हैं। काटे, जोड़े और बराबर किए गए हैं।\n\n| साउंड | किसका | लाइसेंस | कहाँ से |\n|---|---|---|---|\n'
    for k in sorted(CR): a = CR[k]; s += f'| {k} | {a[0]} | {a[1]} | {a[2]} |\n'
    return s
# असली तबला: Naad (MIT, Oormi Creations)
_T = {}
def tabla(k):
    d = {'na': 'Na', 'tin': 'Tin', 'te': 'Ti', 'ke': 'Ke', 'ge': 'Ge', 'dha': 'Dha', 'dhin': 'Dhin'}[k]
    if d not in _T: _T[d] = [saaf(rd(f), 35, mx=1.6) for f in sorted(glob.glob(Q + f'naad/Bol/{d}/*.wav'))[3:8]]
    return _T[d][np.random.randint(len(_T[d]))]
CR['तबला (Naad)'] = ('Oormi Creations', 'MIT', 'github naad')
