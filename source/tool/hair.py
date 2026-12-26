from maps import *
def hairline(p,V):
    e=p.eye; zc=p.V[(p.V[:,1]>e[1]+.05)&(p.V[:,1]<e[1]+.3)][:,2].mean(); th=np.abs(np.arctan2(np.abs(V[:,0]),V[:,2]-zc+.015)); f=p.sex=='female'
    y=np.interp(th,[0,.45,.85,1.15,1.45,1.75,2.1,2.6,3.14],[.0615 if f else .067,.060 if f else .066,.046 if f else .050,.020,.002,-.006,-.040,-.066,-.070]); return V[:,1]-e[1]-y
def ctx(p):
    u=np.unique(BF[:,:,0]); u=u[(p.V[u,1]>.85)&(armt(p,p.V[u])<.14)]; ear=W0[u,BI['head']]>.5; return cKDTree(p.V[u]),p.V[u],p.N[u]
def roots(p,n,seed,lo=.0):
    f=p.T; V=p.V; h=hairline(p,V); hd=W0[:,BI['head']]>.6; e=p.eye; ear=(abs(V[:,0])>.066)&(abs(V[:,1]-e[1]+.02)<.045)&(abs(V[:,2]-(V[:,2][hd].min()+.09))<.045); k=(h[f]>lo).all(1)&hd[f].all(1); f=f[k]; a=np.linalg.norm(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]),axis=1); r=np.random.default_rng(seed); i=r.choice(len(f),n,p=a/a.sum()); u=r.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]; w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1); return (V[f[i]]*w[...,None]).sum(1),(p.N[f[i]]*w[...,None]).sum(1),r
def cards(p,P,N,r,length,*a,**k):
    if LODH: j=np.random.default_rng(1).permutation(len(P))[:max(8,int(len(P)*.38))]; P,N=P[j],N[j]; length=length if np.isscalar(length) else length[j]; a=list(a); a[1]=(a[1] if np.isscalar(a[1]) else a[1][j])+.0035; a[2]=a[2]*2.1; k['steps']=max(5,int(k.get('steps',14)*.5))
    return cards_(p,P,N,r,length,*a,**k)
LODH=0
def cards_(p,P,N,r,length,flow,off,width,wave=0,curl=0,steps=14,grav=.5,stiff=.6,gather=None,gpt=None,taper=.45,parts=4):
    tr,bv,bn=ctx(p); n=len(P); Q=P-N*.001; D=flow(P,N); D/=np.linalg.norm(D,axis=1,keepdims=True); pts=[];nr=[];ds=[]; ph=r.random(n)*6.28; L_=length*(1 if np.isscalar(length) else 1); st=L_/steps; st=np.broadcast_to(st,(n,))[:,None]
    for k in range(steps+1):
        d,i=tr.query(Q); nn=bn[i]; g=((Q-bv[i])*nn).sum(1); lay=off*min(1,k/2.5); need=np.clip(lay-g,0,.05); need=np.where(d<.09,need,0); Q=Q+nn*need[:,None]; hug=np.clip(g-lay-.002,0,.03)*((.75*ss(.03,.07,np.linalg.norm(gpt()-Q,axis=1))) if gpt is not None else .55)*np.where(gpt is not None,1.,ss(p.eye[1]-.05,p.eye[1]+.01,Q[:,1])); Q=Q-nn*(hug*(d<.12))[:,None]; pts.append(Q.copy()); nr.append(nn.copy()); ds.append(D.copy())
        F=flow(Q,nn) if gather is None else gather(Q,nn,k/steps); D=D*stiff+F*(1-stiff)+np.array([0,-grav*.35,0]); 
        if wave or curl: t=k/steps; D=D+np.stack([np.sin(ph+t*wave),0*ph,np.cos(ph*1.3+t*wave)],1)*curl
        near=d<.05; inn=(D*nn).sum(1); D=D-nn*(np.minimum(inn,0)*near)[:,None]; D/=np.linalg.norm(D,axis=1,keepdims=True); Q=Q+D*(st if gpt is None else np.minimum(st,np.linalg.norm(gpt()-Q,axis=1)[:,None]*.6))
    pts=np.array(pts);nr=np.array(nr);ds=np.array(ds); s=np.cross(ds,nr); s/=np.maximum(np.linalg.norm(s,axis=2,keepdims=True),1e-6)
    for k in range(1,len(s)): f=np.sign((s[k]*s[k-1]).sum(1));f[f==0]=1; s[k]*=f[:,None]; s[k]=s[k]*.5+s[k-1]*.5; s[k]/=np.linalg.norm(s[k],axis=1,keepdims=True)
    nr2=np.cross(s,ds); sg=np.sign((nr2*nr).sum(2,keepdims=True)); sg[sg==0]=1; nr2*=sg; nr2=nr2*.6+nr*.4; nr2/=np.linalg.norm(nr2,axis=2,keepdims=True); t=np.linspace(0,1,steps+1); w=width*(1-taper*t**2)*(.65+.35*np.minimum(t*6,1)); col=r.integers(0,parts,n); tint=r.random(n)
    V=np.concatenate([pts-s*w[:,None,None],pts+s*w[:,None,None]],2).transpose(1,0,2).reshape(-1,3); NN=np.concatenate([nr2-s*.35,nr2+s*.35],2).transpose(1,0,2).reshape(-1,3); NN/=np.linalg.norm(NN,axis=1,keepdims=True); u=np.stack([(col+.03)/parts,(col+.97)/parts],1); uv=np.stack([np.repeat(u[:,None,:],steps+1,1).reshape(-1),np.repeat(np.tile(t,n),2)],1)
    b=np.arange(n)[:,None]*(steps+1)*2+np.arange(steps)[None]*2; b=b.ravel(); T=np.concatenate([np.stack([b,b+1,b+3],1),np.stack([b,b+3,b+2],1)])
    W=np.zeros((len(V),len(BONES))); ny=p.J[BI['neck']][1]; k=ss(ny+.03,ny-.12,V[:,1]); k2=ss(ny-.12,ny-.32,V[:,1]); W[:,BI['head']]=1-k; W[:,BI['chest']]=k*(1-.6*k2); W[:,BI['spine2']]=k*.6*k2
    c=np.stack([np.repeat(tint,(steps+1)*2),np.full(len(V),np.clip(off/.016,0,1)) if np.isscalar(off) else np.repeat(np.clip(off/.016,0,1),(steps+1)*2),np.zeros(len(V)),np.zeros(len(V))],1); return Mesh(V,T,W,uv,NN,c)
def tube(path,rad,nseg=10,uvr=6,W=None,tint=.5):
    path=np.array(path); d=np.gradient(path,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.cross(d,[0,0,1.]); a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6); b=np.cross(d,a); an=np.linspace(0,2*np.pi,nseg+1); rad=np.broadcast_to(rad,(len(path),)); V=(path[:,None]+rad[:,None,None]*(a[:,None]*np.cos(an)[None,:,None]+b[:,None]*np.sin(an)[None,:,None])); N=(V-path[:,None])/np.maximum(rad,1e-5)[:,None,None]; n=len(path); i=np.arange(n*(nseg+1)).reshape(n,nseg+1); T=np.concatenate([np.stack([i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel()],1),np.stack([i[:-1,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()],1)]); uv=np.stack([np.tile(an/6.283,n)*.24+.005,np.repeat(np.linspace(0.02,.5,n),nseg+1)*1.0],1); V=V.reshape(-1,3); m=Mesh(V,T,W(V),uv,N.reshape(-1,3)); m.c=np.tile([tint,.9,1.,0],(len(V),1)); return m
def hw(p): 
    def f(V): W=np.zeros((len(V),len(BONES))); ny=p.J[BI['neck']][1]; k=ss(ny+.05,ny-.10,V[:,1]); k2=ss(ny-.12,ny-.32,V[:,1]); W[:,5]=1-k;W[:,3]=k*(1-.6*k2);W[:,2]=k*.6*k2; return W
    return f
def styles(p):
    e=p.eye; part=.012; O={}
    def fopen(Q,N):
        s=np.sign(Q[:,0]-part+1e-6); top=ss(e[1]+.05,e[1]+.115,Q[:,1]); fr=ss(e[2]-.115,e[2]-.03,Q[:,2])*ss(e[1]-.30,e[1]-.06,Q[:,1]); lo=ss(e[1]-.02,e[1]-.09,Q[:,1]); return np.stack([s*(1.0*top+.10*(1-lo)+.75*fr)-(Q[:,0]-s*.062)*15*lo,.05*top-1.0*(1-top)*(1-.55*fr)-.05,-.75*top-1.55*fr-.06+lo*np.where(Q[:,2]>e[2]-.085,.75,-.55)],1)
    ms=[]
    for off,n,l,w,sd in((.004,420,.40,.0125,1),(.0085,420,.44,.0115,2),(.013,340,.47,.0100,3)):
        P,N,r=roots(p,n,sd); ln=l*(.82+.3*r.random(n)); ms.append(cards(p,P,N,r,ln,fopen,off+r.random(n)*.003,w,wave=9,curl=.09,steps=18,grav=.55,stiff=.42))
    P,N,r=roots(p,60,9,-.003); k=hairline(p,P)<.012; P,N=P[k],N[k]; 
    if len(P): ms.append(cards(p,P,N,r,.055*(.6+.6*r.random(len(P))),fopen,.003,.0022,steps=8,grav=.4,stiff=.8,wave=5,curl=.2))
    O['khule']=join(ms)
    # braid
    _tr,_bv,_bn=ctx(p); _m=(abs(_bv[:,0])<.03); nape=lambda y:_bv[_m&(abs(_bv[:,1]-y)<.012)][:,2].min(); gy=p.J[BI['neck']][1]+.075; gp=np.array([0,gy,nape(gy)-.014])
    def fg(Q,N,t=0): d=gp-Q; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-4); s=np.sign(Q[:,0]-part+1e-6); fr=ss(e[2]-.10,e[2]-.02,Q[:,2]); top=ss(e[1]+.03,e[1]+.10,Q[:,1])*ss(.45,.05,t); return d*(1-.6*top)[:,None]+np.stack([s*(.55*top+.5*fr),.05*top+.30*fr,-1.0*fr],1)
    ms=[]
    for off,n,w,sd in((.0035,520,.0125,11),(.007,420,.0105,12)):
        P,N,r=roots(p,n,sd); dist=np.linalg.norm(P-gp,axis=1); ln=np.maximum(dist*1.13,.05); ms.append(cards(p,P,N,r,ln,fg,off+r.random(n)*.002,w,steps=13,grav=.0,stiff=.45,gather=fg,gpt=lambda:gp,taper=.6))
    P,N,r=roots(p,70,19,-.003);k=hairline(p,P)<.012;P,N=P[k],N[k]; ms.append(cards(p,P,N,r,.06*(.6+.7*r.random(len(P))),fopen,.003,.0018,steps=8,grav=.5,stiff=.8,wave=5,curl=.25))
    flat=ms; t=np.linspace(0,1,90); Lb=.46; tr,bv,bn=ctx(p); cen=np.stack([0*t+.0,gp[1]+.004-Lb*t,gp[2]-.004+0*t],1); 
    for k in range(len(t)): d,i=tr.query(cen[k]); g=((cen[k]-bv[i])*bn[i]).sum(); cen[k]+=bn[i]*max(0,.026-g) if d<.1 else 0
    cen=gaussian_filter(cen,(5,0),mode='nearest'); cen[:,2]=np.minimum(cen[:,2],gp[2]+.03); bra=[]; am=.0125*(1-.5*t)*ss(-.02,.05,t+.01); 
    for k in range(3):
        a=t*6.283*8+k*2.094; bra.append(tube(cen+np.stack([np.sin(a)*am*1.25,0*a,np.sin(2*a)*am*.62],1),.0118*(1-.55*t)*(ss(1.03,.93,t)*.8+.2),9,W=hw(p),tint=.35+.15*k))
    bra.append(tube(np.stack([0*t[:12],cen[-1,1]+.004-np.linspace(0,.05,12),cen[-1,2]+0*t[:12]],1),np.linspace(.008,.0125,12)*(1-np.linspace(0,1,12)**3*.85),9,W=hw(p),tint=.4)); O['choti']=join(flat+bra)
    # bun
    by=gp[1]+.035; bc=np.array([0,by,nape(by)-.016]); th=np.linspace(0,6.283*3.2,120); bun=[tube(bc+np.stack([np.cos(th)*(.034-.0062*th/6.283),np.sin(th)*(.034-.0062*th/6.283),-.008-.0085*th/6.283+0*th],1),.0145,10,W=hw(p),tint=.45)]
    gp0=gp.copy(); gp=bc+np.array([0,0,.012]); ms=[]
    def fb(Q,N,t=0): d=gp-Q; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-4); fr=ss(e[2]-.10,e[2]-.02,Q[:,2]); return d+np.stack([np.sign(Q[:,0])*.5*fr,.45*fr,-1.0*fr],1)
    for off,n,w,sd in((.0035,520,.0125,21),(.0065,380,.0105,22)):
        P,N,r=roots(p,n,sd); ln=np.maximum(np.linalg.norm(P-gp,axis=1)*1.12,.04); ms.append(cards(p,P,N,r,ln,fb,off+r.random(n)*.002,w,steps=12,grav=0,stiff=.45,gather=fb,gpt=lambda:gp,taper=.5))
    P,N,r=roots(p,70,29,-.003);k=hairline(p,P)<.012;P,N=P[k],N[k]; ms.append(cards(p,P,N,r,.07*(.6+.7*r.random(len(P))),fopen,.003,.0018,steps=8,grav=.5,stiff=.8,wave=5,curl=.25)); O['juda']=join(ms+bun)
    # short
    def fsh(Q,N): 
        top=ss(e[1]+.055,e[1]+.10,Q[:,1]); fr=ss(e[2]-.10,e[2]-.02,Q[:,2]); return np.stack([.65*top,(.38*top*fr-.75*(1-top)),(.55*fr-.75*(1-fr))*top-.55*(1-top)],1)+N*(.10*top+.16*fr*top)[:,None]
    ms=[]
    for off,n,sd,k0 in((.003,560,31,.55),(.007,560,32,.8),(.011,420,33,1.)):
        P,N,r=roots(p,n,sd); top=ss(e[1]+.045,e[1]+.10,P[:,1]); ln=(.018+.046*top*k0)*(.75+.5*r.random(n)); ms.append(cards(p,P,N,r,ln,fsh,(.0025+off*top)+r.random(n)*.002,.0078,steps=7,grav=.12,stiff=.72,wave=5,curl=.12,taper=.75))
    O['chhote']=join(ms)
    ms=[]
    for off,n,l,sd in((.005,460,.17,41),(.012,460,.20,42),(.020,380,.21,43)):
        P,N,r=roots(p,n,sd); ln=l*(.75+.4*r.random(n)); ms.append(cards(p,P,N,r,ln,fopen,off+r.random(n)*.005,.0095,wave=26,curl=.62,steps=18,grav=.7,stiff=.6,taper=.3))
    O['ghunghrale']=join(ms); return O
def strandtex(S=1024):
    im=Image.new('L',(S,S)); lu=np.zeros((S,S)); al=np.zeros((S,S)); r=np.random.default_rng(4); cw=S//4
    for c in range(4):
        n=[46,40,34,27][c]
        for i in range(n):
            x0=(r.random()*.86+.07); x1=np.clip(x0+r.normal(0,.10),.05,.95); y1=min(1,.70+.42*r.random()) if r.random()<.8 else r.uniform(.4,.8); w=r.uniform(1.4,3.6); y=np.arange(int(y1*S)); t=y/S; x=(c+(x0+(x1-x0)*t+.018*np.sin(t*r.uniform(5,14)+r.random()*6)))*cw; b=r.uniform(.45,1.); ww=w*(1-ss(y1-.18,y1,t)*.8)
            for dx in range(-4,5): 
                xi=np.floor(x+dx).astype(int); a=np.clip(ww/2+.6-abs(xi+.5-x),0,1); xi=np.clip(xi,c*cw+2,(c+1)*cw-3); m=a>al[y,xi]*.85; lu[y[m],xi[m]]=b*(1-.25*abs(dx)/4); al[y,xi]=np.maximum(al[y,xi],a)
    lu=np.where(al>0,lu,gaussian_filter(lu,3)/np.maximum(gaussian_filter((al>0)*1.,3),.05)); return np.uint8(np.clip(np.stack([lu,al],2),0,1)*255)
