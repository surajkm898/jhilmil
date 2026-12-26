# पाठ: कौन, क्या, किस आवाज़ में बोलता है
import json, re
from swar import awaz
f = lambda **k: awaz(k='f', **k)
V = {
 'नानी': f(f0=180, rd=1.85, br=.15, rate=.90, old=1., sc=.985, rng=.95, tilt=-.1), 'तारा': f(f0=230, rng=1.35, rate=1.10, rd=1.20, br=.07), 'मीरा': f(f0=212, rng=1.2, rate=1.14, rd=1.30, br=.08, sc=1.01), 'रज़िया': f(f0=186, rng=.95, rate=.98, rd=1.25, br=.09, old=.7, sc=.97), 'चिंकी': f(f0=244, rng=1.35, rate=1.20, rd=1.15, br=.07, sc=1.035), 'कैप्टन अनाया': f(f0=196, rng=.85, rate=1.05, rd=1.0, br=.05, sc=.99), 'ज़ोया': f(f0=204, rng=1.1, rate=1.0, rd=1.55, br=.12), 'मैंf': f(f0=220, rng=1.12, rate=1.08, rd=1.35, br=.09, sc=1.01),

 'नूरी': f(f0=176, rd=1.7, br=.12, rate=.92, old=.7, sc=.985),
 'कबीर': awaz(f0=133, rng=1.0, rate=1.05, rd=1.35, br=.08, sc=1.03), 'भोलू': awaz(f0=112, rng=1.0, rate=.86, rd=1.65, br=.11, old=.9, sc=1.0), 'राजन': awaz(f0=117, rng=1.3, rate=1.06, rd=.95, br=.05, sc=.985), 'देवा': awaz(f0=98, rng=.8, rate=.94, rd=.95, br=.06, sc=.955), 'विक्रम': awaz(f0=105, rng=1.05, rate=1.0, rd=.78, br=.04, old=.25, sc=.97), 'सूबेदार बलवंत': awaz(f0=124, rng=1.3, rate=1.05, rd=.62, br=.03, old=.2, sc=.96), 'जोसेफ़ चाचा': awaz(f0=103, rng=1.0, rate=.90, rd=1.5, br=.10, old=.8, sc=.98), 'मैंm': awaz(f0=127, rng=1.1, rate=1.08, rd=1.1, br=.06, sc=1.015),
 'f1': f(f0=210, rng=1.1, rate=1.08, rd=1.3, br=.08), 'f2': f(f0=236, rng=1.25, rate=1.13, rd=1.2, br=.09, sc=1.025), 'f3': f(f0=184, rng=1., rate=.93, rd=1.7, br=.14, old=.9, sc=.98), 'm1': awaz(f0=119, rng=1.1, rate=1.08, rd=1.0, br=.05), 'm2': awaz(f0=136, rng=1.2, rate=1.13, rd=1.15, br=.07, sc=1.03), 'm3': awaz(f0=109, rng=1., rate=.92, rd=1.5, br=.10, old=.9, sc=.985), 'b1': f(f0=302, rng=1.35, rate=1.05, rd=1.4, br=.10, sc=1.15), 'b2': f(f0=280, rng=1.3, rate=1.08, rd=1.3, br=.09, sc=1.12)}
KAUN = list(V)
def kis(k, old, kid, i): return 'b1' if kid and k == 'naari' else 'b2' if kid else ('f3' if k == 'naari' else 'm3') if old else ('f' if k == 'naari' else 'm') + str(1 + (i * 7 // 3) % 2)
A = '../../'; J = json.load(open(A + 'swar/log.json')); L = []; add = lambda v, t, p: L.append((v, t, p))
story = ''.join(open(A + x, encoding='utf8').read() for x in ('kahani.js', 'kahani2.js', 'kahani3.js', 'kahani4.js', 'kahani5.js')); ch = 0
for l in story.split('\n'):
    l = l.strip(); m = re.match(r'कहानी "अध्याय(\d+)"', l)
    if m: ch = int(m[1])
    pk = 'k%d' % (0 if ch == 0 else (ch - 1) // 3 + 1)
    if l.startswith('कहो '):
        who, ex = re.match(r'कहो\s+"([^"]*)",\s*(.*)$', l).groups(); t = ''
        for a in re.findall(r'"([^"]*)"|(नाम\(\))', ex): t += a[0] or '{}'
        for q in (['मैंf', 'मैंm'] if who == 'मैं' else [who]):
            for u in t.split('{}'):
                if re.search('[\u0900-\u0963]', u): add(q, u, pk)
    m = re.match(r'याद\("([^"]*)",\s*"([^"]*)"\)', l)
    if m: add('नानी', m[2], pk)
for t in J['intro']: add('नानी', t, 'k1')
C = json.load(open(A + 'baat.json', encoding='utf8'))
for n, q in J['npc'].items():
    for t in q['l'] + C['naam'][n]: add(n, t, 'log1')
    for t in C['sab']: add(n, t, 'log1')
gen = ['f1', 'f2', 'f3', 'm1', 'm2', 'm3']; W = {}
for q in J['log']:
    v = kis(q['k'], (q.get('u') or 0) > .6, (q.get('s') or 1) < .94, q['i']); W[q['i']] = v
    for t in q['l']: add(v, t, 'log2')
for i, T in J['ph'].items():
    for t in T: add(W.get(int(i), 'm1'), t, 'log2')
for v in gen:
    for t in C['sab'] + C['pehle'] + C['beech'] + C['baad'] + C['raat'] + C['barish'] + C['chhoti'] + C['gapp'] + C['dukaan']: add(v, (t if isinstance(t, str) else t[0 if v[0] == 'f' else 1]), 'log2')
for v in ('b1', 'b2'):
    for t in C['sab'] + C['bachche'] + C['chhoti'] + C['gapp']: add(v, t if isinstance(t, str) else t[0 if v == 'b1' else 1], 'log2')
add('नानी', 'मेरी जान।', 'k1'); NAAM = C['naamsuchi']
for n in NAAM:
    for v in ('नानी', 'मैंf', 'मैंm'): add(v, '@' + n, 'naam')
seen = set(); L = [x for x in L if not ((x[0], x[1]) in seen or seen.add((x[0], x[1])))]
