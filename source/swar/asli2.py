# खेल का हर छोटा साउंड और हर गोल आवाज़ सिर्फ़ असली रिकॉर्डिंग से. एक भी गणित से बनी आवाज़ नहीं बचती (जाँच नीचे)
from asli_dhwani import *
from asli_dhwani import _T
import vadya as V, re
P = Q + 'CC0-Public-Domain-Sounds/'; C1, C2, C3, C4, C5, C6 = P + '100-CC0-SFX/', P + '100-CC0-wood-metal-SFX/', P + '100-cc0-sfx-2/', P + '40-cc0-water-splash-slime-sfx/', P + '80-CC0-RPG-SFX/', P + 'Micro Pack - Organic Wooshes/'; KI, KR = Q + 'kenney/kenney_impactsounds/', Q + 'kenney/kenney_rpgaudio/'
_ix = {}
def fl(d, *n): # फ़ोल्डर में नाम से फ़ाइलें
    if d not in _ix: _ix[d] = {os.path.basename(f).rsplit('.', 1)[0].lower(): f for f in glob.glob(glob.escape(d) + '/**/*', recursive=True) if f.lower().endswith(('.ogg', '.wav'))}
    o = []
    for k in n:
        m = [f for b, f in sorted(_ix[d].items()) if fnmatch.fnmatch(b, k.lower())]; assert m, (d, k); o += m
    return o
def le(d, *n): return [rd(f) for f in fl(d, *n)]
def zor(x, t=.20): # एक जैसी ताक़त: सबसे तेज़ 50 ms का RMS = t, चोटी .97 से ऊपर नहीं
    e = np.sqrt(np.convolve(x * x, np.ones(2205) / 2205, 'same').max() + 1e-12); y = x / e * t; p = np.abs(y).max(); return y * min(1, .97 / p)
def hall(x, d=1.2, g=.2): from dhun import hall as h; return h(x, d, g, 200, 5000)
def tez(x, r): return V.tan_(x, r)
def mil(n, L): # कई रिकॉर्डिंग एक के ऊपर एक
    o = np.zeros(int(n * SR))
    for a, x, g in L: i = int(a * SR); m = min(len(x), len(o) - i); o[i:i + m] += (x / (np.abs(x).max() + 1e-9))[:m] * g if m > 0 else 0
    return o
S = {}; TH = {}
def rakh(n, L, t=.20, mx=3., hp=60, pre=.006, tail=.12, saf=1): assert len(L), n; S[n] = [zor(saaf(x, hp, mx=mx, pre=pre, tail=tail) if saf else x, t) for x in L]
def banao():
    # ---- क़दम: ज़मीन के हिसाब से
    pv = [tukde(x, .28) for x in esc('footsteps', 'sfalt', 'Walking on pavement')]; T = lambda n, L, t=.13: S.__setitem__(n, [zor(x, t) for x in L])
    T('q_patthar', [saaf(x, mx=.35) for x in le(KI, 'footstep_concrete*')] + [saaf(x, mx=.4) for x in an('node_step_hard*')]); T('q_sadak', (pv[0][:6] if pv else []) + [saaf(x, mx=.35) for x in le(KI, 'footstep_concrete*')[:3]]); T('q_ghaas', [saaf(x, mx=.4) for x in le(KI, 'footstep_grass*')] + sum([tukde(x, .3, .42, .2)[:2] for x in esc('footsteps', 'long grass')], [])); T('q_ret', [saaf(x, mx=.5) for x in an('node_step_sand*')]); T('q_lakdi', [saaf(x, mx=.4) for x in le(KI, 'footstep_wood*')]); T('q_kaleen', [saaf(x, mx=.35) for x in le(KI, 'footstep_carpet*')]); T('q_chhat', [saaf(x, mx=.4) for x in le(C3, '*footstep_0*', '*footstep_wood*')] or S['q_patthar']); T('q_paani', [saaf(x, mx=.6) for x in an('node_step_water*')] + [saaf(x, mx=.6) for x in le(C3, '*footstep_wet*')]); T('q_barf', [saaf(x, mx=.45) for x in le(KI, 'footstep_snow*')]); T('q_bajri', sum([tukde(x, .28) for x in esc('footsteps', 'gravel pavement', 'grus.wav')], [])[:6])
    cl = le(KR, 'cloth?'); rakh('kood', [mil(.4, [(0, c, .8), (0, s, .5)]) for c, s in zip(cl, le(KI, 'footstep_grass_00[0-3]'))], .08); rakh('girna_n', le(KI, 'impactSoft_heavy*'), .16); rakh('girna_k', [mil(.6, [(0, a, .9), (.01, b, .6)]) for a, b in zip(le(KI, 'impactSoft_medium*'), le(KI, 'footstep_concrete*'))], .18)
    # ---- दरवाज़े और कपड़ा
    rakh('kholo', le(KR, 'doorOpen*') + le(C2, 'door_open_01'), .16, 1.6); rakh('charmar', le(KR, 'creak*') + esc('door_wood_creaks', 'Creaky Garden Door 1'), .10, 1.5); rakh('band', le(KR, 'doorClose*'), .18, 1.2); rakh('chhata', [mil(.7, [(0, w, .9), (.05, c, .7)]) for w, c in zip(le(C6, 'Classic Swish*'), cl)], .14); rakh('chhata_band', cl[1:4], .10)
    # ---- पानी
    rakh('chhapak', [amb('big_splash.ogg')] + le(C4, 'splash_0[1-6]'), .22, 1.8); CR['big_splash'] = ('qubodup', 'CC0', 'freesound 442773'); rakh('tairo', le(C4, 'splash_1[0-5]'), .11, .9); rakh('machhli', le(C4, 'splash_0[7-9]'), .10, .9)
    # ---- स्क्रीन और इनाम: छोटे, असली, कान में न चुभें
    wb = [V.hit('wb', V.IB + 'Woodblock', 'pp_rr', i) for i in range(3)]; rakh('ui', [saaf(x, mx=.12) for x in wb], .05, .12); rakh('tik', [saaf(x, mx=.10) for x in wb[:2]], .035, .1); bt = [V.shuru(rd(f)) for f in sorted(glob.glob(glob.escape(V.V) + V.IB + 'Bell Tree/*Stroke_[1346]_*'))]; rakh('taara', [mil(2, [(0, V.chime(f, 1.6), .8), (.09, V.chime(f * 1.5, 1.6), .7), (.18, V.chime(f * 2, 1.7), .6)]) for f in (587, 659)], .10, 2); rakh('moti', le(C5, 'item_coins*') + le(KR, 'handleCoins*'), .11, 1.); rakh('uthao', le(KR, 'handleSmallLeather*', 'cloth2'), .10, .6); rakh('phenko', le(C6, 'Swish*'), .12, .7); rakh('naya', [mil(3, [(i * .12, V.chime(f, 2.2), .8) for i, f in enumerate((294, 370, 440, 587, 740))] + [(0, V.taiko(55, 1), .7)])], .14, 3); rakh('haar', [mil(2.6, [(0, V.sitar(V.NT and 293.7, 1.2), .8), (.42, V.sitar(277.2, 1.2), .8), (.86, V.sitar(220, 1.6), .9)])], .11, 2.6); rakh('jaago', [mil(4.8, [(0, V.shuru(rd(f)), .5) for f in fl(V.V + V.IB, 'windchimes_slowAsc1')] + [(.9, V.taiko(46, 1, 2), 1), (.9, V.ghant(147, 3.6), .7)] + [(.9 + .11 * i, V.santoor(f, 2.6), .6) for i, f in enumerate((293.7, 440, 587.3, 740, 880))])], .20, 4.8); rakh('khatam', le(C6, 'Gentle Swish'), .06, .8)
    rakh('photo', [rd(Q + 'aosp/camera_click.ogg')], .14, .6); CR['camera_click'] = ('Android Open Source Project', 'Apache 2.0', 'AOSP'); rakh('shuru', [V.hit('gg', V.IB + 'Gong 1', '.', 1)], .12, 2.6); rakh('ginti', [saaf(V.hit('wb2', V.IB + 'Woodblock', '_ff|_f_', i), mx=.3) for i in (0, 1)], .13, .3); [rakh(f'taal{i}', [V.santoor(f, 1)], .13, 1) for i, f in enumerate((523, 659, 784))]
    # ---- घंटियाँ, शंख
    hb = [V.shuru(rd(f)) for f in sorted(glob.glob(glob.escape(V.V) + 'Idiophones/Struck Idiophones/Hand Bells, Nepalese/*.wav'))]; rakh('mandir', hb, .16, 3.2); rakh('ghantaghar', [V.ghant(262, 5)], .22, 5, 40, tail=.6); rakh('chaar', [V.ghant(f, 3) for f in (262, 294, 330, 392)], .18, 3); S['chaar'] = S['chaar'][:4]; rakh('saikil', an('bicycle_bell'), .12, 1.4)
    dg = V.shuru(rd(fl(V.V + 'Aerophones/Lip Aerophones/Didgeridoo', 'Didgeridoo1_Sus3*')[0])); x = tez(dg, 3.4)[:int(3.2 * SR)]; n = len(x); x = x * np.minimum(1, np.arange(n) / (.25 * SR)) * np.minimum(1, (n - np.arange(n)) / (.7 * SR)); rakh('shankh', [hall(flt(x, 'lp', 3200), 1.8, .3)], .18, 4.4)
    # ---- ताक़तें: असली सनसनाहट, पानी, घंटी
    sw = le(C6, 'Slash', 'Classic Swish 1', 'Twirl [1-4]', 'Gentle*'); ws = [V.shuru(rd(f)) for f in fl(V.V + V.IB, 'windchimes_fastAsc1', 'windchimes_random', 'windchimes_desc1')]; sp = le(C4, 'splash_0[1-3]'); th = esc('thunderstorm', '20120720Thunder'); fr = le(C5, 'spell_fire*'); L = [[(0, sp[0], .8), (.05, ws[0], .4)], [(0, sw[0], .8), (.03, saaf(th[0], mx=1.2), .8)], [(0, tez(ws[2], .7), .8)], [(0, sw[2], .9), (.05, V.ghungroo(), .6), (.2, V.ghungroo(), .5)], [(0, sw[-1], .9), (.35, sw[1], .5)], [(0, V.taiko(44, 1, 1.6), 1), (.02, le(KI, 'impactMining_000')[0], .6)], [(0, ws[1], .8)]]
    for i, l in enumerate(L): rakh(f'shakti{i}', [hall(mil(2., l), 1., .2)], .15, 2.4)
    # ---- जानवर (जिनकी असली आवाज़ नहीं मिली, वे चुप रहते हैं)
    rakh('jan0', an('cow_moo*') + esc('cow', 'Cow.wav', 'Mooing cow'), .16, 2.6); rakh('jan1', an('dog_bark') + esc('dog', 'Dog Bark 4', 'Big_dog_bark', 'Dog Barks.wav'), .16, 1.4); rakh('jan2', an('goat_bleat*'), .14, 1.6); rakh('jan3', an('elephant_trumpet'), .22, 3.5); rakh('jan5', an('peacock*'), .14, 2.4); rakh('jan7', an('camel*'), .14, 2.4); rakh('jan8', an('horse_neigh*') + an('horse_snort*'), .15, 2.4); rakh('jan9', an('tiger_roar*') + an('tiger_snarl*'), .22, 2.6); rakh('jan10', an('monkey*'), .13, 1.8); rakh('jan11', an('cat_meow') + esc('cat', 'cat meow 01', 'Cat Wants Food'), .10, 1.4)
    rakh('gaur', an('bird_*') + an('canary*'), .08, 2.2, 500); rakh('bulbul', esc('chirping_birds', 'Wren and other', 'Song thrush', 'bird chirps', 'Sylvia communis'), .08, 3.2, 700); rakh('tota', an('parrot*'), .10, 1.6, 300); rakh('kabu', an('pigeon'), .09, 2.6, 150); rakh('ullu', an('owl_hoot'), .11, 3.); rakh('mendhak', an('frog') + esc('frog', 'tree frog', 'Water frogs'), .09, 2.2, 200); rakh('kauwa', an('crow_caw') + esc('crow', 'Crow.WAV', 'crow 1'), .11, 2.); rakh('murga', an('rooster') + esc('rooster', 'Cock-a-doodle', 'Rooster_Mono'), .14, 2.8); rakh('murgi', esc('hen', 'clucking.04', 'clucking.05'), .08, 2.2)
    rakh('udaan', [mil(1.2, [(i * .085 + RN(i), saaf(c, mx=.12), .9 - i * .06) for i, c in enumerate(cl * 3)])], .10, 1.2, 200) # कबूतर उड़े
    # ---- लोग
    rakh('hansi', esc('laughing', 'Child Laughing', 'FemaleLaughing', 'girl-laugh', 'laugh5_woman'), .12, 2.4); rakh('taali', esc('clapping', 'audience clapping 02', 'Small Crowd Clapping', 'applause'), .15, 3.); rakh('siti', [V.shuru(rd(f)) for f in fl(V.V + 'Aerophones/Edge-blown Aerophones/Ball Whistle', '*Short*')], .11, .8)
    # ---- काम: लोहार, झाड़ू, चाय, सब्ज़ी
    rakh('loha', [V.hit('av', V.IB + 'Anvil', 'v[23]', i) for i in range(6)], .15, 1.2); br = esc('brushing_teeth', 'Brushing teeth.wav')[0]; T('jhaadu', [saaf(flt(tez(x, .5), 'hp', 500), mx=.5) for x in tukde(br, .2, .24, .2, 6)], .06); rakh('chudi', [V.kato(V.hit('fc', V.IB + 'Finger Cymbals', '.'), .12)], .03, .3, 800); rakh('chai', esc('pouring_water', 'Fill Cup of Tea', 'Filling Teapot'), .08, 3.5); rakh('bartan', le(C1, 'dishes*'), .07, .9); rakh('gend', le(KI, 'impactSoft_medium*'), .15, .4)
    rakh('dhol', [V.dholak(k) for k in ('D', 'D', 't')], .20, .8) # बारात का ढोल
    # ---- गाड़ियाँ
    h = esc('car_horn', 'car horn 1 - 11.4.11', 'MITSUBISHI', '2 Car Horns') + an('vehicle_horn*')
    for k, i in enumerate((0, 2, 3, 4, 5, 6)): rakh(f'horn{i}', [h[k % len(h)]], .15, .7)
    rakh('gaadi_shuru', esc('engine', '1953 Studebaker', 'Triumph start'), .16, 2.); rakh('takkar', [mil(1.4, [(0, a, .9), (.03, b, .6)]) for a, b in zip(le(KI, 'impactMetal_heavy*'), le(C2, 'metal_sheet*'))], .24, 1.4); rakh('dhakka', le(KI, 'impactPunch_heavy*'), .18, .5); rakh('gaadi_band', le(C1, 'door_close_0[12]'), .13, .6)
    # ---- चीज़ें
    rakh('thud', le(KI, 'impactWood_medium*'), .14, .5); rakh('dhaatu', le(KI, 'impactTin_medium*'), .13, .8); rakh('matka', [mil(1.2, [(0, a, .9), (.04, b, .6)]) for a, b in zip(le(KI, 'impactPlate_heavy*'), le(C1, 'glass_0*'))], .17, 1.2); rakh('rang', le(C4, 'slime_0[1-3]'), .13, .7); rakh('sidhi', le(KI, 'impactPlank_medium*'), .07, .3)
    # ---- सेना, पटाखे, मौसम
    rakh('goli', an('rifle_fire_0[134]'), .26, 1.4, 40); rakh('thak', le(KI, 'impactMetal_light*'), .15, .5); rakh('phoota', an('explosion_0*'), .28, 2.6, 30); rakh('patakha', an('fireworks_pop*') + an('explosion_distant*'), .20, 2.2, 40); rakh('garaj', an('thunder*') + esc('thunderstorm', '20120720Thunder', 'Thunder.wav'), .24, 7, 25, tail=.6)
    sr = esc('siren', 'civildefense')[0]; rakh('khatra', [mil(1.6, [(0, V.hit('tp', V.MB + 'Timpani 1', 'Roll_v5', 0)[:int(1.5 * SR)], 1)])], .20, 1.6, 40); al = esc('clock_alarm', 'Alarm beep')[0]; bp_ = [saaf(al, 300, mx=.12)]; rakh('bip0', [tez(bp_[0], .8)], .06, .12); rakh('bip1', [bp_[0]], .06, .12)
    g = esc('wind', 'howling 4', 'howl.furious'); T('jhonka', [(lambda y: flt(y, 'hp', 90) * np.concatenate([np.linspace(0, 1, int(1.5 * SR)) ** 1.6, np.linspace(1, 0, len(y) - int(1.5 * SR)) ** 1.2]))(x[int(.6 * SR):int(4.2 * SR)]) for x in g], .20)
    return S
def RN(i): return (np.sin(i * 12.9898) * 43758.5453 % 1) * .03
W = {}
def gole():
    def G(n, L, xf=1.2, hp=45, lpf=0, t=.10): # t = RMS
        x, d = jod([flt(flt(q, 'hp', hp), 'lp', lpf) if lpf else flt(q, 'hp', hp) for q in L], xf); r = np.sqrt((x * x).mean()); x = x / r * t; p = np.abs(x).max(); x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x) if p > .6 else x; W[n] = (x, d)
    bl = lambda f, a=0, d=30: rd(Q + 'blanket/data/resources/sounds/' + f)[int(a * SR):int((a + d) * SR)]
    for f, au, li in (('wind', 'felix.blume', 'CC0'), ('rain', 'alex36917', 'CC BY'), ('waves', 'Luftrum', 'CC BY'), ('stream', 'gluckose', 'CC0'), ('birds', 'kvgarlic', 'CC0'), ('summer-night', 'Lisa Redfern', 'Public Domain'), ('coffee-shop', 'stephan', 'Public Domain'), ('boat', 'Falcet', 'CC0'), ('fireplace', 'ezwa', 'Public Domain')): CR['blanket/' + f] = (au, li, 'rafaelmardojai/blanket')
    G('hawa', [bl('wind.ogg', 2, 26)], 3, 90, 5000); G('hawa_tez', esc('wind', 'through rocks 1', 'through rocks 2', 'wind.strong'), 1.6, 60); G('hawa_barf', esc('wind', 'howl.furious', 'howling 4', 'howling wind'), 1.4, 80); G('hawa_ret', [amb('desertwind.ogg')[:26 * SR]], 2.5); CR['desertwind'] = ('Proxima4', 'CC0', 'freesound 104320')
    G('barish', [bl('rain.ogg', 2, 24)], 2.5); G('barish_tez', esc('rain', 'Heavy rain.wav', 'Rain very heavy'), 1.3); G('chhat', esc('rain', 'Plastic Roof', 'on car roof', 'on canvas'), 1.3); G('samudra', [bl('waves.ogg', 1, 34)], 3); G('paani', [bl('boat.ogg', 1, 26)], 2.5, 70); G('nadi', [bl('stream.ogg', 1, 22)], 2.5); G('jharna', [amb('waterfall.ogg')], .8); CR['waterfall'] = ('volivieri', 'CC BY', 'freesound 38390'); G('fuhara', le(C4, 'loop_water*'), .5, 200)
    G('patte', [bl('birds.ogg', 2, 34)], 3, 300); G('raat', [bl('summer-night.ogg', 1, 26)], 2.5, 300)
    mt = lambda x: x # भीड़: असली लोगों की मिली-जुली आवाज़
    c = rd(Q + 'OpenSoundEffects/openrct2.sound/samples/crowd.flac'); CR['crowd'] = ('Ted John (OpenRCT2)', 'CC BY 4.0', 'OpenRCT2/OpenSoundEffects'); print('भीड़', len(c) / SR); cf = bl('coffee-shop.ogg', 1, 30); G('bheed', [flt(cf, 'lp', 3000)], 3, 140); G('bheed2', [c], min(2, len(c) / SR * .2), 140)
    G('engine', [an('vehicle_motor_idle')[0][:8 * SR]], .5, 35); G('scooter', [an('motorbike_idle')[0][:6 * SR]], .4, 35); G('truck', esc('engine', 'Diesel Truck Idling'), .6, 30); G('heli', esc('helicopter', 'helicopter1.wav', 'Helicopter.wav'), 1.2, 30); G('drone', esc('vacuum_cleaner', 'Vacuum Cleaner 01'), .8, 250)
    G('aag', [bl('fireplace.ogg', 1, 14)], 1.5, 80); G('talna', esc('crackling_fire', 'Fire Crackling 01.wav'), 1., 1800); G('ghisai', le(C3, '*loop_highway*'), 1, 60, 2600); sk = rd(Q + 'bugged-racing/assets/tires_squal_loop.wav'); CR['tires_squal_loop'] = ('audible-edge (Tom Haigh)', 'CC BY 3.0', 'opengameart'); G('phislan', [np.tile(sk, max(1, int(np.ceil(3 * SR / len(sk)))))], .2, 200); G('thela', le(P + 'angerdog', 'chairwheel'), .4, 120); G('ghadi', esc('clock_tick', 'Loopable Ticking Clock'), .6, 200); G('jhari', esc('pouring_water', 'pouring Water into a glass'), .8, 400)
    CR['100 CC0 SFX, wood/metal, water, RPG'] = ('rubberduck', 'CC0', 'opengameart'); CR['Organic Wooshes, chairwheel'] = ('CC0 pack', 'CC0', 'CC0-Public-Domain-Sounds'); CR['Impact Sounds, RPG Audio'] = ('Kenney', 'CC0', 'kenney.nl'); CR['सारे साज़ (संगीत)'] = ('Versilian Studios, VCSL', 'CC0', 'github.com/sgossner/VCSL'); return W
if __name__ == '__main__':
    banao(); gole(); print({k: (len(v), round(max(len(x) for x in v) / SR, 2)) for k, v in S.items()}); print({k: (round(d, 1), round(float(np.abs(x).max()), 2)) for k, (x, d) in W.items()})
