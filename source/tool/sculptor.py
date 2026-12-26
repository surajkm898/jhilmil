# मूर्तिकार: people, skin maps, hair cards, clothes -> engine .bin
from mh import *; import struct,sys,gzip
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; from PIL import Image,ImageDraw
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
V0,VT,G=base(); BF=G['body']; 
BONES=['hips','spine1','spine2','chest','neck','head']+[s+n for s in 'LR' for n in('clav','uarm','farm','hand','fing','ftip')]+[s+n for s in 'LR' for n in('thigh','shin','foot','toe')]+['jaw','eyeL','eyeR']
BI={n:i for i,n in enumerate(BONES)}
def mapb(b):
    s='L' if b.endswith('.L') else 'R'; n=b.split('.')[0]
    if n in('root','pelvis'): return 'hips'
    if n in('spine05','spine04'): return 'spine1'
    if n=='spine03': return 'spine2'
    if n in('spine02','spine01','breast'): return 'chest'
    if n.startswith('neck'): return 'neck'
    if n in('clavicle','shoulder01'): return s+'clav'
    if n.startswith('upperarm'): return s+'uarm'
    if n.startswith('lowerarm'): return s+'farm'
    if n.startswith('wrist') or n.startswith('metacarpal') or n.startswith('finger1'): return s+'hand'
    if n.startswith('finger'): return s+('fing' if n.endswith('-1') else 'ftip')
    if n.startswith('upperleg'): return s+'thigh'
    if n.startswith('lowerleg'): return s+'shin'
    if n.startswith('foot'): return s+'foot'
    if n.startswith('toe'): return s+'toe'
    if n in('jaw','special04','oris04','oris05','oris06','oris07') or n.startswith('tongue'): return 'jaw' if n!='special04' else 'head'
    return 'head'
W0=np.zeros((len(V0),len(BONES)))
for b,l in wts.items():
    a=np.array(l); W0[a[:,0].astype(int),BI[mapb(b)]]+=a[:,1]
W0/=np.maximum(W0.sum(1,keepdims=True),1e-6)
HEADB={'hips':'root','spine1':'spine05','spine2':'spine03','chest':'spine02','neck':'neck01','head':'head','jaw':'jaw','eyeL':'eye.L','eyeR':'eye.R'}
for s in 'LR':
    e='.'+s; HEADB.update({s+'clav':'clavicle'+e,s+'uarm':'upperarm01'+e,s+'farm':'lowerarm01'+e,s+'hand':'wrist'+e,s+'fing':'finger3-1'+e,s+'ftip':'finger3-2'+e,s+'thigh':'upperleg01'+e,s+'shin':'lowerleg01'+e,s+'foot':'foot'+e,s+'toe':'toe2-1'+e})
rng=np.random.default_rng(7)
def n3(P,f,seed=0):
    p=P*f+seed*17.3; i=np.floor(p).astype(np.int64); f_=p-i; f_=f_*f_*(3-2*f_); r=0
    for k in range(8):
        d=np.array([k&1,k>>1&1,k>>2&1]); q=i+d; h=(q[:,0]*374761393+q[:,1]*668265263+q[:,2]*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; w=np.prod(np.where(d,f_,1-f_),axis=1); r=r+w*((h^(h>>16))&0xffff)/65535.
    return r*2-1
def folds(P,s,f,seed=0): 
    Q=P*[1,1.7,1]; a=n3(Q+P[:,[1,0,1]]*[.9,.0,.6],f,seed); b=n3(Q-P[:,[1,0,1]]*[.8,0,.7],f*1.8,seed+3); return s*(1-2.3*abs(a)+.5*(1-2.3*abs(b))+.25*n3(P,f*5,seed))
class Person:
    def __init__(s,sex,mix,extra):
        s.sex=sex; m=dict(mix); m.update(extra); s.raw=morph(V0,m); s.lo=s.raw[np.unique(BF[:,:,0]),1].min(); s.V=(s.raw-[0,s.lo,0])*.1
        s.J=np.array([(bone(s.raw,HEADB[b])[0]-[0,s.lo,0])*.1 for b in BONES]); s.T=tris(BF[:,:,0]); bw=np.zeros(len(V0)); [bw.__setitem__(int(i),bw[int(i)]+w) for b in('breast.L','breast.R') for i,w in wts[b]]; k=np.clip(bw*1.6,0,1); s.V=smooth(s.V,s.T,70 if sex=='female' else 8,.5,1-k); s.N=normals(s.V,s.T); s.eye=s.J[BI['eyeL']]
    def d(s,mix):
        r=np.zeros_like(V0)
        for n,w in mix.items():
            I,X=target(n); r[I]+=X*w*.1
        return r
RF={'caucasian':.55,'asian':.2,'african':.25}
def expr(p):
    r='caucasian'; e=lambda n:f'expression/units/{r}/'+n
    return [p.d({e('eye-left-closure'):1,e('eye-right-closure'):1}),p.d({e('mouth-corner-puller'):.9,e('mouth-elevation'):.10,e('mouth-part-later'):.25,'cheek/l-cheek-volume-incr':.25,'cheek/r-cheek-volume-incr':.25,e('eye-left-slit'):.35,e('eye-right-slit'):.35}),p.d({e('mouth-open'):.85}),p.d({e('eyebrows-left-up'):.9,e('eyebrows-right-up'):.9})]
IDENT={'aankh':{**both('eyes/*-eye-scale-incr',.8)},'naak':{'nose/nose-scale-horiz-incr':.7,'nose/nose-volume-incr':.3},'honth':{'mouth/mouth-upperlip-volume-incr':.8,'mouth/mouth-lowerlip-volume-incr':.8},'jabda':{'head/head-square':.7,'chin/chin-width-incr':.5},'gaal':{**both('cheek/*-cheek-volume-incr',1.),'head/head-fat-incr':.4},'umra':{'head/head-age-incr':1.0},'thuddi':{'chin/chin-prominent-incr':.8,'chin/chin-height-incr':.5},'naaklambi':{'nose/nose-scale-vert-incr':.6,'nose/nose-hump-incr':.5}}
# ---- vertex pack
class Mesh:
    def __init__(s,V,T,W,uv=None,N=None,col=None): s.V=np.asarray(V,float); s.T=np.asarray(T,int); s.W=np.asarray(W,float); s.uv=np.zeros((len(V),2)) if uv is None else uv; s.N=normals(s.V,s.T) if N is None else N; s.c=np.tile([1.,0,0,0],(len(V),1)) if col is None else col
    def pack(s,mor=None):
        o=np.argsort(-s.W,axis=1)[:,:4]; w=np.take_along_axis(s.W,o,1); w/=np.maximum(w.sum(1,keepdims=True),1e-6); wi=np.floor(w*255+.5).astype(int); wi[:,0]+=255-wi.sum(1)
        dt=[('p','<i2',4),('uv','<i2',2),('n','i1',4),('b','u1',4),('w','u1',4),('c','u1',4)]+([('m','i1',12)] if mor is not None else [])
        a=np.zeros(len(s.V),dt); a['p'][:,:3]=np.clip(np.round(s.V/2*32767),-32767,32767);a['uv']=np.clip(np.round(s.uv/4*32767),-32767,32767); a['n'][:,:3]=np.clip(s.N*127,-127,127);a['b']=o;a['w']=np.clip(wi,0,255);a['c']=np.clip(s.c*255,0,255)
        if mor is not None: a['m']=np.clip(np.concatenate(mor,1)/.03*127,-127,127)
        return a
def sub(V,T,A):  # midpoint subdivision with attributes
    e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.reshape(3,-1)+len(V)
    V2=np.concatenate([V,(V[u[:,0]]+V[u[:,1]])/2]); A2=np.concatenate([A,(A[u[:,0]]+A[u[:,1]])/2]); a,b,c=T.T; x,y,z=inv
    return V2,np.concatenate([np.stack(q,1) for q in((a,x,z),(x,b,y),(z,y,c),(x,y,z))]),A2
def adj(T,n):
    from scipy.sparse import coo_matrix; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); M.data[:]=1; return M,np.maximum(np.asarray(M.sum(1)).ravel(),1)
def smooth(V,T,k,l=.5,keep=None):
    M,d=adj(T,len(V))
    for _ in range(k):
        Q=M@V/d[:,None]; V=V+(Q-V)*l*(1 if keep is None else (1-keep)[:,None])
    return V
def compact(V,T,*A):
    u,i=np.unique(T,return_inverse=True); return (V[u],i.reshape(-1,3))+tuple(a[u] for a in A)
def clip(V,T,A,s): # keep s>0, cutting triangles exactly on the hem
    V=list(V);A=list(A);s=list(s);out=[];E={}
    def cut(i,j):
        k=(min(i,j),max(i,j))
        if k not in E: t=s[i]/(s[i]-s[j]); E[k]=len(V); V.append(V[i]+(V[j]-V[i])*t); A.append(A[i]+(A[j]-A[i])*t); s.append(0.)
        return E[k]
    for t in T:
        p=[x for x in t]; q=[]
        for a,b in((0,1),(1,2),(2,0)):
            i,j=p[a],p[b]
            if s[i]>0:q.append(i)
            if (s[i]>0)!=(s[j]>0): q.append(cut(i,j))
        for k in range(1,len(q)-1): out.append((q[0],q[k],q[k+1]))
    V,T,A,s=compact(np.array(V),np.array(out),np.array(A),np.array(s)); return V,T,A,s
def rim(m,d=.006): # hem thickness: fold the border inwards
    T=m.T; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=np.sort(e,1); u,i,c=np.unique(k,axis=0,return_inverse=True,return_counts=True); b=e[c[i.ravel()]==1]
    if not len(b): return m
    ids=np.unique(b); mp=np.full(len(m.V),-1); mp[ids]=len(m.V)+np.arange(len(ids)); VV=m.V[ids]-m.N[ids]*d; q=np.concatenate([np.stack([b[:,1],b[:,0],mp[b[:,0]]],1),np.stack([b[:,1],mp[b[:,0]],mp[b[:,1]]],1)])
    r=Mesh(np.concatenate([m.V,VV]),np.concatenate([T,q]),np.concatenate([m.W,m.W[ids]]),np.concatenate([m.uv,m.uv[ids]]),np.concatenate([m.N,m.N[ids]]),np.concatenate([m.c,m.c[ids]*[.72,1,1,1]])); return r
LOD=0
ARM=lambda W:W[:,[BI[s+n] for s in 'LR' for n in('uarm','farm','hand','fing','ftip')]].sum(1)
def armt(p,V): # signed arm parameter in metres from the shoulder
    r=np.full(len(V),-9.)
    for s,sg in(('L',1),('R',-1)):
        a,b,c=p.J[BI[s+'uarm']],p.J[BI[s+'farm']],p.J[BI[s+'hand']]; la=np.linalg.norm(b-a); d1=(b-a)/la; d2=(c-b)/np.linalg.norm(c-b); t1=(V-a)@d1; t2=la+(V-b)@d2; t=np.where(t1<la,t1,np.maximum(t2,la)); ds=np.where(t1<la,np.linalg.norm(V-a-np.outer(t1,d1),axis=1),np.linalg.norm(V-b-np.outer(t2-la,d2),axis=1)); side=(V[:,0]*sg>0.02)&(ds<np.where(t1<.05,.13,.092)); r=np.where(side,t,r)
    return r
def shell(p,sel,off,ease=6,nsub=1,fold=.003,ff=11,seed=0,keepw=None):
    if not hasattr(p,'VS'):
        ch=p.J[BI['chest']]; w=ss(.0,.05,p.V[:,2]-ch[2])*ss(ch[1]-.10,ch[1]+.02,p.V[:,1])*ss(ch[1]+.22,ch[1]+.12,p.V[:,1])*(ARM(W0)[:len(p.V)]<.3); s_=smooth(p.V.copy(),p.T,16); p.VS=p.V+(s_-p.V)*w[:,None]; p.NS=normals(p.VS,p.T)
    pV,pN=p.VS,p.NS
    F=BF[:,:,0]; f=F[sel(p.V)[F].all(1)]; T=tris(f); V,T,W,N=compact(pV,T,W0,pN); V=V+N*(off(V) if callable(off) else off)[:,None] if callable(off) else V+N*off
    body=cKDTree(pV[np.unique(F)]); 
    for i in range(0 if LOD else nsub): V,T,W=sub(V,T,W)
    ease=ease//2 if LOD else ease
    V=smooth(V,T,ease); n=normals(V,T); V=V+n*folds(V,fold,ff,seed)[:,None]; V=smooth(V,T,1,.4)
    # push out of the body
    d,i=body.query(V); bi=np.unique(F)[i]; 
    for it in range(3):
        if it: V=smooth(V,T,2,.5); d,i=body.query(V); bi=np.unique(F)[i]
        g=((V-pV[bi])*pN[bi]).sum(1); V=V+pN[bi]*np.clip(.0068-g,0,.05)[:,None]
    return V,T,W
def cuv(V): return np.stack([np.arctan2(V[:,0],V[:,2])*.17,V[:,1]],1)
def garment(V,T,W,scal,slot=0,gold=.0): # scal: list of hem functions (metres, >0 inside)
    s=np.min(np.stack([f(V) for f in scal]),0); V,T,A,s=clip(V,T,np.concatenate([W,V],1),s); W=A[:,:W.shape[1]]
    s=np.min(np.stack([f(V) for f in scal]),0); m=Mesh(V,T,W,cuv(V)); m.c=np.stack([np.ones(len(V)),np.clip(s/.25,0,1),np.full(len(V),slot/8),np.full(len(V),gold)],1); return rim(m)
def lathe(p,y0,y1,flare,ease=.012,pleat=0,npl=40,ny=34,na=160,legs=1.,fold=.004,seed=0,zoff=0,square=None,hipkeep=.0):
    if LOD: ny//=2; na=max(48,na//4); pleat*=.6; npl=min(npl,12)
    ys=y1+(y0-y1)*np.linspace(0,1,ny)**.9; an=np.linspace(0,2*np.pi,na+1); D=np.stack([np.sin(an),np.cos(an)],1); vv=np.unique(BF[:,:,0]); A=(ARM(W0)[vv]<.25); P=p.V[vv][A]; R=[]; pr=None
    for y in ys:
        q=P[abs(P[:,1]-y)<.022]; q=q[:,[0,2]]-[0,zoff]; r=(q@D.T).max(0) if len(q)>5 else pr; 
        if pr is not None: r=np.maximum(r,pr*.985 if y<p.J[0][1]+.05 else 0)
        pr=r; R.append(r)
    R=np.array(R); R=gaussian_filter(R,(1.2,2.0),mode=('nearest','wrap')); t=np.linspace(0,1,ny)[:,None]**.9; H=(y1-y0); rr=R+ease+flare*t**1.25+pleat*t**.8*np.cos(an*npl)[None]*(.75+.25*np.sin(an*7))
    X=rr*np.sin(an);Z=rr*np.cos(an)+zoff; V=np.stack([X,np.broadcast_to(ys[:,None],X.shape),Z],2).reshape(-1,3); idx=np.arange(ny*(na+1)).reshape(ny,na+1); a=idx[:-1,:-1].ravel();b=idx[1:,:-1].ravel();c=idx[1:,1:].ravel();d=idx[:-1,1:].ravel(); T=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])
    n=normals(V,T); w=folds(V,fold,8,seed)*np.repeat(t.ravel(),na+1); V=V+n*w[:,None]; V[idx[:,-1]]=V[idx[:,0]]; n=normals(V,T); m=(n[idx[:,0]]+n[idx[:,-1]])/2; n[idx[:,0]]=n[idx[:,-1]]=m
    y=V[:,1]; hy=p.J[0][1]; k=ss(hy+.06,hy-.38,y)*legs; sx=ss(-.13,.13,V[:,0]); kn=ss(p.J[BI['Lshin']][1]+.06,p.J[BI['Lshin']][1]-.16,y)*.55*(legs>.9); W=np.zeros((len(V),len(BONES))); up=ss(hy+.0,hy+.14,y); W[:,0]=(1-k)*(1-up); W[:,1]=(1-k)*up; W[:,BI['Lthigh']]=k*sx*(1-kn);W[:,BI['Rthigh']]=k*(1-sx)*(1-kn);W[:,BI['Lshin']]=k*sx*kn;W[:,BI['Rshin']]=k*(1-sx)*kn
    m=Mesh(V,T,W,np.stack([np.tile(an*.2,ny),y],1),n); m.c=np.stack([np.ones(len(V)),np.clip((y-y0)/.25,0,1),np.zeros(len(V)),np.ones(len(V))],1); return m
def join(ms):
    o=0;T=[]
    for m in ms: T.append(m.T+o); o+=len(m.V)
    return Mesh(np.concatenate([m.V for m in ms]),np.concatenate(T),np.concatenate([m.W for m in ms]),np.concatenate([m.uv for m in ms]),np.concatenate([m.N for m in ms]),np.concatenate([m.c for m in ms]))
