# असली फ़ोटो की त्वचा (Rocketbox, MIT) हमारे चेहरे के नक्शे पर: नाप के निशानों से मोड़कर
import sys; sys.path.insert(0,'./lao/model/kaam'); import numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
def lao(name,sex):
    import rb; rb.CH.clear(); rb.CH['bas']=1; rb.bana(name,'_x',sex); return dict(rb.CH)
def nishan(P,e,smile=None,my=None,mw=None):
    mid=abs(P[:,0])<.006; f=P[mid]; nz=f[(f[:,1]<e[1]-.015)&(f[:,1]>e[1]-.055)]; nt=nz[np.argmax(nz[:,2])]
    if my is None: jw=smile[1]/smile[1].max(); lo=mid&(jw>.55)&(P[:,2]>nt[2]-.035)&(P[:,1]<nt[1]-.012); my=np.percentile(P[lo][:,1],97)+.002; q=(abs(P[:,1]-my)<.010)&(P[:,2]>nt[2]-.05)&(abs(P[:,0])<.036); sm=smile[0]*q; mw=np.average(abs(P[:,0]),weights=sm**4+1e-30)
    c=f[(f[:,1]<my-.018)&(f[:,1]>my-.060)&(f[:,2]>nt[2]-.045)]; cy=c[:,1].min(); w=P[(abs(P[:,1]-(e[1]-.03))<.008)&(P[:,2]>e[2]-.05)]; return dict(ny=nt[1],nz=nt[2],my=my,mw=mw,cy=cy,fw=np.percentile(abs(w[:,0]),97))
def lagao(P,N,ok,e,my,mw,name,sex,S):
    C=lao(name,sex); h=(C['km']==1)&(C['ey']<.5); T=C['T'][h[C['T']].all(1)]; r=np.random.default_rng(1); A=C['P'][T]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); nr=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); keep=A[:,:,2].mean(1)>C['eO'][2]-.075; T=T[keep]; ar=ar[keep]; i=r.choice(len(T),260000,p=ar/ar.sum()); b=r.dirichlet((1,1,1),len(i)); Q=(C['P'][T[i]]*b[...,None]).sum(1); U=(C['uv'][T[i]]*b[...,None]).sum(1)
    a=nishan(C['P'][h],C['eO'],(C['smile'][h],C['jaw'][h])); fr=ok&(P[...,2]>e[2]-.075)&(P[...,1]<e[1]+.10)&(P[...,1]>my-.12); o=nishan(P[fr],e,my=my,mw=mw); print('निशान',{k:(round(a[k],3),round(o[k],3)) for k in a})
    p=P[fr].copy(); y=[my-.12,o['cy'],my,o['ny'],e[1],e[1]+.10]; ya=[a['my']-.12,a['cy'],a['my'],a['ny'],C['eO'][1],C['eO'][1]+.10]; Y=np.interp(p[:,1],y,ya)
    kx=np.interp(p[:,1],[my-.05,my,o['ny'],e[1]],[1,a['mw']/o['mw'],1,1]); x=abs(p[:,0]); k=np.interp(x,[0,o['mw'],o['fw'],.12],[0,1,1,1]); far=np.interp(x,[mw,o['fw']],[0,1]); X=p[:,0]*(kx*(1-far)+a['fw']/o['fw']*far); Z=(p[:,2]-o['nz'])+a['nz']
    _,ix=cKDTree(Q*[1,1,.55]).query(np.c_[X,Y,Z]*[1,1,.55]); uv=U[ix]; hc=C['hc'].astype(float); H=hc.shape[0]; col=np.zeros((S,S,3)); co=np.stack([mc(hc[...,c],[uv[:,1]*H-.5,uv[:,0]*H-.5],order=1) for c in range(3)],1)/255; col[fr]=co**2.2
    # सबसे आम त्वचा का रंग = 1
    ck=fr&(abs(abs(P[...,0])-.034)<.016)&(abs(P[...,1]-(e[1]-.034))<.013); md=np.median(col[ck],0); rel=col/md; m=fr*np.clip((N[...,2]+.05)/.35,0,1)*np.clip((e[1]+.066-P[...,1])/.022,0,1)*np.clip((P[...,1]-(my-.085))/.03,0,1)*np.clip((.072-abs(P[...,0]))/.016,0,1); return rel,gf(m,3)
