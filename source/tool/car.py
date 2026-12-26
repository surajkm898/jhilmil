import json,struct,numpy as np,fast_simplification as fs
b=open('cc.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[20+n+8:]
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4',5120:'i1',5122:'<i2'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; d=np.dtype(CT[a['componentType']]); c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c
    x=np.lib.stride_tricks.as_strided(np.frombuffer(B,d,1,o),(a['count'],c),(st,d.itemsize)) if 0 else np.stack([np.frombuffer(B[o+k*st:o+k*st+d.itemsize*c],d) for k in range(a['count'])]); return x
# सामान -> हमारे मटीरियल (40 रबर, 41 धातु, 42 सादा रंग, 43 बत्ती, 50 शीशा, 52 बॉडी रंग), रंग, कितने त्रिकोण बचें
MT={0:(42,(.03,)*3,.25),1:(50,(.03,.035,.04),.07),2:(40,(.02,)*3,.05),9:(42,(.8,.78,.7),1),10:(42,(.028,.028,.032),.075),11:(52,(1,1,1),.10),12:(43,(1,.45,.05),.5),13:(43,(1,.05,.03),.5),14:(43,(1,.95,.85),.5),15:(41,(.7,)*3,.3),17:(41,(.45,)*3,.3),18:(40,(.028,)*3,1),19:(40,(.02,)*3,1),20:(41,(.62,)*3,.09),21:(41,(.20,)*3,.028)}
G={}
def walk(i,M):
    nd=j['nodes'][i]; T=np.eye(4); 
    if 'matrix' in nd: T=np.array(nd['matrix']).reshape(4,4).T
    else:
        S=np.diag([*nd.get('scale',[1,1,1]),1.]); x,y,z,w=nd.get('rotation',[0,0,0,1]); R=np.eye(4); R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; t=np.eye(4); t[:3,3]=nd.get('translation',[0,0,0]); T=t@R@S
    M=M@T; nm=nd.get('name') or ''
    if 'mesh' in nd and not nm.startswith('Interior') and 'Wipers' not in nm and nm not in('Engine','BodyHoodInterior01','BodyHoodInterior02','BodyHoodUnder') and 'BrakePad' not in nm:
        for p in j['meshes'][nd['mesh']]['primitives']:
            m=p['material']
            if m not in MT: continue
            v=acc(p['attributes']['POSITION']); q=(M@np.c_[v,np.ones(len(v))].T).T[:,:3]; N=(np.linalg.inv(M[:3,:3]).T@acc(p['attributes']['NORMAL']).T).T; G.setdefault((m,nm),[]).append((q,N,acc(p['indices']).reshape(-1,3).astype(int)))
    for c in nd.get('children',[]): walk(c,M)
for r in j['scenes'][j.get('scene',0)]['nodes']: walk(r,np.eye(4))
from scipy.spatial import cKDTree
V=[];F=[];o=0
for (m,nm),L in G.items():
    for q,N,f in L:
        key=np.round(q,4); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); g=inv[f]; g=g[(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2])]
        r=MT[m][2]
        if r<1 and len(g)>60: P2,g2=fs.simplify(u.astype(np.float32),g.astype(np.int32),target_reduction=1-r,agg=4)
        else: P2,g2=u,g
        fn=np.cross(P2[g2[:,1]]-P2[g2[:,0]],P2[g2[:,2]]-P2[g2[:,0]]); ar=np.linalg.norm(fn,axis=1); g2=g2[ar>1e-9]; fn=fn[ar>1e-9]/ar[ar>1e-9][:,None]
        # हर कोने पर असली चिकना नॉर्मल, पर तीखे किनारे तीखे रहें
        T=cKDTree(q); co=P2[g2].reshape(-1,3); d,ix=T.query(co,k=6); cf=np.repeat(fn,3,0); s=(N[ix]*cf[:,None]).sum(2)-d*20; b_=ix[np.arange(len(ix)),s.argmax(1)]; nn=N[b_]; nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; bad=(nn*cf).sum(1)<.3; nn[bad]=cf[bad]
        a=np.c_[co,nn]; k=np.round(np.c_[co*2000,nn*7]).astype(int); u3,i3,v3=np.unique(k,axis=0,return_index=True,return_inverse=True); A=a[i3]
        V.append(np.c_[A,np.full(len(A),MT[m][0]),np.tile(MT[m][1],(len(A),1))]); F.append(v3.reshape(-1,3)+o); o+=len(A)
V=np.concatenate(V); F=np.concatenate(F); lo,hi=V[:,:3].min(0),V[:,:3].max(0); print(lo,hi,len(V),len(F))
np.savez('car.npz',V=V,F=F)
