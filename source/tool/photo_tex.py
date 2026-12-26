# असली फ़ोटो वाले टेक्सचर (सब CC0: ambientCG / cc0textures.com और Poly Haven) -> pbr/p<परत>{c,n,h}.webp
import numpy as np, cv2, base64, struct, json, re, os
S='./lao/model/tex/src/'; F='./lao/model/tex/dl/package/models/'; O='../../pbr/'
def im(p): return cv2.imread(S+p,-1).astype(np.float32)/255
def r5(x): return cv2.resize(x,(512,512),interpolation=cv2.INTER_AREA)
def terr(n): a=r5(im(n+'_alb_ht.png')); q=r5(im(n+'_nrm_rgh.png')); return a[...,2::-1],q[...,2::-1][...,:2],q[...,3],a[...,3]
def zyl(n): g=lambda k:r5(im(f'{n}_{k}.png')); a=g('albedo'); d=g('depth'); r=g('roughness'); one=lambda x:x if x.ndim==2 else x[...,0]; return a[...,2::-1],g('normal')[...,2::-1][...,:2],one(r),one(d)
def fit(n):
    b=base64.b64decode(re.search('"([^"]+)"',open(F+n+'.js').read()).group(1)); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); B=b[28+k:]; m=j['materials'][0]; P=m['pbrMetallicRoughness']
    def t(i): i=j['textures'][i]; i=i.get('source',i.get('extensions',{}).get('EXT_texture_webp',{}).get('source')); v=j['bufferViews'][j['images'][i]['bufferView']]; o=v.get('byteOffset',0); return r5(cv2.imdecode(np.frombuffer(B[o:o+v['byteLength']],np.uint8),1).astype(np.float32)/255)[...,::-1]
    a=t(P['baseColorTexture']['index']); q=t(m['normalTexture']['index']) if 'normalTexture' in m else np.full((512,512,3),.5,np.float32); r=t(P['metallicRoughnessTexture']['index'])[...,1] if 'metallicRoughnessTexture' in P else np.full((512,512),.8,np.float32); return a,q[...,:2],r,a.mean(-1)
def jodo(x,w=64): # किनारे मिलाना ताकि जोड़ न दिखे
    h=np.roll(x,256,1).copy(); m=np.clip((np.abs(np.arange(512)-256)/w),0,1); m=m*m*(3-2*m); m=m[None,:] if x.ndim==2 else m[None,:,None]; x=x*1; return x
def bake(i,src,fl=1,chroma=.6,con=1.,rgh=None,nk=1.):
    a,n,r,h=src; ref=np.fromfile(f'/tmp/tx{i}.raw',np.uint8).reshape(2,512,512,4)/255.; L=np.clip(a,0,1)**2.2; lo=cv2.GaussianBlur(np.tile(L,(3,3,1)),(0,0),70)[512:1024,512:1024]; L=L/(lo*.75+L.reshape(-1,3).mean(0)*.25+1e-4)*L.reshape(-1,3).mean(0) # बड़े धब्बे हटाओ ताकि दोहराव न दिखे
    m=L.reshape(-1,3).mean(0); t=ref[0][...,:3].reshape(-1,3).mean(0); ym=m.mean(); yt=t.mean(); want=t*(1-chroma)+m/ym*yt*chroma; out=want*(1+(L/m-1)*con); out=np.clip(out,0,1)
    h=h-cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),60)[512:1024,512:1024]; h=np.clip(ref[0][...,3].mean()+h/(h.std()+1e-4)*ref[0][...,3].std(),0,1); nx=.5+(n[...,0]-n[...,0].mean())*nk; ny=.5+(n[...,1]-n[...,1].mean())*nk*(-1 if fl else 1); r=np.clip(r if rgh is None else rgh+(r-r.mean()),.05,1); ao=np.clip(.55+h*.9,0,1)
    W=lambda s,x,q:cv2.imwrite(O+f'p{i}{s}.webp',(np.clip(x,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); W('c',out**(1/2.2),86); W('n',np.dstack([nx,ny,r]),84); W('h',np.dstack([h,ao,h]),78); return (out**(1/2.2))
def sadak(): # डामर: असली कंक्रीट की बनावट + बारीक गिट्टी
    R=np.random.default_rng(5); a,n,r,h=fit('floor.concrete'); k=np.fft.fft2(R.normal(size=(512,512))); f=np.hypot(*np.meshgrid(np.fft.fftfreq(512),np.fft.fftfreq(512))); g=np.fft.ifft2(k*np.exp(-((f-.13)/.06)**2)).real; g/=g.std(); g2=np.fft.ifft2(np.fft.fft2(R.normal(size=(512,512)))*np.exp(-((f-.28)/.09)**2)).real; g2/=g2.std(); H=np.tanh(g*.8)*.6+g2*.25; dx=np.roll(H,-1,1)-np.roll(H,1,1); dy=np.roll(H,-1,0)-np.roll(H,1,0); c=a.mean(-1); c=c/c.mean(); L=.34*c*(1+.05*np.clip(g,-1,2)+.10*g2); st=(g>1.7)*R.random((512,512)); L=L*(1+.35*cv2.GaussianBlur(st.astype(np.float32),(0,0),1.)); return np.dstack([L*1.01,L,L*.985]).astype(np.float32),np.dstack([.5-dx*.16,.5-dy*.16]).astype(np.float32),(.80+.06*g2-.05*np.clip(g,0,2)).astype(np.float32),H.astype(np.float32)
o=[bake(0,zyl('grass'),1,.10,.6),bake(1,terr('ground037'),1,.6),bake(2,terr('rock023'),1,.6,1.1),bake(3,zyl('sand'),1,.4,.9),bake(6,fit('floor.walnut'),1,.6,.9),bake(9,zyl('leaves'),1,.6,1.),bake(12,fit('wall.plaster-clay'),1,.5,1.,.92),bake(14,sadak(),0,1.,1.),bake(16,fit('wall.plaster-white'),1,.3,1.,.9),bake(17,fit('wall.stone'),1,.4,1.,.22)]
cv2.imwrite('/tmp/ptex.jpg',(np.vstack([np.hstack(o[:5]),np.hstack(o[5:])])*255).astype(np.uint8)[...,::-1]); print(sum(os.path.getsize(O+x) for x in os.listdir(O) if x[0]=='p')/1e6)
