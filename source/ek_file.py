# सारी फ़ाइलें एक ही HTML में: JHILMIL_KHELO.html
import re
s=open('index.html',encoding='utf8').read()
s=s.replace('<script src="shaders.js',''.join(f'<script src="{q}.js"></script>' for q in ['assets1','lok1','lok2']+[f'jaan{i}' for i in range(12)])+'<script src="shaders.js',1)
s=re.sub(r'<script src="([a-z0-9]+\.js)(?:\?v=\d+)?"></script>',lambda m:'<script>/* '+m[1]+' */\n'+open(m[1],encoding='utf8').read().replace('</script','<\\/script')+'\n</script>',s)
assert 'src="assets' not in s
import glob,base64,os,json
s=s.replace('<script>/* awaaz.js */','<script>window.AWZB='+json.dumps({os.path.basename(p)[:-4]:base64.b64encode(open(p,'rb').read()).decode() for p in sorted(glob.glob('awaaz/*.mp3'))}|{p:(json.load(open(p)) if p.endswith('.json') else base64.b64encode(open(p,'rb').read()).decode()) for p in sorted(glob.glob('mocap/*.json')+glob.glob('mocap/*.webp'))})+';</script>\n<script>/* awaaz.js */',1); assert 'AWZB=' in s
open('JHILMIL_KHELO.html','w',encoding='utf8').write(s); print(len(s)/1e6)
