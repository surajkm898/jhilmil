from hair import *
def feet(p,kind,slot=0):
    ms=[]; F=BF[:,:,0]
    for s,sg in(('L',1),('R',-1)):
        j=p.J[BI[s+'foot']]; vv=np.unique(F); q=p.V[vv]; q=q[(q[:,0]*sg>.0)&(q[:,1]<.045)]; c=q.mean(0); c=np.array([(q[:,0].min()+q[:,0].max())/2,0,(q[:,2].min()+q[:,2].max())/2]); an=np.linspace(0,2*np.pi,65); D=np.stack([np.sin(an),np.cos(an)],1); R=((q[:,[0,2]]-c[[0,2]])@D.T).max(0); 
        R=np.array([np.max(((q[:,[0,2]]-c[[0,2]])@D.T)[:,k]) for k in range(65)]); pol=[] 
        # support -> polygon
        P=[]; 
        for k in range(64):
            a,b=D[k],D[k+1]; M=np.array([a,b]); 
            try: P.append(np.linalg.solve(M,[R[k],R[k+1]]))
            except Exception: pass
        P=np.array(P); P=np.concatenate([P,P[:1]]); P=gaussian_filter(P,(1.0,0),mode='wrap'); g=.0045; th={'jooti':(-.006,.006),'sneaker':(-.022,.012),'sandal':(-.012,.004),'boot':(-.024,.012)}[kind]
        prof=[(1.0,th[0]),(1.0+.03,th[0]+.003),(1.03,th[1]-.002),(1.0,th[1]),(.8,th[1])]; V=[];n=len(P)
        for k,y in prof: V.append(np.stack([c[0]+P[:,0]*k+g*np.sign(P[:,0])*(k>.9),np.full(n,y),c[2]+P[:,1]*k+g*np.sign(P[:,1])*(k>.9)],1))
        V.append(np.tile([c[0],th[0],c[2]],(n,1))); V=np.concatenate([V[-1:]]+V[:-1]) if False else np.concatenate(V); T=[]
        order=[5,0,1,2,3,4]
        for a,b in zip(order[:-1],order[1:]):
            for k in range(n-1): T+=[(a*n+k,a*n+k+1,b*n+k+1),(a*n+k,b*n+k+1,b*n+k)]
        W=np.zeros((len(V),len(BONES))); tj=p.J[BI[s+'toe']][2]; k=ss(tj-.01,tj+.02,V[:,2]); W[:,BI[s+'foot']]=1-k;W[:,BI[s+'toe']]=k; so=Mesh(V,np.array(T),W,np.stack([V[:,0],V[:,2]],1)); so.c[:,2]=(5 if kind in('sneaker','boot') else 3)/8; ms.append(so)
        if kind=='sandal': 
            for zz,w,y in((c[2]+.048,.0052,0),(c[2]+.062,.0052,0),(j[2]+.012,.0045,.055)):
                u=p.V[vv]; u=u[(u[:,0]*sg>0)&(abs(u[:,2]-zz)<.011)&(u[:,1]<.11)]; cx=(u[:,0].min()+u[:,0].max())/2; an2=np.linspace(-1.75,1.75,19); d=np.stack([np.sin(an2),np.cos(an2)],1); q=u[:,[0,1]]-[cx,.022+y*.55]; R2=(q@d.T).max(0)+.0035; wf=lambda V:np.eye(len(BONES))[np.full(len(V),BI[s+'foot'])]; r_=tube(np.stack([cx+d[:,0]*R2,np.maximum(.022+y*.55+d[:,1]*R2,-.004),zz+0*an2],1),w,7,W=wf); r_.c[:]=[1,1,3/8,0]; ms.append(r_)
            continue
        top={'jooti':.062,'sneaker':.092,'boot':.20}[kind]; g={'jooti':.004,'sneaker':.0095,'boot':.0095}[kind]; vq=p.V[vv]; vq=vq[(vq[:,0]*sg>0)&(vq[:,1]<top+.05)]; hs=np.linspace(th[1]-.004,top+.03,7 if LOD else 15); na=33 if LOD else 65; a2=np.linspace(0,2*np.pi,na); D2=np.stack([np.sin(a2),np.cos(a2)],1); R=[]
        for h in hs: u=vq[vq[:,1]>h-.004][:,[0,2]]-c[[0,2]]; R.append((u@D2.T).max(0))
        rings=[]
        for k,h in enumerate(hs):
            r=R[k]; r2=np.roll(r[:-1],-1); da=a2[1]; X=(r[:-1]*np.sin(a2[1:])-r2*np.sin(a2[:-1]))/np.sin(da); Y=(r2*np.cos(a2[:-1])*0+ (r2-r[:-1]*np.cos(da))/np.sin(da)); th0=a2[:-1]; px=r[:-1]*np.sin(th0)+Y*np.cos(th0); pz=r[:-1]*np.cos(th0)-Y*np.sin(th0); P2=np.stack([px,pz],1); P2=gaussian_filter(P2,(1.1 if not LOD else .6,0),mode='wrap'); L2=np.linalg.norm(P2,axis=1,keepdims=True); P2=P2*(1+g/np.maximum(L2,.02)); rings.append(np.concatenate([P2,P2[:1]]))
        rings=np.array(rings); rings=gaussian_filter(rings,(.9,0,0),mode='nearest'); V=np.stack([rings[...,0]+c[0],np.broadcast_to(hs[:,None],rings.shape[:2]),rings[...,1]+c[2]],2).reshape(-1,3); idx=np.arange(len(hs)*na).reshape(len(hs),na); T=np.concatenate([np.stack([idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel()],1),np.stack([idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel()],1)]); nn=normals(V,T); out=((V-V.mean(0))*nn).sum(1).mean(); T=T if out>0 else T[:,::-1]
        W=np.zeros((len(V),len(BONES))); k=ss(tj-.01,tj+.02,V[:,2]); a_=ss(.10,.19,V[:,1]); W[:,BI[s+'foot']]=(1-k)*(1-a_);W[:,BI[s+'toe']]=k*(1-a_);W[:,BI[s+'shin']]=a_
        hem=(lambda V:np.where(V[:,2]>zf+.062,.2,np.where(V[:,2]<zf-.06,.058,.036+.35*np.maximum(V[:,2]-zf-.03,0)))-V[:,1]) if kind=='jooti' else (lambda V:top-V[:,1]+.25*np.clip(V[:,2]-j[2],0,.05)); zf=c[2]; m=garment(V,T,W,[hem],slot,1. if kind=='jooti' else 0.); m.uv=np.stack([m.V[:,0]*1.5+m.V[:,2],m.V[:,1]+m.V[:,2]*.3],1); ms.append(m)
        if kind in('sneaker','boot') and not LOD: # laces
            for q in range(5):
                zc=j[2]+.030+q*.0125; u=vq[(abs(vq[:,2]-zc)<.012)&(abs(vq[:,0]-c[0])<.05)]; yt=u[:,1].max()+g+.0035 if len(u) else .07; xx=np.linspace(-.019,.019,7); wf=lambda V:np.eye(len(BONES))[np.full(len(V),BI[s+'foot'])]; r_=tube(np.stack([c[0]+xx,yt-xx**2*14,zc+0*xx],1),.0021,5,W=wf); r_.c[:]=[1,1,5/8,0]; ms.append(r_)
    return join(ms)
def neckline(p,r,dz=0,drop=0): 
    n=p.J[BI['neck']]; return lambda V: np.maximum(np.hypot(V[:,0],(V[:,2]-n[2]-dz)*(1 if not drop else 1/(1+drop*ss(-.02,.03,V[:,2]-n[2]))))-r,(n[1]-(.105 if p.sex=='female' else .19)-V[:,1])+.25*V[:,0]**2)
def torso(p): hy=p.J[0][1]; return lambda V:(W0[:len(V),BI['head']]+W0[:len(V),BI['jaw']]<.60)&(W0[:len(V),[BI[s+n] for s in 'LR' for n in('hand','fing','ftip')]].sum(1)<.4)&(V[:,1]>hy-.22)
def legs(p): hy=p.J[0][1]; return lambda V:(V[:,1]<hy+.16)&(V[:,1]>.03)&(ARM(W0)<.3)
def visible(p,hide): # body faces left when dressed
    F=BF[:,:,0]; return tris(F[~hide(p.V)[F].all(1)])
def outfits(p):
    hy=p.J[0][1]; fem=p.sex=='female'; ny=p.J[BI['neck']][1]; kn=p.J[BI['Lshin']][1]; an=p.J[BI['Lfoot']][1]; O={}; at=lambda V:armt(p,V); wr=.500 if fem else .54; waist=hy+.115
    def top(off,sl,hem,neck,ease=6,fold=.0028,seed=0,slot=0,gold=0,ff=11): V,T,W=shell(p,torso(p),off,ease,1,fold,ff,seed); return garment(V,T,W,[lambda V:sl-at(V),lambda V:np.where(at(V)>.05,1.,V[:,1]-hem),neck],slot,gold)
    def pants(off,hem,ease=4,fold=.003,seed=5,slot=1,up=waist,flare=0): V,T,W=shell(p,legs(p),off,ease,1,fold,13,seed); return garment(V,T,W,[lambda V:V[:,1]-hem,lambda V:up-V[:,1]],slot)
    tor=lambda sl,hem,r=.09:(lambda V:(V[:,1]>hem)&(np.hypot(V[:,0],V[:,2]-p.J[4][2])>r)&(at(V)<sl)&(W0[:,5]+W0[:,BI['jaw']]<.2)&(W0[:,4]<.55)); lg=lambda lo,up:(lambda V:(V[:,1]>lo)&(V[:,1]<up)&(ARM(W0)<.2)); ft=lambda y:(lambda V:V[:,1]<y); OR=lambda *f:(lambda V:np.any([g(V) for g in f],0))
    lerp3=lambda a,b,t:a+(b-a)*t
    def dupatta(seed=3,und=None): # over both shoulders, falling in front and back
        tr,bv,bn=ctx(p); ms=[]; w=.082
        path=[]; sx=-1
        for sd in(1,-1):
            t=np.linspace(0,1,60); x0=.122*sd; ys=ny-.02
            pts=[]
            for u in t:
                if u<.5: s=u/.5; y=lerp3(hy-.10,ys,s); z=.16
                else: s=(u-.5)/.5; y=lerp3(ys,hy+.02,s); z=-.16
                pts.append([x0+.025*sd*(1-abs(u-.5)*2)*0,y,z])
            path.append(pts)
        for sd,pts in zip((1,-1),path):
            V=[];uv=[];nu=16;pts=np.array(pts)
            for k,q in enumerate(pts):
                for i in range(nu+1): a=i/nu-.5; V.append([q[0]+a*w*2*(.55+.45*abs(k/59-.5)*2),q[1]-.03*abs(a),q[2]]); uv.append([a*.4,abs(k/59-.5)*1.4])
            V=np.array(V); k=np.repeat(np.arange(60),nu+1); a=np.tile(np.arange(nu+1)/nu-.5,60); u=np.unique(BF[:,:,0]); B=p.V[u]; 
            for v in range(len(V)): 
                fr=V[v,2]>0; m=(abs(B[:,0]-V[v,0])<.02)&(abs(B[:,1]-V[v,1])<.025)&(armt(p,B)<.10); zz=B[m][:,2]; zu=und.V[(abs(und.V[:,0]-V[v,0])<.022)&(abs(und.V[:,1]-V[v,1])<.02)&((und.V[:,2]>0)==fr)][:,2] if und is not None and V[v,1]<hy+.1 else []; zz=np.concatenate([zz,zu]) if len(zu) else zz; lo=0*max(0,hy+.13-V[v,1])*.42; V[v,2]=(zz.max()+.032+lo if fr else zz.min()-.030-lo) if len(zz) else np.nan
            Z=V[:,2].reshape(60,-1); 
            for i in range(Z.shape[1]): c=Z[:,i]; b=np.isnan(c); c[b]=np.interp(np.flatnonzero(b),np.flatnonzero(~b),c[~b]) if (~b).any() else 0
            Z[:30]=np.maximum.accumulate(Z[:30][::-1],0)[::-1]*0+Z[:30]; Z=gaussian_filter(Z,(2.2,1.2),mode='nearest'); V[:,2]=Z.ravel(); V[:,2]+=.007*np.sin(a*26+k*.03)+.004*np.sin(a*61); top=p.V[u]; m=(abs(k/59-.5)<.09); V[:,1]+=np.where(m,.0,0)
            for v in np.flatnonzero(abs(k/59-.5)<.2): d,i=tr.query(V[v]); g=((V[v]-bv[i])*bn[i]).sum(); V[v]+=bn[i]*max(0,.024-g)
            idx=np.arange(60*(nu+1)).reshape(60,nu+1); T=np.concatenate([np.stack([idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],1),np.stack([idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()],1)]); V=smooth(V,T,2,.4); W=np.zeros((len(V),len(BONES))); h=ss(hy+.12,ny-.05,V[:,1]); W[:,3]=h; W[:,2]=(1-h)*.6; W[:,1]=(1-h)*.4; m=Mesh(V,T,W,np.array(uv)); m.c=np.stack([np.ones(len(V)),np.clip((.72-np.abs(np.array(uv)[:,1]))/.25,0,1),np.full(len(V),2/8),np.ones(len(V))],1); ms.append(m)
        return join(ms)

    if fem:
        kt=top(.0085,.40,hy-.06,neckline(p,.078,.012,.55),18,.0026,1,0,1); kl=lathe(p,kn-.02,hy+.02,.085,.013,.004,14,40,fold=.007,seed=2); kl.c[:,3]=1
        O['kurti']=(join([kt,kl,pants(.0045,an+.035,4,.0018,up=hy-.05),dupatta(3,kl),feet(p,'jooti',3)]),visible(p,OR(tor(.38,hy-.3,0.122),lg(an+.06,hy+.1),ft(.034))))
        ch=top(.006,.15,hy+.215,neckline(p,.088,.022,.75),12,.0014,4,0,1); le=lathe(p,.035,waist-.02,.31,.010,.020,26,46,na=260,fold=.010,seed=6); le.c[:,2]=1/8; O['lehenga']=(join([ch,le,dupatta(5,le),feet(p,'jooti',3)]),visible(p,OR(tor(.13,hy+.235,0.137),lg(.09,waist-.05),ft(.034))))
        ts=top(.013,.17,hy+.06,neckline(p,.074,.008,.3),18,.003,8,0); jk=top(.024,.49,hy+.045,lambda V:np.minimum(neckline(p,.082)(V),np.where((V[:,2]>p.J[4][2]+.02)&(at(V)<.03),abs(V[:,0])-.052-.02*np.sin(V[:,1]*9),1.)),20,.0055,9,2,ff=9); O['denim']=(join([ts,jk,pants(.006,an+.03,3,.0034),feet(p,'sneaker',4)]),visible(p,OR(tor(.47,hy-.3,0.117),lg(an-.0,hy+.12),ft(.09))))
        dr=top(.0065,.09,hy+.09,neckline(p,.092,.018,.6),14,.0018,10,0); sk=lathe(p,kn-.03,waist-.02,.17,.008,.016,15,36,na=220,fold=.009,seed=12); O['frock']=(join([dr,sk,feet(p,'sandal',3)]),visible(p,OR(tor(.075,hy+.10,0.140),lg(kn+.12,waist-.04))))
        bl=top(.006,.17,hy+.20,neckline(p,.084,.012,.4),12,.0014,14,1,1); pe=lathe(p,.03,waist-.015,.075,.012,.009,20,44,na=240,fold=.010,seed=15); pal=top(.0165,9,hy+.03,lambda V:np.minimum(.105-abs((V[:,0]*-.76+(V[:,1]-(hy+.33))*.64)-.012),.04-at(V)),9,.0045,16,0,1); 
        hang=lathe(p,hy-.18,ny-.06,.0,.020,.006,24,30,fold=.006,seed=18); V,T,A,_=clip(hang.V,hang.T,np.concatenate([hang.W,hang.uv,hang.c],1),np.minimum(.082-abs(hang.V[:,0]-.095),-hang.V[:,2]-.03)); hg=Mesh(V,T,A[:,:len(BONES)],A[:,-6:-4]); hg.c=A[:,-4:]; hg.W[:]=0; h=ss(hy,ny-.1,V[:,1]); hg.W[:,3]=h;hg.W[:,1]=1-h; O['saree']=(join([bl,pe,pal,hg,feet(p,'sandal',3)]),visible(p,OR(tor(.15,hy+.23,0.122),lg(.09,waist-.04))))
    else:
        sh=top(.019,.27,hy-.06,neckline(p,.068,.002,.12),20,.0045,1,0,ff=9); O['shirt']=(join([sh,pants(.009,an+.02,4,.0045,up=hy+.0),feet(p,'sneaker',4)]),visible(p,OR(tor(.25,hy-.3,0.122),lg(an,hy+.12),ft(.09))))
        kt=top(.013,.50,hy-.04,neckline(p,.076,.0,.12),20,.0045,3,0,1); kl=lathe(p,kn+.06,hy+.03,.045,.018,.003,10,34,fold=.009,seed=4); shx=p.J[BI['Luarm']][0]; V,T,W=shell(p,lambda V:torso(p)(V)&(ARM(W0)[:len(V)]<.75),.024,16,1,.003,10,6); V=V+0; nj=garment(V,T,W,[lambda V:shx+.006-abs(V[:,0])-.10*np.clip(V[:,1]-(p.J[BI['Luarm']][1]-.02),0,.05),lambda V:V[:,1]-hy-.0,neckline(p,.078),lambda V:np.where(V[:,2]>.0,abs(V[:,0])-.004,1.)],2); O['kurta']=(join([kt,kl,nj,pants(.012,an+.02,7,.004,up=hy+.04),feet(p,'jooti',3)]),visible(p,OR(tor(.48,hy-.3,0.122),lg(an+.04,hy+.1),ft(.034))))
        hd=top(.022,.53,hy-.03,neckline(p,.082,.004,.1),22,.0065,7,0,ff=8); O['hoodie']=(join([hd,pants(.011,an+.025,6,.0055,up=hy+.03),feet(p,'sneaker',4)]),visible(p,OR(tor(.5,hy-.3,0.122),lg(an,hy+.12),ft(.09))))
    return O
