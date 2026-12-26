# मूर्तिकार: base mesh, targets, skeleton (MakeHuman CC0 assets)
import numpy as np, json, os, ctypes, functools
D='./makehumancommunity/makehuman/makehuman/data/'
L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/ras.so')
fp=np.ctypeslib.ndpointer(np.float32,flags='C'); ip=np.ctypeslib.ndpointer(np.int32,flags='C')
L.ras.argtypes=[ctypes.c_int]*3+[ip,fp,ctypes.c_int,fp,fp,fp,ctypes.c_int]
def ras(W,H,t,xyz,at,cull=0,zb=None,out=None):
    at=np.ascontiguousarray(at,np.float32); K=at.shape[1]
    if zb is None: zb=np.full(W*H,-1e9,np.float32); out=np.zeros(W*H*K,np.float32)
    L.ras(W,H,len(t),np.ascontiguousarray(t,np.int32).ravel(),np.ascontiguousarray(xyz,np.float32).ravel(),K,at.ravel(),zb,out,cull); return out.reshape(H,W,K),zb.reshape(H,W)
@functools.lru_cache(None)
def base():
    V=[];VT=[];G={};c=None
    for l in open(D+'3dobjs/base.obj'):
        s=l.split()
        if not s: continue
        if s[0]=='v': V.append([float(x) for x in s[1:4]])
        elif s[0]=='vt': VT.append([float(x) for x in s[1:3]])
        elif s[0]=='g': c=s[1]
        elif s[0]=='f': G.setdefault(c,[]).append([[int(y) for y in (x.split('/')+['1'])[:2]] for x in s[1:5]])
    return np.array(V),np.array(VT),{k:np.array(v)-1 for k,v in G.items()}
@functools.lru_cache(None)
def target(n):
    I=[];X=[]
    for l in open(D+'targets/'+n+'.target'):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); I.append(int(a[0])); X.append([float(x) for x in a[1:4]])
    return np.array(I,int),np.array(X).reshape(-1,3)
def morph(V,mix):
    V=V.copy()
    for n,w in mix.items():
        if not w: continue
        I,X=target(n)
        if len(I): V[I]+=X*w
    return V
def both(n,w): return {n.replace('*','l'):w,n.replace('*','r'):w}
skel=json.load(open(D+'rigs/default.mhskel')); wts=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def joint(V,n): return V[skel['joints'][n]].mean(0)
def bone(V,b): return joint(V,skel['bones'][b]['head']),joint(V,skel['bones'][b]['tail'])
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def tris(F): return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def macro(sex,race,age=0.0,muscle=0,weight=0,prop=.6,height=0):
    m={}
    for r,w in race.items():
        m[f'macrodetails/{r}-{sex}-young']=w*(1-age); m[f'macrodetails/{r}-{sex}-old']=w*age
    mu=['averagemuscle','maxmuscle','minmuscle']; we=['averageweight','maxweight','minweight']
    for ag,aw in (('young',1-age),('old',age)):
        if aw==0: continue
        a=abs(muscle);b=abs(weight); M=mu[1 if muscle>0 else 2]; Wt=we[1 if weight>0 else 2]
        for mn,mw in ((mu[0],1-a),(M,a)):
            for wn,ww in ((we[0],1-b),(Wt,b)):
                if mw*ww>0: 
                    k=f'macrodetails/universal-{sex}-{ag}-{mn}-{wn}'; m[k]=m.get(k,0)+aw*mw*ww
                    if prop: 
                        k=f'macrodetails/proportions/{sex}-{ag}-{mn}-{wn}-idealproportions'; m[k]=m.get(k,0)+aw*mw*ww*prop
                    if height:
                        k=f'macrodetails/height/{sex}-{ag}-{mn}-{wn}-'+('maxheight' if height>0 else 'minheight'); m[k]=m.get(k,0)+aw*mw*ww*abs(height)
    return m
