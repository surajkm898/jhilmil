# Rocketbox (MIT) का किरदार अपनी असली हड्डियों, चेहरे के भाव और अलग सिर/कपड़े/बाल की तस्वीरों के साथ. python3 rb2.py Female_Adult_05 a05 naari
import sys,json,struct,glob,os,base64,ctypes; sys.path[:0]=['./lao/model/kaam','../../tool']; from fbx import *; from PIL import Image; from chaal import HB,PR; from rb import meta,rotab
from scipy.ndimage import gaussian_filter,binary_dilation,binary_erosion,binary_closing
def khal_sir(a,S,fc=None):
    k=S//512; b=gaussian_filter(a,(k,k,0)); rb_,rg_=(1.22,1.10) if fc is None else (min(1.22,1+(fc[0]/fc[2]-1)*.5),min(1.10,1+(fc[0]/fc[1]-1)*.45)); m=(b.sum(2)>min(215,(fc.sum() if fc is not None else 400)*.52))&(b[...,0]>b[...,2]*rb_)&(b[...,0]>b[...,1]*rg_); q=m[::k*2,::k*2]; q=np.pad(q,20); q=binary_closing(q,iterations=8)[20:-20,20:-20]; q=binary_dilation(binary_erosion(q,iterations=2),iterations=2); f=np.kron(q,np.ones((k*2,k*2),bool)); l=np.clip((b.sum(2)-120)/110,0,1); r=gaussian_filter(f.astype(np.float32),k*2)*l; r[int(S*.6):,:int(S*.155)]=0; r[int(S*.8):,:int(S*.36)]=0; return r
R0='./lao/model/rocketbox/'; OUT='../../mocap/'
BN=['hips','spine1','spine2','chest','neck','head','Lclav','Luarm','Lfarm','Lhand','Lfing','Lftip','Rclav','Ruarm','Rfarm','Rhand','Rfing','Rftip','Lthigh','Lshin','Lfoot','Ltoe','Rthigh','Rshin','Rfoot','Rtoe','jaw','eyeL','eyeR']
def likho(out,meta_,eR,vb,LL,JJ,BB,BK,g0,sex):
    nz=lambda m:[round(float(x),6) for x in np.asarray(m).ravel()]; hh=dict(**meta_,ey=round(float(eR[1]),4),nv=len(vb),st=vb.itemsize,L=[[int((k==j).sum()*3) for j in range(4)] for _,k in LL],J=nz(JJ),B=nz(BB),K=nz(BK),g=round(float(g0),5),k=sex); h=json.dumps(hh).encode(); h+=b' '*(-len(h)%4); raw=struct.pack('<I',len(h))+h+vb.tobytes()+b''.join(t.astype(np.uint16).tobytes()+b'\0'*(len(t)*6%4) for t,_ in LL); assert len(vb)<65536; json.dump(base64.b64encode(raw).decode(),open(OUT+out+'.json','w')); print(out,meta_['tx'],'बिंदु',len(vb),'तिकोने',[len(t) for t,_ in LL],hh['L'],'g',hh['g'],{f:os.path.getsize(OUT+f)//1024 for f in sorted(os.listdir(OUT)) if f.startswith(out)})
def chhat(a): # चमक दबाओ, रंग न बिगड़े
    m=a.max(2,keepdims=True); t=np.where(m>190,190+45*(1-np.exp(-(m-190)/60)),m); return a*t/np.maximum(m,1)
def bana(name,out,sex,tone=None,kapde=None,tint=(1,1),dark=0,camo=0,texid=None,saf=0):
    f=glob.glob(f'{R0}{name}/*facial.fbx')[0]; _,R=load(f); O=next(r for r in R if r[0]=='Objects')[2]; Cn=[k[1] for k in next(r for r in R if r[0]=='Connections')[2]]; byid={k[1][0]:k for k in O}; ch={}; pa={}
    for c in Cn: ch.setdefault(c[2],[]).append(c[1]); pa.setdefault(c[1],[]).append(c[2])
    g=next(k for k in O if k[0]=='Geometry' and k[1][2]=='Mesh'); V=kid(g,'Vertices')[1][0].reshape(-1,3); pi=kid(g,'PolygonVertexIndex')[1][0].astype(np.int64); model=[p for p in pa[g[1][0]] if byid[p][0]=='Model'][0]; mats=[byid[c][1][1].split('\0')[0] for c in ch[model] if c in byid and byid[c][0]=='Material']
    uvl=kid(g,'LayerElementUV'); uv=kid(uvl,'UV')[1][0].reshape(-1,2); ui=kid(uvl,'UVIndex')[1][0]; nl=kid(g,'LayerElementNormal'); N=kid(nl,'Normals')[1][0].reshape(-1,3); ni=kid(nl,'NormalsIndex'); N=N[ni[1][0]] if ni else N; mi=kid(kid(g,'LayerElementMaterial'),'Materials')[1][0]
    ends=np.flatnonzero(pi<0); st=0; tri=[]; tm=[]
    for q,e in enumerate(ends):
        for k in range(st+1,e): tri.append((st,k,k+1)); tm.append(mi[q] if len(mi)>1 else mi[0])
        st=e+1
    tri=np.array(tri); tm=np.array(tm); cv=np.where(pi<0,-pi-1,pi)
    names=[]; JR={}; BR={}; MG=None; cols=[]
    for k in O:
        if k[0]=='Deformer' and k[1][2]=='Cluster':
            b=[byid[c] for c in ch.get(k[1][0],[]) if byid[c][0]=='Model'][0][1][1].split('\0')[0].replace('Bip01 ',''); L=kid(k,'TransformLink')[1][0].reshape(4,4).T; Tm=kid(k,'Transform')[1][0].reshape(4,4).T; JR[b]=L[:3,3].copy(); BR[b]=L[:3,:3]/np.linalg.norm(L[:3,:3],axis=0); MG=L@Tm if MG is None else MG; w=np.zeros(len(V)); ix=kid(k,'Indexes')
            if ix is not None and len(ix[1]): w[ix[1][0]]=kid(k,'Weights')[1][0]
            names.append(b); cols.append(w)
    W=np.stack(cols,1); P=(np.c_[V,np.ones(len(V))]@MG.T)[:,:3]; A3=MG[:3,:3]; X=np.array([[1,0,0],[0,0,1],[0,-1,0]],float) if np.ptp(P[:,2])>np.ptp(P[:,1]) else np.eye(3)
    if (X@JR['LEye'])[2]<(X@JR['Head'])[2]: X=np.diag([-1.,1,-1])@X
    P=P@X.T/100; JR={b:X@p/100 for b,p in JR.items()}; BR={b:X@m for b,m in BR.items()}; A3=X@A3/100; y0=P[:,1].min(); P[:,1]-=y0
    for b in JR: JR[b]=JR[b]-[0,y0,0]
    print('सामने',(JR['LEye']-JR['Head']).round(3),'बायाँ हाथ x',JR['L Hand'][0].round(2),'हड्डी का घुमाव det',round(np.linalg.det(BR['L Calf']),2))
    # 29 हड्डियाँ
    M=meta(sex); J={b:np.array(q) for b,q in zip(M['bones'],M['J'])}; BM={}
    for b in names:
        s=b[0] if b[:2] in('L ','R ') else ''; n=b[2:] if s else b
        BM[b]={'Pelvis':'hips','Spine':'spine1','Spine1':'spine2','Spine2':'chest','Neck':'neck','LEye':'eyeL','REye':'eyeR'}.get(b) or (s+{'Clavicle':'clav','UpperArm':'uarm','Forearm':'farm','Hand':'hand','Thigh':'thigh','Calf':'shin','Foot':'foot','Toe0':'toe'}[n] if s and n in('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0') else (s+('hand' if n[6]=='0' else 'fing' if len(n)==7 else 'ftip')) if s and n.startswith('Finger') else 'head')
    W2=np.zeros((len(P),29)); 
    for j,b in enumerate(names): W2[:,BN.index(BM[b])]+=W[:,j]
    JJ=[JR[b] for b in HB]+[JR['Head'],JR['LEye'],JR['REye']]; BB=[BR[b] for b in HB]+[BR['Head']]*3
    # पुरानी (कोड वाली) मुद्राओं के लिए: हमारे कंकाल का हर हिस्सा -> 3x4
    eR=(JR['LEye']+JR['REye'])/2; eO=(J['eyeL']+J['eyeR'])/2; g0=eO[1]/eR[1]; gt=(J['neck'][1]-J['Lthigh'][1])/(JR['Neck'][1]-JR['L Thigh'][1]); aff=lambda o,Rm,r:np.c_[Rm,o-Rm@r]; T={}
    zt=J['chest'][2]*.5+J['hips'][2]*.5-(JR['Spine2'][2]*.5+JR['Pelvis'][2]*.5)*g0; torso=aff(np.array([0,J['Lthigh'][1],zt]),np.diag([g0,gt,g0]),np.array([0,JR['L Thigh'][1],0])); hs=1.085 if sex=='naari' else 1.06; hd=aff(J['head']+(eO-J['head'])/hs,np.eye(3)*g0/hs,eR)
    def seg(b0,b1,o0,o1): r=JR[b1]-JR[b0]; o=J[o1]-J[o0]; Rr=rotab(r,o); d=o/np.linalg.norm(o); s=np.linalg.norm(o)/np.linalg.norm(r); return aff(J[o0],(g0*np.eye(3)+(s-g0)*np.outer(d,d))@Rr,JR[b0]),Rr
    for b in('hips','spine1','spine2','chest','Lclav','Rclav'): T[b]=torso
    for b in('head','jaw','eyeL','eyeR'): T[b]=hd
    T['neck']=(torso+hd)/2
    for s in 'LR':
        T[s+'uarm'],_=seg(s+' UpperArm',s+' Forearm',s+'uarm',s+'farm'); T[s+'farm'],hR=seg(s+' Forearm',s+' Hand',s+'farm',s+'hand'); hr=rotab(hR@(JR[s+' Finger2']-JR[s+' Hand']),J[s+'fing']-J[s+'hand'])@hR
        for q in('hand','fing','ftip'): T[s+q]=aff(J[s+'hand'],hr*g0,JR[s+' Hand'])
        T[s+'thigh'],_=seg(s+' Thigh',s+' Calf',s+'thigh',s+'shin'); T[s+'shin'],_=seg(s+' Calf',s+' Foot',s+'shin',s+'foot'); sy=J[s+'foot'][1]/JR[s+' Foot'][1]
        for q in('foot','toe'): T[s+q]=aff(J[s+'foot'],np.diag([g0,sy,g0]),JR[s+' Foot'])
    BK=[T[b] for b in BN]
    # चेहरे के भाव
    sh={k[1][1].split('\0')[0]:k for k in O if k[0]=='Geometry' and k[1][2]=='Shape'}; print('भाव',len(sh),[n for n in sh if n[:2]!='AK'][:60])
    def dl(d):
        o=np.zeros((len(V),3))
        for a,w in d.items():
            k=sh.get(a)
            if k is None: print('नहीं',a); continue
            o[kid(k,'Indexes')[1][0]]+=w*(kid(k,'Vertices')[1][0].reshape(-1,3)@A3.T)
        return o
    pick=lambda *a:next(n for n in a if n in sh)
    MO=[dl({'AK_09_EyeBlinkLeft':1,'AK_10_EyeBlinkRight':1}),dl({'AK_44_MouthSmileLeft':.8,'AK_45_MouthSmileRight':.8,'AK_07_CheekSquintLeft':.4,'AK_08_CheekSquintRight':.4}),dl({next((n for n in sh if n.lower().endswith('_aa')),'AK_25_JawOpen'):1}),dl({'AK_03_BrowInnerUp':.8,'AK_04_BrowOuterUpLeft':.7,'AK_05_BrowOuterUpRight':.7}),dl({next((n for n in sh if n.lower().endswith('_o') or n.lower().endswith('_oh')),'AK_38_MouthPucker'):1}),dl({next((n for n in sh if n.lower().endswith('_i') or n.lower().endswith('_ih')),'AK_44_MouthSmileLeft'):1})]
    kind=np.array([0 if 'head' in m else 2 if 'opac' in m or 'hair' in m.lower() else 1 for m in mats]); K34=np.array([1 if 'equip' in m else 2 if 'helm' in m else 3 if 'glass' in m else 0 for m in mats]); phauj=(K34==1).any() or (K34==2).any(); chashma=(K34==3).any(); kind[K34==3]=2; ek=np.zeros(len(cv),int); ek[tri.ravel()]=np.repeat(K34[tm],3); cm=np.zeros(len(cv),int); cm[tri.ravel()]=np.repeat(kind[tm],3)
    key,fi,iv=np.unique(np.c_[cv,ui,cm,np.round(N*20).astype(int),ek],axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); vi=cv[fi]; u=uv[ui[fi]].copy(); u=np.where((u<0)|(u>1.0001),u%1,u); u[:,1]=1-u[:,1]; km=cm[fi]; ek=ek[fi]
    if chashma: b=km==2; u[b&(ek==0),1]*=.75; q_=b&(ek==3); u[q_]=np.c_[u[q_,0]*.5,.75+u[q_,1]*.25]
    if phauj: b=km==1; m0=b&(ek==0); u[m0,1]*=2/3; m1=b&(ek>0); u[m1]=np.c_[u[m1,0]*.5+(ek[m1]-1)*.5,2/3+u[m1,1]/3]
    n=N[fi]@A3.T; n/=np.linalg.norm(n,axis=1,keepdims=True); Tt=iv[tri]; kt=kind[tm]; o=np.argsort(kt,kind='stable'); Tt=Tt[o]; kt=kt[o]
    a=W2[vi]; ii=np.argsort(-a,1)[:,:4]; ww=np.take_along_axis(a,ii,1); ww/=ww.sum(1,keepdims=True); wb=np.round(ww*255).astype(int); wb[:,0]+=255-wb.sum(1)
    Pv=P[vi].copy(); mv=[d[vi] for d in MO]; reg=np.zeros(len(vi)); Wv=W2[vi]
    from kapde import Sharir,ghaghra,dupatta,pallu,gamcha
    Jn=np.array(JJ); hip=Jn[0,1]; kam=Jn[1,1]+.035; bd=km==1; leg=Wv[:,[BN.index(z) for z in('Lthigh','Rthigh','Lshin','Rshin','Lfoot','Rfoot','Ltoe','Rtoe')]].sum(1); arm=Wv[:,[BN.index(z+q) for z in 'LR' for q in('uarm','farm')]].sum(1); reg[bd]=np.where((Pv[bd,1]>hip-.03)|(arm[bd]>.4),1.,.5); reg[bd&(Pv[:,1]<.07)]=0
    edge=np.zeros(len(vi)); reg[ek==3]=1; edge_=0
    if kapde:
        S_=Sharir(Pv,Tt[kt<2],Wv,BN,Jn); G_=[]; kn=Jn[19,1]
        for k in kapde.split('+'):
            if G_: [S_.jodo(g_) for g_ in G_[:1]]
            G_+={'kurti':lambda:[ghaghra(S_,kam,kn+.02,flare=.13,slit=.17,fold=.006)],'lambi':lambda:[ghaghra(S_,kam,kn-.22,flare=.17,slit=.0,fold=.010,shin=.6)],'kurta':lambda:[ghaghra(S_,kam,kn-.02,flare=.07,slit=.20,fold=.004,off=.012)],'chhoti':lambda:[ghaghra(S_,kam,hip-.20,flare=.10,slit=.12,fold=.004)],'saree':lambda:(lambda g0_:[g0_,(S_.jodo(g0_),pallu(S_,kam,hip-.30))[1]])(ghaghra(S_,kam+.01,.035,flare=.045,fold=.004,pleat=(.007,42),n=64,shin=.85,slot=1)),'dupatta':lambda:[dupatta(S_,hip-.12,hip-.28)],'gamcha':lambda:gamcha(S_,kam+.02),'shawl':lambda:[dupatta(S_,kam-.02,hip-.10,x0=.035,x1=.168,nc=7)]}[k]()
        for g_ in G_:
            b0=len(Pv); m_=len(g_['P']); Pv=np.r_[Pv,g_['P']]; n=np.r_[n,g_['N']]; u=np.r_[u,g_['U']]; km=np.r_[km,np.full(m_,3)]; reg=np.r_[reg,g_['slot']]; edge=np.r_[edge,np.full(m_,g_['edge'])]; Wv=np.r_[Wv,g_['W']]; Tt=np.r_[Tt,g_['T']+b0]; kt=np.r_[kt,np.full(len(g_['T']),3)]; mv=[np.r_[d,np.zeros((m_,3))] for d in mv]
        # ढका हुआ शरीर हटाओ ताकि चलते समय कपड़े से बाहर न झाँके
        c_=Pv[Tt].mean(1); lg=(kt==1)&(arm[Tt[:, 0].clip(0,len(arm)-1)]<.2); K_=kapde.split('+'); hem={'saree':.12,'lambi':kn-.12,'kurti':kn+.12,'kurta':kn+.09}.get(next((k for k in K_ if k in('saree','lambi','kurti','kurta')),''),None)
        if hem is not None:
            sd=np.abs(np.arctan2(c_[:,0],c_[:,2]-Jn[0,2])); slit_=(abs(sd-np.pi/2)<.95)&(c_[:,1]<kam-.14)&np.isin(np.array(K_)[0],['kurti','kurta']); rm=lg&(c_[:,1]<kam-.045)&(c_[:,1]>hem)&~slit_; Tt=Tt[~rm]; kt=kt[~rm]
        a=Wv; ii=np.argsort(-a,1)[:,:4]; ww=np.take_along_axis(a,ii,1); ww/=ww.sum(1,keepdims=True); wb=np.round(ww*255).astype(int); wb[:,0]+=255-wb.sum(1)
    nb=len(vi)
    # छाँव
    so=ctypes.CDLL('./lao/model/kaam/ao.so'); q=Pv.astype(np.float32); nn=n.astype(np.float32); tt=q[Tt[kt!=2]].reshape(-1,9).copy(); ao=np.zeros(len(q),np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); so.ao(p(q),p(nn),len(q),p(tt),len(tt),96,ctypes.c_float(.22),p(ao))
    _,j=np.unique(np.r_[cv[fi],np.arange(len(Pv)-nb)+10**6],return_inverse=True); j=j.ravel(); ao=(np.bincount(j,ao)/np.bincount(j))[j]; ao[km==2]=np.clip(.55+.45*ao[km==2],0,1)
    if kapde: g3=km==3; ao[g3]=np.clip(ao[g3]*1.05+.06,0,1)
    mu=(Pv[:,1]<eR[1]-.035)&(Pv[:,1]>eR[1]-.115)&(abs(Pv[:,0])<.04)&(Pv[:,2]>JR['Head'][2]-.02); munh=(km==0)&mu&(u[:,0]<.21)&(u[:,1]>.58); print('मुँह के अंदर',munh.sum())
    ey=a[:,[27,28]].sum(1)>.5; ey&=km==0
    vb=np.zeros(len(Pv),np.dtype([('p','<i2',4),('u','<i2',2),('n','i1',4),('b','u1',4),('w','u1',4),('c','u1',4),('m','i1',20)])); vb['p'][:,:3]=np.round(Pv/2*32767); vb['u']=np.round(u/4*32767); vb['n'][:,:3]=np.round(n*127); vb['b']=ii; vb['w']=wb; vb['c']=np.round(np.c_[km*32,np.where(km==3,edge*255,ey*255),np.where(km==0,munh*255,reg*255),np.clip(ao,0,1)*255])
    for k,d in enumerate(MO): vb['m'][:,k*3:k*3+3]=np.clip(np.round(mv[k]/.04*127),-127,127)
    print('सबसे बड़ा भाव',[round(float(np.linalg.norm(d,axis=1).max()),3) for d in MO],'छाँव',np.percentile(ao,[2,20,50,90]).round(2),'गहरा',np.abs(ww.sum(1)-1).max())
    def lod(c,TT,kk): z=np.floor(Pv/c).astype(np.int64); k=np.c_[z,km,np.floor(u*7).astype(int)]; _,f2,i2=np.unique(k,axis=0,return_index=True,return_inverse=True); L=f2[i2.ravel()][TT]; q=(L[:,0]!=L[:,1])&(L[:,1]!=L[:,2])&(L[:,0]!=L[:,2]); return L[q],kk[q]
    L0=(Tt,kt); h=kt>=2; a1=lod(.016,Tt[~h],kt[~h]); L1=(np.r_[a1[0],Tt[h]],np.r_[a1[1],kt[h]]); a2=lod(.05,Tt[~h],kt[~h]); L2=(np.r_[a2[0],Tt[h][::1]],np.r_[a2[1],kt[h]]); LL=[L0,L1,L2]
    meta_=dict(tx=texid or out)
    if texid:
        t0=json.loads(open(OUT+texid+'.meta').read()); meta_.update(t0)
        return likho(out,meta_,eR,vb,LL,JJ,BB,BK,g0,sex)
    # ---------- तस्वीरें
    im=lambda s:(lambda g_:Image.open(g_[0]) if g_ else None)(sorted(glob.glob(f'{R0}{name}/*{s}.tga')+glob.glob(f'{R0}{name}/*{s}_acu.tga'),key=len)); hc=np.asarray(im('head_color').convert('RGB'),np.float32); BH=1536 if phauj else 1024; bc=np.asarray(im('body_color').convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32); S=hc.shape[0]
    e0=(Pv[ey].mean(0)); ck=np.concatenate([u[(km==0)&~ey&(np.linalg.norm(Pv-(eR+[sx*.034,-.034,.02]),axis=1)<.02)] for sx in(1,-1)]); px=np.clip((ck*S).astype(int),0,S-1); face=np.median(hc[px[:,1],px[:,0]],0); print('चेहरे का रंग',face)
    def skin(a): c=a/np.maximum(a.sum(2,keepdims=True),1); f=face/face.sum(); d=np.sqrt((((c-f)*np.float32([1,1.6,1.3]))**2).sum(2)); return np.clip(1.7-d/.032,0,1)*np.clip((a.sum(2)-90)/70,0,1)
    # सिर: UV में खाल वाली जगह. बाल और आँख अलग
    from PIL import ImageDraw
    def raster(sel,sz): I=Image.new('L',(sz,sz)); D=ImageDraw.Draw(I); vv=np.where(km==1,u[:,1]*1.5,u[:,1]) if phauj else u[:,1]; [D.polygon([(u[z,0]*sz,vv[z]*sz) for z in q],fill=255) for q in Tt[sel]]; return np.asarray(I)>0
    em=raster((kt==0)&ey[Tt].all(1),S); sh_=khal_sir(hc,S,face); sh_[binary_dilation(em,iterations=6)]=0; 
    if dark: # सुनहरे बाल काले-भूरे: सिर पर जगह देखकर
        h0=km[:nb]==0; pv=Pv[:nb]-eR; bs=h0&~ey[:nb]&(munh[:nb]==0)&((pv[:,1]>MATHA.get(name,.066)-.9*np.maximum(0,abs(pv[:,0])-.035))|((pv[:,2]<-.070)&(pv[:,1]>-.035))|((pv[:,2]<-.115)&(pv[:,1]>-.09))); hm_=np.zeros((S,S),np.float32); I=Image.new('L',(S,S)); D_=ImageDraw.Draw(I); [D_.polygon([(u[z,0]*S,u[z,1]*S) for z in q],fill=int(255*bs[q].mean())) for q in Tt[kt==0]]; rs=np.random.default_rng(2); nz_=gaussian_filter(rs.random((S,S)).astype(np.float32),(9,1.6)); nz_=(nz_-nz_.mean())/nz_.std(); Ic=Image.new('L',(S,S)); Dc=ImageDraw.Draw(Ic); [Dc.polygon([(u[z,0]*S,u[z,1]*S) for z in q],fill=255) for q in Tt[kt==0]]; hm_=np.clip((gaussian_filter(np.asarray(I)/255.,20)/np.maximum(gaussian_filter(np.asarray(Ic)/255.,20),.02)-.5)*3.4+.5+nz_*.05,0,1).astype(np.float32); 
        rb_=gaussian_filter(hc,(3,3,0)); fr=face[0]/face[2]; yel=np.clip((rb_[...,0]/np.maximum(rb_[...,2],1)/fr-1.10)/.12,0,1); lk=rb_.sum(2)/face.sum(); mc=np.maximum(yel,np.clip((.72-lk)/.12,0,1)); r2=h0&~ey[:nb]&(munh[:nb]==0)&((pv[:,1]>.037)|((pv[:,2]<-.042)&(pv[:,1]>-.055))|((abs(pv[:,0])>.056)&(pv[:,2]<-.03)&(pv[:,1]<-.03)&(pv[:,1]>-.15))); I=Image.new('L',(S,S)); D_=ImageDraw.Draw(I); [D_.polygon([(u[z,0]*S,u[z,1]*S) for z in q],fill=int(255*r2[q].mean())) for q in Tt[kt==0]]; hm_=np.maximum(hm_,gaussian_filter(mc,2.5)*np.clip(gaussian_filter(np.asarray(I)/255.,14)*1.5-.25,0,1)).astype(np.float32); hm_[int(S*.58):,:int(S*.36)]=0
        if name=='Business_Female_02': # बाल का नक्शा हाथ से
            I=Image.new('L',(S,S)); D_=ImageDraw.Draw(I)
            for g in([(0,0),(600,0),(640,165),(590,125),(500,128),(400,150),(365,180),(335,250),(300,318),(280,330),(270,310),(240,298),(215,310),(205,385),(165,522),(0,512)],[(600,0),(1000,0),(1000,505),(835,515),(805,440),(790,350),(780,330),(750,325),(725,375),(700,330),(660,230),(632,165)],[(122,668),(200,680),(440,815),(560,800),(615,742),(680,742),(725,680),(810,680),(830,610),(1000,605),(1000,1000),(312,1000),(312,960),(328,910),(310,875),(250,862),(210,868),(150,815),(125,720)]): D_.polygon([(x*S/1000,y*S/1000) for x,y in g],fill=255)
            hm_=np.clip((gaussian_filter(np.asarray(I)/255.,6)-.5)*1.6+.5,0,1).astype(np.float32)
        l=hc@np.float32([.3,.59,.11]); q95=np.percentile(l[hm_>.9],90); hc=hc*(1-hm_[...,None])+hm_[...,None]*(np.clip(l/q95,.05,1.25)[...,None]**1.5*np.float32([50,37,30])); sh_*=1-hm_
        br=np.linalg.norm((pv-[0,.021,.0])*[.35,1.25,.25],axis=1)<.0135; Ib=Image.new('L',(S,S)); D_=ImageDraw.Draw(Ib); [D_.polygon([(u[z,0]*S,u[z,1]*S) for z in q],fill=int(255*(br&h0)[q].mean())) for q in Tt[kt==0]]; bm=gaussian_filter(np.asarray(Ib)/255.,8); lm=gaussian_filter(l,S//40); k_=np.clip((lm*.99-l)/(lm*.10),0,1)*np.clip(bm*2,0,1)*(1-hm_); hc=hc*(1-.45*k_[...,None])
    hwt=Wv[:,[BN.index(z+q) for z in 'LR' for q in('hand','fing','ftip')]].sum(1)>.6; hm=raster((kt==1)&hwt[Tt].all(1),1024); hm=gaussian_filter(binary_dilation(hm,iterations=4).astype(np.float32),1.5); sb=np.maximum(gaussian_filter(binary_dilation(binary_erosion(gaussian_filter(skin(bc),3)>.55,iterations=5),iterations=6).astype(np.float32),1.5),hm)
    # जहाँ से कपड़ा शुरू: शरीर वाली तस्वीर में सिर्फ़ गर्दन/छाती और हाथ की खाल
    if name in BAAH: # खुली बाँहें: खाल का नक्शा रंग से
        k_=gaussian_filter(bc,(2,2,0)); m=(k_.sum(2)>190)&(k_[...,0]>k_[...,2]*1.16)&(k_[...,0]>k_[...,1]*1.05); m=binary_closing(np.pad(m,12),iterations=8)[12:-12,12:-12]; m=binary_dilation(binary_erosion(m,iterations=3),iterations=3); sb=np.maximum(sb,gaussian_filter(m.astype(np.float32),1.5))
    if name=='Business_Female_02': # लिपस्टिक हटाओ
        k_=gaussian_filter(hc,(3,3,0)); rg=k_[...,0]/np.maximum(k_[...,1],1); m=gaussian_filter(np.clip((rg-face[0]/face[1]*1.16)/.25,0,1),3)*sh_; m=m[...,None]; hc=hc*(1-m)+m*(hc@np.float32([.3,.59,.11]))[...,None]*np.float32([1.42,.98,.82])*1.05
    if tone is None: # अपनी त्वचा, पर हाथ चेहरे से मेल खाएँ
        q=(hm>.8)&(bc.sum(2)>90); md=np.median(bc[q],0) if q.sum()>400 else face; bc=bc*(1-hm[...,None])+hm[...,None]*chhat(bc*(1+(face*.93/md-1)*.8))
    if name=='Female_Adult_08': # टी-शर्ट का छापा मिटाओ
        l=bc.mean(2); top=gaussian_filter((raster((kt==1)&(reg[Tt]==1).all(1),1024)&(sb<.2)).astype(np.float32),2); md=np.median(l[top>.9]); w=np.clip((abs(l-md)-10)/16,0,1)*top; w=gaussian_filter(binary_dilation(w>.3,iterations=4).astype(np.float32),2)*top; sm=gaussian_filter(np.random.default_rng(1).normal(0,3,l.shape),1.2)*2; bc=bc*(1-w[...,None])+w[...,None]*(np.median(bc[top>.9],0)+sm[...,None])
    if tone is not None:
        k=np.float32(tone)/face; hc=hc*(1-sh_[...,None]*.96+sh_[...,None]*.96*k); 
        for m_ in(hm,np.clip(sb-hm,0,1)): # हाथ और बाँह की अपनी चमक चेहरे जैसी
            q=(m_>.8)&(bc.sum(2)>150); md=np.median(bc[q],0) if q.sum()>400 else face; bc=bc*(1-m_[...,None])+m_[...,None]*chhat(bc*(np.float32(tone)*.95/md))
    # बंद पलक लाल न दिखे: आँख के छेद के किनारे का लाल रंग त्वचा जैसा
    bk=np.linalg.norm(mv[0],axis=1); q_=(km==0)&(bk>.45*bk.max())&~ey&(Pv[:,1]>eR[1]-.02); Y_,X_=np.mgrid[0:S,0:S]; fc=np.median(hc[px[:,1],px[:,0]],0)
    for side in(Pv[:,0]>0,Pv[:,0]<0):
        c=u[q_&side]*S; c=c[np.linalg.norm(c-np.median(c,0),axis=1)<S*.075]; lo=c.min(0)-12; hi=c.max(0)+12; x0,y0_,x1,y1=[int(v) for v in(lo[0],lo[1],hi[0],hi[1])]; R_=hc[y0_:y1,x0:x1]; rg=R_[...,0]/np.maximum(R_[...,1],1); f0=fc[0]/fc[1]; m=gaussian_filter(np.clip((rg-f0*1.10)/(f0*.22),0,1),1.5)[...,None]*.9; l=R_@np.float32([.3,.59,.11]); hc[y0_:y1,x0:x1]=R_*(1-m)+m*(fc/fc.mean()*np.clip(l*1.35,55,150)[...,None]); print('पलक',x0,y0_,x1,y1)
    # आँखें: असली फ़ोटो की बनावट, रंग भूरा
    for s in(27,28):
        q=(Wv[:,s]>.5)&(km==0); z=Pv[q]; c=u[q][np.argmax(z[:,2])]*S; Y,Xx=np.mgrid[0:S,0:S]; d=np.hypot(Xx-c[0],Y-c[1]); l=hc.mean(2); 
        ring=[l[(d>r)&(d<r+3)].mean() for r in range(0,120,3)]; CE.append(c); rg_=np.array(ring[:22]); d_=np.diff(gaussian_filter(rg_,.6)); rad=int(3*(5+np.argmax(d_[5:18]))+3) if name!='Female_Adult_05' else 35
    np.save('/tmp/hc.npy',hc.astype(np.uint8)); sv=lambda a,n,q:Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(OUT+out+n+'.webp',quality=q,method=6,exact=True)
    print('पुतली',rad)
    if rad:
        for c in CE: 
            d=np.hypot(Xx-c[0],Y-c[1]); m=np.clip((rad+3-d)/5,0,1)[...,None]; l=(hc@np.float32([.3,.59,.11]))[...,None]; md=np.median(l[(d<rad*.85)&(d>rad*.5)]); hc=hc*(1-m)+m*np.clip((l/md)**1.0*np.float32([60,36,21]),0,255)
    def nrm(s,mask,z):
        a_=np.zeros((z,z,4),np.float32); a_[...,:2]=np.asarray(im(s+'_normal').convert('RGB').resize((z,z),Image.LANCZOS))[...,:2]; a_[...,2]=np.asarray(im(s+'_specular').convert('L').resize((z,z),Image.LANCZOS)); a_[...,3]=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).resize((z,z),Image.LANCZOS)); return a_
    
    # कपड़े की औसत चमक (रंग बदलने के लिए)
    uu=(np.clip(u[:nb]*[1024,1024],0,1023)).astype(int); lin=(bc/255)**2.2; lu=lin@np.float32([.3,.6,.1]); ref=[]
    for v_ in(1.,.5): q=(km[:nb]==1)&(reg[:nb]==v_)&(sb[uu[:,1],uu[:,0]]<.3); ref.append(round(float(np.percentile(lu[uu[q,1],uu[q,0]],50)) if q.sum()>20 else .3,4))
    if camo or phauj:
        g_=lambda x,s_:(lambda l:x*s_+(1-s_)*np.concatenate([l*132+16,l*122+16,l*84+10],2))(x.mean(2,keepdims=True)/255); bc=g_(bc,sb[...,None]) if camo else bc; q=np.clip(1-sh_,0,1)*(np.ptp(hc,axis=2)<34)*np.clip((hc.mean(2)/255-.24)/.10,0,1); q[binary_dilation(em,iterations=8)]=0; q[int(S*.58):,:int(S*.36)]=0; q=q*(1 if camo else 0); hc=hc*(1-q[...,None])+q[...,None]*g_(hc,np.zeros((S,S,1)))
    if out=='p01': b_=(bc[...,2]<np.maximum(bc[...,0],bc[...,1])+4)&(sb<.3)&(np.ptp(bc,axis=2)>45); b_=gaussian_filter(binary_dilation(b_,iterations=9).astype(float),2)[...,None]; md=np.median(bc[(sb<.2)&(bc[...,2]>bc[...,0]+25)],0); bc=bc*(1-b_)+md*b_
    if phauj:
        bb=np.zeros((1536,1024,3),np.float32); bb[:1024]=bc
        for z_,x0 in(('equipment_color',0),('helmet_color',512)):
            o_=im(z_)
            if o_ is not None: bb[1024:,x0:x0+512]=g_(np.asarray(o_.convert('RGB').resize((512,512),Image.LANCZOS),np.float32),np.zeros((512,512,1)))
        bc=bb; sb=np.r_[sb,np.zeros((512,1024))]
    sv(hc,'_h',86); sv(bc,'_b',86); sv(nrm('head',sh_,1024),'_hn',86); bn=nrm('body',sb[:1024],1024); bn=np.r_[bn,np.tile(np.float32([128,128,30,0]),(512,1024,1))] if phauj else bn; sv(bn,'_bn',84); op=im('opacity_color')
    if op is not None:
        op=np.asarray(op.convert('RGBA').resize((1024,1024),Image.LANCZOS)).copy()
        if chashma:
            g_=np.asarray(im('glasses_opacity_color').convert('RGBA').resize((512,256),Image.LANCZOS)); o_=np.zeros((1024,1024,4),np.uint8); o_[:768]=np.asarray(Image.fromarray(op).resize((1024,768),Image.LANCZOS)); o_[768:,:512]=g_; op=o_
        if dark: l=(op[...,:3]@np.float32([.3,.59,.11])); op[...,:3]=(np.clip(l/np.percentile(l[op[...,3]>128],92),0,1.25)[...,None]**1.25*np.float32([52,38,31])).astype(np.uint8)
        Image.fromarray(op).save(OUT+out+'_o.webp',quality=84,method=6,exact=True)
    meta_.update(rf=ref,o=int(op is not None))
    open(OUT+out+'.meta','w').write(json.dumps({k:meta_[k] for k in('rf','o')})); likho(out,meta_,eR,vb,LL,JJ,BB,BK,g0,sex)
CE=[]; MATHA={'Female_Adult_17':.057,'Female_Child_01':.058}; BAAH={'Female_Adult_17','Female_Adult_08','Female_Adult_03','Medical_Female_01','Male_Adult_09','Male_Adult_11'}
A,B,C,D=(204,163,135),(186,143,115),(164,122,95),(142,101,75)
# नाम, अपना नाम, ढाँचा, रंग, कपड़े, बाल काले, फ़ौजी, किसकी तस्वीर
LIST=[('Female_Adult_05','a05','naari',A),('Medical_Female_01','fm1','naari',B,'kurti+dupatta'),('Female_Adult_08','a08k','naari',B,'kurti'),('Female_Adult_17','a17s','naari',A,'saree',1),('Female_Adult_02','a02s','naari',B,'saree'),('Female_Adult_11','a11k','naari',B,'lambi+dupatta'),('Female_Adult_15','a15s','naari',B,'saree',1),('Female_Adult_03','a03k','naari',A,'chhoti'),('Female_Adult_09','a09','naari',B,None,1),('Female_Adult_09','a09d','naari',None,'shawl',0,0,'a09'),('Business_Female_01','bf1','naari',None),('Business_Female_02','bf2s','naari',C,'saree',1),('Female_Adult_12','a12','naari',A),('Female_Child_01','fc1','naari',B,'kurti',1),
 ('Female_Adult_17','a17k','naari',None,'kurti+dupatta',0,0,'a17s'),('Female_Adult_02','a02','naari',None,None,0,0,'a02s'),('Military_Female_01','sf1','naari',None,None,0,1),
 ('Business_Male_06','bm6','nar',B),('Business_Male_06','bm6k','nar',None,'kurta',0,0,'bm6'),('Male_Adult_14','m14k','nar',C,'kurta+gamcha'),('Male_Adult_11','m11g','nar',C,'gamcha'),('Wood_Male_01','w01g','nar',None,'gamcha'),('Male_Adult_08','m08','nar',B,None,1),('Male_Adult_08','m08k','nar',None,'kurta',0,0,'m08'),('Male_Adult_05','m05','nar',B),('Male_Adult_03','m03','nar',(172,130,103),None,1),('Male_Adult_07','m07','nar',B),('Male_Adult_09','m09','nar',C),('Male_Adult_10','m10','nar',None),('Male_Adult_17','m17','nar',None),('Police_Male_01','p01','nar',None),('Military_Male_02','s02','nar',None,None,0,1),('Military_Male_04','s04','nar',None,None,0,1),('Male_Child_01','c01','nar',B),('Male_Child_02','c02','nar',None)]
if __name__=='__main__':
    for q in LIST:
        if len(sys.argv)>1 and q[1] not in sys.argv[1:]: continue
        q=list(q)+[None]*(9-len(q)); CE.clear()
        try: bana(q[0],q[1],q[2],q[3],q[4],dark=q[5] or 0,camo=q[6] or 0,texid=q[7])
        except Exception as e: import traceback; print('X',q[1],traceback.format_exc()[-700:],flush=True)
