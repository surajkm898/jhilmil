# Rocketbox की मोशन कैप्चर चालें (MIT) -> छोटा रूप: 26 हड्डियों के घुमाव + कूल्हे की जगह
import sys,os,json,struct,base64; sys.path.insert(0,'./lao/model/kaam'); from fbx import *
KT=46186158000.
HB=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','L Finger2','L Finger21','R Clavicle','R UpperArm','R Forearm','R Hand','R Finger2','R Finger21','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
PR=[-1,0,1,2,3,4,3,6,7,8,9,10,3,12,13,14,15,16,0,18,19,20,0,22,23,24]
def eul(e):
    e=np.radians(e); c,s=np.cos(e),np.sin(e); n=len(e); I=lambda:np.tile(np.eye(3),(n,1,1)); X=I();Y=I();Z=I()
    X[:,1,1]=c[:,0];X[:,1,2]=-s[:,0];X[:,2,1]=s[:,0];X[:,2,2]=c[:,0]; Y[:,0,0]=c[:,1];Y[:,0,2]=s[:,1];Y[:,2,0]=-s[:,1];Y[:,2,2]=c[:,1]; Z[:,0,0]=c[:,2];Z[:,0,1]=-s[:,2];Z[:,1,0]=s[:,2];Z[:,1,1]=c[:,2]; return Z@Y@X
def padh(f,fps=30):
    _,R=load(f); O=next(r for r in R if r[0]=='Objects')[2]; C=[k[1] for k in next(r for r in R if r[0]=='Connections')[2]]; M={k[1][0]:k for k in O if k[0]=='Model'}; nm={i:k[1][1].split('\0')[0] for i,k in M.items()}; pa={}; cn={}; cv={}
    CN={k[1][0] for k in O if k[0]=='AnimationCurveNode'}; CV={k[1][0]:k for k in O if k[0]=='AnimationCurve'}
    for c in C:
        if c[0]=='OO' and c[1] in M: pa[c[1]]=c[2]
        elif c[0]=='OP' and c[1] in CN and c[2] in M: cn[(c[2],c[3])]=c[1]
        elif c[0]=='OP' and c[1] in CV: cv[(c[2],c[3][-1])]=c[1]
    T1=max(kid(CV[i],'KeyTime')[1][0].max() for i in cv.values())/KT; T0=min(kid(CV[i],'KeyTime')[1][0].min() for i in cv.values())/KT; n=max(2,int(round((T1-T0)*fps))+1); ts=np.linspace(T0,T1,n)
    def pr(i,k,d): 
        for p in kid(M[i],'Properties70')[2]:
            if p[1][0]==k: return np.array(p[1][4:7],float)
        return np.array(d,float)
    def ch(i,k,d):
        b=np.tile(pr(i,k,d),(n,1)); 
        if (i,k) in cn:
            for a,x in enumerate('XYZ'):
                q=cv.get((cn[(i,k)],x))
                if q: K=CV[q]; t=kid(K,'KeyTime')[1][0]/KT; v=kid(K,'KeyValueFloat')[1][0].astype(float); v=np.degrees(np.unwrap(np.radians(v))) if 'Rot' in k else v; b[:,a]=np.interp(ts,t,v)
        return b
    G={}
    def gl(i):
        if i not in M: return np.tile(np.eye(4),(n,1,1))
        if i in G: return G[i]
        L=np.tile(np.eye(4),(n,1,1)); L[:,:3,:3]=eul(np.tile(pr(i,'PreRotation',(0,0,0)),(n,1)))@eul(ch(i,'Lcl Rotation',(0,0,0)))*ch(i,'Lcl Scaling',(1,1,1))[:,None,:]; L[:,:3,3]=ch(i,'Lcl Translation',(0,0,0)); G[i]=gl(pa.get(i,0))@L; return G[i]
    return {nm[i].replace('Bip01 ',''):gl(i) for i in M},ts
if __name__=='__main__':
    for f in sys.argv[1:]:
        g,ts=padh(f); P=lambda b:g[b][:,:3,3]; print(f,len(ts),round(ts[-1]-ts[0],2)); 
        for b in ('Bip01','Pelvis','L Foot','R Foot','Head','L Hand','R Hand','MotionExtractionHelper'):
            if b in g: print('  ',b,P(b)[0].round(1),'से',P(b)[-1].round(1),'फैलाव',np.ptp(P(b),0).round(1))
def quat(R):
    q=np.zeros((len(R),4)); 
    for i,m in enumerate(R):
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],np.trace(m)]])/3; w,v=np.linalg.eigh(K); q[i]=v[:,-1]*np.sign(v[3,-1] or 1)
    return q
def pack(sex,LIST,out):
    H=[]; D=b''
    for f,n,fps,loco in LIST:
        g,ts=padh(f,fps); T=len(ts)-1; hx=g['MotionExtractionHelper'][:,:3,3]; dz=hx[-1,2]-hx[0,2]; G=[]; 
        for b in HB: m=g[b][:,:3,:3]; G.append(m/np.linalg.norm(m,axis=1,keepdims=True))
        P=g['Pelvis'][:,:3,3]-hx; lf=g['L Foot'][:,:3,3]-hx; rf=g['R Foot'][:,:3,3]-hx; sh=0
        if loco: sh=int(np.argmax(lf[:T,2]))  # बायाँ पैर सबसे आगे = 0
        ix=(np.arange(T)+sh)%T; A=[]
        for j,p in enumerate(PR): L=G[j] if p<0 else np.transpose(G[p],(0,2,1))@G[j]; A.append(quat(L[ix]))
        A=np.stack(A,1); 
        q=np.round(A[...,:3]*32767).astype('<i2'); pv=np.round(P[ix]/100*8192).astype('<i2'); off=len(D); D+=np.concatenate([pv.reshape(T,3),q.reshape(T,-1)],1).astype('<i2').tobytes(); H.append(dict(n=n,o=off,T=T,d=round(float(ts[-1]-ts[0]),4),s=round(float(dz/100),4))); print(n,T,H[-1]['d'],'क़दम',H[-1]['s'],'रफ़्तार',round(dz/100/H[-1]['d'],2),'बायाँ आगे',sh,'पैर',lf[ix[0]].round(0),rf[ix[0]].round(0))
    f0=padh(LIST[0][0],30)[0]; P0=lambda b:f0[b][0,:3,3]/100; h=dict(c=H,hip=round(float(P0('Pelvis')[1]),4),ank=round(float(P0('L Foot')[1]),4),leg=round(float(np.linalg.norm(P0('L Thigh')-P0('L Calf'))+np.linalg.norm(P0('L Calf')-P0('L Foot'))),4)); j=json.dumps(h).encode(); j+=b' '*(-len(j)%4); raw=struct.pack('<I',len(j))+j+D; json.dump(base64.b64encode(raw).decode(),open(out,'w')); print(out,os.path.getsize(out)//1024,'KB',{k:h[k] for k in('hip','ank','leg')})
