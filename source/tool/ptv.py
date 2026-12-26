# चेहरे का सामने से झटपट चित्र
exec(open('ptest.py').read().split("for n,p in")[0])
from sculptor import ras
def view(p,A,B,tone):
    S=A.shape[0]; f=BF[:,:,0]; uv=BF[:,:,1]; T=tris(np.arange(f.size).reshape(-1,4)); v=p.V[f.ravel()]; q=VT[uv.ravel()]; H=700; sc=H/.27; xyz=np.stack([H/2+v[:,0]*sc,H/2-(v[:,1]-p.eye[1]+.03)*sc,v[:,2]],1); o,z=ras(H,H,T,xyz,np.c_[q,p.N[f.ravel()]]); ok=z>-1e8; u=np.clip((o[...,0]*S).astype(int),0,S-1); w=np.clip(((1-o[...,1])*S).astype(int),0,S-1); a=A[w,u]/255.; b=B[w,u]/255.; k=a[...,0:1]*2; al=np.array(tone)*k**np.array([.9,1.1,1.2]); bl=(a[...,1:2]-.32)*.55; al=al*np.exp(-np.maximum(bl,-.2)*np.array([.10,.95,1.02])); br=np.clip(a[...,3:4]*1.15,0,.9); al=al*(1-br)+br*np.array([.03,.02,.013]); al=al*(1-b[...,0:1]*[.2,.44,.47]); n=o[...,2:5]; n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-6; d=np.clip((n@np.array([.45,.45,.77])+.3)/1.3,0,1)[...,None]; return np.uint8(np.clip(al*d*1.6+al*.25,0,1)**(1/2.2)*255*ok[...,None])
I=[]
for p,t in ((F,(.50,.30,.20)),(M,(.42,.24,.155))): A,B=skinmaps(p,2048); I.append(view(p,A,B,t))
Image.fromarray(np.concatenate(I,1)).save('/tmp/pv.jpg',quality=92)
