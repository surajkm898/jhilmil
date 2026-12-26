# भारतीय कपड़े: शरीर के नाप से बनी कुर्ती, कुर्ता, साड़ी, दुपट्टा, गमछा (असली शरीर की हड्डियों से जुड़े)
import numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,gaussian_filter1d
from scipy.spatial import ConvexHull,cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Sharir:
    def __init__(s,P,T,W,BN,J):
        s.BN=BN; s.J=J; b=[BN.index(k) for k in('hips','spine1','spine2','chest','neck','Lclav','Rclav','Lthigh','Rthigh','Lshin','Rshin')]; ok=W[:,b].sum(1)>.62; t=T[ok[T].all(1)]; r=np.random.default_rng(1); A=P[t]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); i=r.choice(len(t),260000,p=ar/ar.sum()); w=r.dirichlet((1,1,1),len(i)); s.Q=(A[i]*w[...,None]).sum(1); s.P=P[ok]; s.W=W[ok]; s.kd=cKDTree(s.P); s.C=.0125; Q=s.Q
        s.x0=-.45; s.n=(72,150); ix=np.clip(((Q[:,0]-s.x0)/s.C).astype(int),0,71); iy=np.clip((Q[:,1]/s.C).astype(int),0,149); F=np.full(s.n,-9.); np.maximum.at(F,(ix,iy),Q[:,2]); B=np.full(s.n,-9.); np.maximum.at(B,(ix,iy),-Q[:,2]); s.F=F; s.B=B
        o=np.full(72,0.); m=abs(Q[:,2]-J[3,2])<.07; np.maximum.at(o,ix[m],Q[m,1]); s.T=gaussian_filter1d(o,1)
    def jodo(s,g):
        A=g['P'][g['T']]; r=np.random.default_rng(3); i=r.integers(0,len(A),60000); w=r.dirichlet((1,1,1),len(i)); Q=(A[i]*w[...,None]).sum(1); ix=np.clip(((Q[:,0]-s.x0)/s.C).astype(int),0,71); iy=np.clip((Q[:,1]/s.C).astype(int),0,149); np.maximum.at(s.F,(ix,iy),Q[:,2]+.004); np.maximum.at(s.B,(ix,iy),-Q[:,2]+.004)
    def g(s,M,x,y,p=1):
        i,j=(x-s.x0)/s.C-.5,y/s.C-.5; a,b=int(np.floor(i)),int(np.floor(j)); q=M[max(0,a-p):a+p+2,max(0,b-p):b+p+2]; return q.max() if q.size and q.max()>-5 else np.nan
    def zf(s,x,y): return s.g(s.F,x,y)
    def zb(s,x,y): return -s.g(s.B,x,y)
    def top(s,x): return np.interp(x,s.x0+(np.arange(72)+.5)*s.C,s.T)
    def ghera(s,ys,n):
        """हर ऊँचाई पर शरीर का घेरा"""
        th=np.linspace(-np.pi,np.pi,n,endpoint=False); R=[]; Z=[]
        for y in ys:
            q=s.Q[abs(s.Q[:,1]-y)<.03][:,[0,2]]; h=q[ConvexHull(q).vertices]; cz=(h[:,1].min()+h[:,1].max())/2; h=h-[0,cz]; k=len(h); r=np.zeros(n)
            for i in range(k):
                a,b=h[i],h[(i+1)%k]; e=b-a; d=np.c_[np.sin(th),np.cos(th)]; de=d[:,0]*e[1]-d[:,1]*e[0]; t=(a[0]*e[1]-a[1]*e[0])/np.where(abs(de)<1e-9,1e-9,de); u=(a[0]*d[:,1]-a[1]*d[:,0])/np.where(abs(de)<1e-9,1e-9,de); m=(t>0)&(u>=-1e-6)&(u<=1+1e-6); r[m]=np.maximum(r[m],t[m])
            R.append(r); Z.append(cz)
        return th,np.array(R),np.array(Z)
def jaal(nr,nc,band=False):
    F=[]
    for i in range(nr-1):
        for j in range(nc if band else nc-1): a,b=i*nc+j,i*nc+(j+1)%nc; F+=[(a,b,a+nc),(b,b+nc,a+nc)]
    return np.array(F)
def nrm(P,T,bahar):
    n=np.zeros_like(P); f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(n,T[:,k],f) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; s=np.sign((n*bahar).sum(1)).sum(); return n*(1 if s>=0 else -1)
def ghaghra(S,y0,y1,flare=.12,slit=0,pleat=(0,0),fold=0.,n=40,off=.010,shin=0.,slot=0):
    """कुर्ती/साड़ी/लहँगे का नीचे वाला घेरा"""
    m=max(6,int(round((y0-y1)/.045))); ys=np.linspace(y0,y1,m+1); th,R,Z=S.ghera(np.maximum(ys,.17),n); Z=gaussian_filter1d(Z,1.5,mode='nearest'); R=np.maximum(R,.02); R=gaussian_filter1d(R,1.,axis=1,mode='wrap'); D=ys[0]-ys
    for i in range(1,m+1): R[i]=np.maximum(R[i],R[i-1]+flare*(ys[i-1]-ys[i]) if D[i]>.10 or flare>.2 else np.maximum(R[i],R[i-1]*.0))
    R=gaussian_filter1d(R,.7,axis=0,mode='nearest'); t=ss(0,1,D/(y0-y1))[:,None]; fr=np.clip(1-abs(th)/.42,0,1)**.5; R=R+off*(.35+.65*ss(0,.10,D)[:,None])+.008*t+fold*t*np.sin(th*9+.7*np.sin(th*2)+t*1.4)+pleat[0]*fr*ss(.0,.12,D)[:,None]*(np.sin(th*pleat[1])+.35)
    P=np.stack([np.sin(th)*R,np.repeat(ys[:,None],n,1),Z[:,None]+np.cos(th)*R],-1).reshape(-1,3); T=jaal(m+1,n,True)
    if slit:
        c=[int(round((a+np.pi)/(2*np.pi)*n))%n for a in(-np.pi/2,np.pi/2)]; k=np.arange(len(T))//2; T=T[~(np.isin(k%n,c)&(ys[k//n]<y0-slit))]
    U=np.stack([np.cumsum(np.full((m+1,n),1.),1)*R.mean(1,keepdims=True)*2*np.pi/n,np.repeat((ys-y1)[:,None],n,1)],-1).reshape(-1,2); BN=S.BN; w=np.zeros((len(P),len(BN))); kn=S.J[19,1]; yy=P[:,1]; f=ss(y0-.02,kn-.02,yy)*.93; L=ss(-.075,.075,P[:,0]); q=np.maximum(ss(kn+.10,kn-.22,yy)*shin,ss(kn+.17,kn-.03,yy)*.75*(shin<.5)); w[:,0]=1-f; w[:,BN.index('Lthigh')]=f*L*(1-q); w[:,BN.index('Rthigh')]=f*(1-L)*(1-q); w[:,BN.index('Lshin')]=f*L*q; w[:,BN.index('Rshin')]=f*(1-L)*q; up=ss(y0-.10,y0,yy)*.6; w[:,0]*=1-up; w[:,1]+=up*(1-f)
    return dict(P=P,T=T,U=U,N=nrm(P,T,P-np.c_[P[:,0]*0,P[:,1],np.repeat(Z,n)]),W=w,slot=np.full(len(P),slot),edge=0)
def patti(S,K,nc,ends=(1,1),slot=1,lehar=.005,off=.013,ragad=1.):
    """कपड़े की पट्टी: हर कोने (j) के लिए बिंदुओं की सूची -> शरीर पर लिपटी"""
    P=np.array(K); nr=P.shape[0]; P=gaussian_filter1d(P,.8,axis=0,mode='nearest'); jj=np.linspace(0,1,nc); T=jaal(nr,nc); P0=P.reshape(-1,3); c=np.array([0,0,S.J[3,2]]); N=nrm(P0,T,(P0-c)*[1,0,1]+[0,.15,0]); r=lehar*np.cos(jj*np.pi*(nc-1)); P0=P0+N*np.tile(r,nr)[:,None]; N=nrm(P0,T,(P0-c)*[1,0,1]+[0,.15,0])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P.mean(1),axis=0),axis=1))]; wd=np.linalg.norm(P[:,-1]-P[:,0],axis=1); U=np.stack([np.outer(np.ones(nr),jj*max(.2,wd.mean()*1.5)),np.repeat(np.minimum(d if ends[0] else d+9,(d[-1]-d) if ends[1] else 9)[:,None],nc,1)],-1).reshape(-1,2)
    dd,i=S.kd.query(P0,k=6); g=1/(dd+.01); w=(S.W[i]*g[...,None]).sum(1)/g.sum(1,keepdims=True); BN=S.BN
    for a,b in(('Luarm','chest'),('Ruarm','chest'),('Lclav','chest'),('Rclav','chest'),('neck','chest'),('head','chest')): f=.8 if 'clav' in a else 1; w[:,BN.index(b)]+=w[:,BN.index(a)]*f; w[:,BN.index(a)]*=1-f
    lo=ss(S.J[18,1]+.06,S.J[18,1]-.12,P0[:,1])[:,None]; h=np.zeros_like(w); h[:,0]=.62; L=ss(-.05,.05,P0[:,0]); h[:,BN.index('Lthigh')]=.38*L; h[:,BN.index('Rthigh')]=.38*(1-L); w=w/w.sum(1,keepdims=True)*(1-lo)+h*lo; return dict(P=P0,T=T,U=U,N=N,W=w,slot=np.full(len(P0),slot),edge=1)
def latka(S,x,y0,y1,n,aage,off,z0=None,sat=.25):
    """ऊपर से नीचे लटकता कपड़ा: सतह को छूकर, फिर सीधा नीचे"""
    o=[]; z=z0; q=1 if aage else -1
    for y in np.linspace(y0,y1,n): 
        s=S.zf(x,y) if aage else S.zb(x,y); s=s+q*off if s==s else z; z=s if z is None else (max(s,z-sat*(y0-y1)/n) if aage else min(s,z+sat*(y0-y1)/n)); o.append((x,y,z))
    return o
def dupatta(S,yf,yb,x0=.050,x1=.150,nc=6,off=.015,xs=0.,slot=1):
    """बाएँ कंधे पर दुपट्टा, एक सिरा आगे एक पीछे"""
    K=[]
    for x in np.linspace(x0,x1,nc):
        t=S.top(x)+off*.8; a=latka(S,x+xs,t-.045,yf,13,True,off); b=latka(S,x*1.05,t-.045,yb,13,False,off); K.append(a[::-1]+[(x,t-.008,(a[0][2]*.6+b[0][2]*.4)),(x,t,(a[0][2]+b[0][2])/2),(x,t-.010,(a[0][2]*.4+b[0][2]*.6))]+b)
    return patti(S,np.transpose(np.array(K),(1,0,2)),nc,slot=slot)
def pallu(S,yw,yb,nc=9,off=.014,slot=1):
    """साड़ी का पल्लू: दाईं कमर से बाएँ कंधे, फिर पीछे"""
    K=[]; ts=S.top(.10)
    for j,u in enumerate(np.linspace(0,1,nc)):
        xs=.045+.105*u; t=S.top(xs)+off*.8; a=[]; X0,Y0=-.135+.27*u,yw+.03-.05*u
        for k in np.linspace(0,1,12): x=X0+(xs-X0)*k**1.15; y=Y0+(t-.05-Y0)*k; z=S.zf(x,y); a.append((x,y,(z if z==z else S.zf(x*.8,y))+off))
        b=latka(S,xs*1.04,t-.045,yb,14,False,off); K.append(a+[(xs,t-.008,(a[-1][2]*.6+b[0][2]*.4)),(xs,t,(a[-1][2]+b[0][2])/2),(xs,t-.010,(a[-1][2]*.4+b[0][2]*.6))]+b)
    return patti(S,np.transpose(np.array(K),(1,0,2)),nc,ends=(0,1),slot=slot,lehar=.004)
def gamcha(S,yf,nc=5,off=.021,slot=1):
    """गले में गमछा, दोनों सिरे आगे"""
    o=[]
    for s in(1,-1):
        K=[]
        for x in np.linspace(.055,.118,nc):
            t=S.top(x*s)+off*.8; a=latka(S,x*s,t-.045,yf-(.05 if s>0 else 0),12,True,off); zb=S.zb(x*s*.5,t-.02); zb=(zb if zb==zb else a[0][2]-.14)-off; K.append(a[::-1]+[(x*s,t-.005,a[0][2]*.55+zb*.45),(x*s*.95,t+.002,a[0][2]*.3+zb*.7),(x*s*.6,t+.004-(x-.055)*.9,zb+.002),(x*s*.05,t+.004-(x-.055)*1.3,zb-.004)])
        o.append(patti(S,np.transpose(np.array(K),(1,0,2)),nc,ends=(1,0),slot=slot))
    return o
