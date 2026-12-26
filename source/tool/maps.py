from sculptor import *
def skinmaps(p,S=1024):
    _g=gaussian_filter; k_=S/1024; gaussian_filter_=lambda a,s,**k:_g(a,s*k_,**k); gf_=1
    # per-texel position / normal in rest pose
    uv=BF[:,:,1]; f=BF[:,:,0]; t=np.arange(len(f)*4).reshape(-1,4); T=tris(t); pv=f.ravel(); q=VT[uv.ravel()]; xyz=np.stack([q[:,0]*S,(1-q[:,1])*S,np.zeros(len(q))],1)
    lo=p.d({'mouth/mouth-lowerlip-volume-incr':1}); up=p.d({'mouth/mouth-upperlip-volume-incr':1}); lip=np.linalg.norm(lo,axis=1); lip/=lip.max(); l2=np.linalg.norm(up,axis=1); l2/=l2.max(); lipv=np.clip(np.maximum(lip,l2)*1.7,0,1)
    bnd=[BI[s+n] for s in 'LR' for n in('hand','fing','ftip')]; hand=W0[:,bnd].sum(1)
    M,dg=adj(p.T,len(p.V)); cav=np.zeros(len(p.V)); Vs=smooth(p.V.copy(),p.T,6); cav=np.clip(((Vs-p.V)*p.N).sum(1)/.0022,-1,1)
    o,z=ras(S,S,T,xyz,np.concatenate([p.V[pv],p.N[pv],lipv[pv,None],hand[pv,None],cav[pv,None]],1)); ok=z>-1e8
    P=o[...,:3];n=o[...,3:6]; x,y,zz=P[...,0],P[...,1],P[...,2]; e=p.eye; ax=abs(x); face=(n[...,2]>.05)&(y>e[1]-.13)&(zz>e[2]-.06)
    r=np.random.default_rng(3); nz=lambda s:(lambda a:(a-a.mean())/a.std())(gaussian_filter_(r.standard_normal((S,S)),s,mode='wrap'))
    base=1+.030*nz(1.0)+.030*nz(5)+.045*nz(26)
    spots=r.random((S,S))>1-.00045/k_**2; base-=.9*gaussian_filter_(spots.astype(float),1.1)*face*1.2
    blood=.32+.05*nz(9)+.06*nz(30); dist=lambda cx,cy:np.hypot(ax-cx,y-cy)
    mouth=(p.d({'mouth/mouth-lowerlip-volume-incr':1})!=0).any(1); mv=p.V[mouth&(lipv>.5)]; my=mv[:,1].mean(); mw=abs(mv[:,0]).max(); nt=p.V[np.argmax(np.where(abs(p.V[:,0])<.004,p.V[:,2]*(abs(p.V[:,1]-(e[1]-.035))<.03),-9))]
    blood+=face*(.30*ss(.036,.004,dist(.040,e[1]-.040))+.26*ss(.018,.003,np.hypot(ax,y-nt[1]))); blood+=.25*ss(.012,.0,abs(ax-e[0]-.047))*(y<e[1]+.03)*(y>e[1]-.06)*(ax>.06)*0; blood+=.22*o[...,7]*ss(.1,-.6,o[...,8])
    base*=1-.17*face*ss(.017,.006,np.hypot((ax-e[0])*.72,(y-(e[1]-.012))*1.5)); base*=1-.10*face*ss(.022,.008,np.hypot((ax-e[0])*.7,(y-e[1]-.008)*1.3)); base*=1+.10*np.clip(o[...,8],-1,1)*-1*0+(.12*np.clip(-o[...,8],0,1))-.16*np.clip(o[...,8],0,1)
    li=o[...,6]*face; li=ss(.25,.62,gaussian_filter_(li,1.0)); base*=1-.10*li; lines=nz(.7)*0+np.sin(x*4200+3*nz(6))*.5+.5; base*=1-.16*li*lines**2; rough=.52+.05*nz(3); tz=face*(ss(.022,.004,ax)*ss(e[1]-.09,e[1]-.02,y)); rough-=.09*tz; rough-=.14*li; rough+=.10*(~face)
    # brows as strokes, front projected
    H=1400; sc=H/.16; im=Image.new('L',(H,H//2)); dr=ImageDraw.Draw(im); fem=p.sex=='female'; ew=.0165
    rb=np.random.default_rng(5); cnt=520 if fem else 760
    for i in range(cnt):
        u=rb.random()**.9; bx=e[0]-.0195+u*.047; by=e[1]+(.0205 if fem else .0185)+(.0052 if fem else .0030)*np.sin(min(u*1.25,1.)*np.pi*.72)-(.0055 if fem else .0045)*max(0,u-.58)**1.2*2.2; th=(.0036 if fem else .0050)*(1-.62*u)*(.55+.45*min(u*7,1)); v=rb.uniform(-1,1); by0=by+v*th; ang=np.radians(78-62*u+rb.uniform(-12,12)-22*v); ln=rb.uniform(.0040,.0068)*(1-.25*u)
        for sg in(1,-1):
            pts=[]; X_,Y_=bx,by0
            for k in range(5): pts.append((H/2+sg*X_*sc,H/4-(Y_-e[1])*sc)); a=ang-k*.10; X_+=np.cos(a)*ln/4; Y_+=np.sin(a)*ln/4
            dr.line(pts,fill=int(rb.uniform(90,200)),width=2 if rb.random()<.75 else 3)
    br=np.asarray(im,float)/255; br=np.maximum(br,.0); soft=gaussian_filter(br,7)*.75; br=np.clip(gaussian_filter(br,1.6)*.75+soft,0,1); px=np.clip((H/2+x*sc).astype(int),0,H-1);py=np.clip((H/4-(y-e[1])*sc).astype(int),0,H//2-1); brow=gaussian_filter_(br[py,px]*face,.7)
    # kajal from lid margins
    lid=[]; 
    for sg in(1,-1):
        c=p.J[BI['eyeL' if sg>0 else 'eyeR']]; eg=np.unique(G['helper-l-eye' if sg>0 else 'helper-r-eye'][:,:,0]); c=p.V[eg].mean(0); rad=np.linalg.norm(p.V[eg]-c,axis=1).mean(); bv=np.unique(f); d=np.linalg.norm(p.V[bv]-c,axis=1); lid.append(p.V[bv[(d<rad*1.045)&(p.V[bv][:,2]>c[2]+rad*.15)]])
    p.lid=np.concatenate(lid); d,_=cKDTree(p.lid).query(P.reshape(-1,3)); d=d.reshape(S,S); kaj=np.where(face,ss(.0042,.0013,d-.0012*(y>e[1])*ss(e[0]-.006,e[0]+.016,ax)),0)
    st=(np.random.default_rng(9).random((S,S))>.62)*1.; st=gaussian_filter(st,.55); jaw=ss(my+.012,my-.006,y-.30*np.maximum(ax-.03,0))*ss(my-.085,my-.05,y)*ss(e[2]-.085,e[2]-.05,zz); mus=ss(.0095,.0035,abs(y-(my+.0145-.16*ax)))*ss(mw+.004,mw*.55,ax)*face; stub=np.clip(np.maximum(jaw*.9,mus),0,1)*(1-li)*(y>my-.09); stub=np.where(zz>e[2]-.09,stub,0)
    scalp=np.zeros((S,S)); p.my=my
    ao=np.clip(1-.55*np.clip(o[...,8],0,1)-.0,0,1)
    a=np.stack([np.clip(base*.5,0,1),np.clip(blood,0,1),np.clip(rough,0,1),brow],2); b=np.stack([li,kaj,ao,stub*(.35+.65*st)],2)
    if getattr(p,'photo',None):
        import photo; rel,pm=photo.lagao(P,n,ok,e,my,mw,p.photo,p.sex if p.sex=='x' else ('naari' if fem else 'nar'),S); lu=rel@np.array([.3,.6,.1]); rg=np.log(np.maximum(rel[...,0],.02)/np.maximum(rel[...,1],.02)); bw=np.clip(brow*3,0,1)*0+ss(.030,.016,np.hypot((ax-e[0]-.002)*.62,(y-e[1]-.0215)*1.25))*face
        lu2=np.clip(lu,.06,1.5)**(1/2.2)**.5 if 0 else np.clip(lu,.05,1.6)**.62; hair_=np.clip((.60-lu)/.42,0,1); br2=gaussian_filter_(hair_*bw,.6); a[...,3]=np.where(pm>.4,np.clip(br2*1.05,0,1),a[...,3])
        lf=np.maximum(lu2,br2*.92); a[...,0]=np.clip(a[...,0]*(1-pm)+pm*.5*lf*(.985+.6*(base/gf_-gaussian_filter_(base,6))),0,1); a[...,1]=np.clip(a[...,1]*(1-pm*.75)+pm*.75*np.clip(.34+.62*rg*(1-br2),.05,.95),0,1)
        eyr=ss(.021,.013,np.hypot((ax-e[0])*.80,(y-e[1])*1.5)); b[...,1]=b[...,1]*(1-.35*pm); b[...,2]=np.clip(b[...,2]*(1-.25*pm)+.25*pm,0,1); b[...,0]*=1-.35*pm
    # dilate islands
    from scipy.ndimage import distance_transform_edt; ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); a=a[ix[0],ix[1]]; b=b[ix[0],ix[1]]
    return np.uint8(a*255),np.uint8(b*255)
def eyes(p):
    ms=[]
    for s,g in(('eyeL','helper-l-eye'),('eyeR','helper-r-eye')):
        q=p.V[np.unique(G[g][:,:,0])]; c=q.mean(0); r=np.linalg.norm(q-c,axis=1).mean(); nu,nv=28,18; th=np.linspace(0,np.pi*.62,nv)**1.0; V=[];uv=[]
        for t in th:
            for k in range(nu+1): a=2*np.pi*k/nu; bulge=1+.035*np.exp(-(t/.36)**4); V.append(c+r*bulge*np.array([np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)])); uv.append([np.sin(t)*np.cos(a),np.sin(t)*np.sin(a)])
        T=[]; 
        for i in range(nv-1):
            for k in range(nu): a=i*(nu+1)+k; T+=[(a,a+nu+1,a+nu+2),(a,a+nu+2,a+1)]
        V=np.array(V); W=np.zeros((len(V),len(BONES)));W[:,BI[s]]=1; N=(V-c)/r; m=Mesh(V,np.array(T),W,np.array(uv),N); ms.append(m)
    return join(ms)
def teeth(p):
    f=np.concatenate([G['helper-upper-teeth'][:,:,0],G['helper-lower-teeth'][:,:,0],G['helper-tongue'][:,:,0]]); k=np.concatenate([np.zeros(len(G['helper-upper-teeth'])),np.ones(len(G['helper-lower-teeth'])),np.full(len(G['helper-tongue']),2)]); vk=np.zeros(len(p.V)); vk[f.ravel()]=np.repeat(k,4); T=tris(f); W=np.zeros((len(p.V),len(BONES))); W[:,BI['head']]=vk==0; W[:,BI['jaw']]=vk>0; V,T,W,vk=compact(p.V,T,W,vk); m=Mesh(V,T,W,np.stack([V[:,0]*60,V[:,1]*60],1)); m.c[:,1]=vk==2; return m
def lashes(p):
    V=[];T=[];M=[]; rl=np.random.default_rng(2)
    for sd in 'lr':
        for up in(1,2):
            q=G[f'helper-{sd}-eyelashes-{up}'][:,:,0]; c=p.V[np.unique(G[f'helper-{sd}-eye'][:,:,0])].mean(0)
            for Q in q:
                P=p.V[Q]; d=np.linalg.norm(P-c,axis=1); o=np.argsort(d); root=o[:2]; tip=[i for i in range(4) if i not in root]
                a,b=P[root[0]],P[root[1]]; ta,tb=P[tip[0]],P[tip[1]]
                if np.linalg.norm(ta-a)>np.linalg.norm(tb-a): ta,tb=tb,ta
                if d[tip].mean()-d[root].mean()<.0004: continue
                for k in range(2):
                    u=(k+rl.random())/2; r0=a+(b-a)*u; r1=ta+(tb-ta)*u; dr=r1-r0; L_=np.linalg.norm(dr); upd=1 if r1[1]>r0[1]-.0005 and up==1 else (1 if P[:,1].mean()>c[1] else -.6); dr=dr/L_; ln=min(L_*1.15,.0098)*(1 if upd>0 else .62); s=np.cross(dr,(r0-c)/np.linalg.norm(r0-c)); s/=max(np.linalg.norm(s),1e-6); i0=len(V); pt=r0.copy()
                    for j in range(4): 
                        w=.00026*(1-j/3.4); V+=[pt-s*w,pt+s*w]; M+=[j/3]*2; pt=pt+(dr+np.array([0,.55*upd*j/3,0]))*ln/3
                    for j in range(3): T+=[(i0+2*j,i0+2*j+1,i0+2*j+3),(i0+2*j,i0+2*j+3,i0+2*j+2)]
    V=np.array(V); d,i=cKDTree(p.V[np.unique(BF[:,:,0])]).query(V); src=np.unique(BF[:,:,0])[i]; m=Mesh(V,np.array(T),W0[src],np.stack([np.zeros(len(V)),np.array(M)],1)); m.src=src; return m
