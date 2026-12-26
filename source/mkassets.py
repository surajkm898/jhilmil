# भारी चीज़ें अलग-अलग फ़ाइलों में, ताकि वही आए जिसकी ज़रूरत हो
import base64,gzip,io,json,os,struct,glob
from PIL import Image
b=lambda d:base64.b64encode(d).decode(); f=lambda p:open(p,'rb').read()
im=json.load(open('pbr/im.json'))
def head(p):
    d=gzip.decompress(f(p)); n=struct.unpack('<I',d[:4])[0]; return json.loads(d[4:4+n])['J']
P=gzip.decompress(f('tool/out/prani.bin.gz')); n=struct.unpack('<i',P[:4])[0]; o=4; sp=[]; PJ=[]
for i in range(n):
    s=o; nv,ni=struct.unpack('<ii',P[o:o+8]); 
    if not i&1: PJ.append([round(x,5) for x in struct.unpack('<51f',P[o+8:o+212])])
    o+=212+nv*28+ni*4; sp.append(P[s:o])
core={'engine':b(gzip.compress(f('engine.wasm'),9)),'pbr':{str(i):['data:image/webp;base64,'+b(f(f'pbr/p{i}{c}.webp')) for c in 'cnh'] for i in (0,1,2,3,6,9,12,14,16,17)},'rock1':im['rock1'],'rock2':im['rock2'],'J':{k:head(f'tool/out/{k}.gz') for k in('naari','nar')},'PJ':PJ}
open('assets1.js','w').write('const ASSETS='+json.dumps(core)+';')
w=lambda p,d:open(p,'w').write('Object.assign(ASSETS,'+json.dumps(d)+');')
if not os.path.exists('lok1.js') or os.path.getmtime('tool/out/naari.gz')>os.path.getmtime('lok1.js'):
    w('lok1.js',{'strand':im['strand'],'naari_a':im['naari_a'],'naari_b':im['naari_b'],'naari':b(f('tool/out/naari.gz'))})
    w('lok2.js',{'nar_a':im['nar_a'],'nar_b':im['nar_b'],'nar':b(f('tool/out/nar.gz'))})
for k in range(n//2):
    if not os.path.exists(f'jaan{k}.js') or os.path.getmtime('tool/out/prani.bin.gz')>os.path.getmtime(f'jaan{k}.js'): w(f'jaan{k}.js',{f'prani{k}':b(gzip.compress(struct.pack('<i',2)+sp[2*k]+sp[2*k+1],9))})
print({k:round(os.path.getsize(k)/1e6,2) for k in ['assets1.js','lok1.js','lok2.js']+sorted(glob.glob('jaan*.js'))})
