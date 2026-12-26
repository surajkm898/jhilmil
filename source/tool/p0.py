from mh import *; from PIL import Image
V0,VT,G=base(); F=G['body'][:,:,0]; T=tris(F)
def shot(V,T,N,col,cx,cy,s,yaw,W=600,H=800):
    c,sn=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]); P=(V-[0,cy,0])@R.T; n=N@R.T; q=np.stack([W/2+(P[:,0]-cx)*s,H/2-P[:,1]*s,P[:,2]],1); o,z=ras(W,H,T,q,np.concatenate([n,col],1)); L=np.array([.45,.5,.75]);L/=np.linalg.norm(L); nn=o[...,:3]/np.maximum(np.linalg.norm(o[...,:3],axis=2,keepdims=True),1e-6); l=.30+.15*nn[...,1]+.8*np.clip(nn@L,0,1); im=np.where(z[...,None]>-1e8,o[...,3:]*l[...,None],.5); return np.uint8(255*np.clip(im,0,1)**(1/2.2))
rf={'caucasian':.55,'asian':.2,'african':.25}
A=morph(V0,macro('female',rf,prop=.8)); B=morph(V0,macro('male',rf,prop=.7,muscle=.25)); C=morph(V0,macro('female',rf,age=.85))
rows=[]
for v in (A,B,C):
    N=normals(v,T); col=np.tile([.55,.36,.25],(len(v),1)); e=joint(v,'l-eye-____head') if 'l-eye-____head' in skel['joints'] else bone(v,'eye.L')[0]; print(bone(v,'eye.L')[0],v[np.unique(F)].min(0),v[np.unique(F)].max(0))
    y=bone(v,'eye.L')[0][1]
    rows.append(np.concatenate([shot(v,T,N,col,0,y-.35,230,0),shot(v,T,N,col,0,y-.35,230,.75)],1))
Image.fromarray(np.concatenate(rows,1)[:, :]).resize((1800,400)).save('p0.png')
