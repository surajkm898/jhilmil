from outfits import *; import time
def wr(f,arr): b=arr.tobytes(); f.write(struct.pack('<I',len(b))); f.write(b); f.write(b'\0'*((-len(b))%4))
def reorder(T): return T
def save(sex,name,p):
    t0=time.time(); ex=expr(p); sm=[]; A,B=skinmaps(p,2048); Image.fromarray(A).save(f'out/{name}_a.png'); Image.fromarray(B).save(f'out/{name}_b.png')
    # skin mesh with uv seams
    f=BF; uv=f[:,:,1]; key=f[:,:,0].astype(np.int64)*100000+uv; u,inv=np.unique(key,return_inverse=True); inv=inv.reshape(-1,4); vi=(u//100000).astype(int); ti=(u%100000).astype(int); vmap=vi; m=Mesh(p.V[vi],tris(inv),W0[vi],np.stack([VT[ti,0],1-VT[ti,1]],1),p.N[vi]); h=hairline(p,p.V); sc=ss(-.004,.012,h)*(W0[:,5]>.6); m.c=np.stack([sc,W0[:,5],np.zeros(len(p.V)),np.zeros(len(p.V))],1)[vi]
    ident=[p.d(IDENT[k]) for k in IDENT]; import sculptor,outfits as of_,hair as hr_; O=outfits(p); H=styles(p); sculptor.LOD=of_.LOD=1; hr_.LODH=1; O1=outfits(p); H1=styles(p); sculptor.LOD=of_.LOD=0; hr_.LODH=0; E=eyes(p);Te=teeth(p);La=lashes(p)
    with open(f'out/{name}.bin','wb') as fo:
        meta={'bones':BONES,'J':p.J.round(5).tolist(),'eye':p.eye.tolist(),'my':float(p.my),'ident':list(IDENT),'parts':[]}; blobs=[]
        def part(n,ms,mor=None,ixs=None): a=ms.pack(mor); ix=ms.T if ixs is None else ixs;  blobs.append(a.tobytes()); blobs.append(ix.astype(np.uint32).tobytes()); meta['parts'].append({'n':n,'nv':len(a),'st':a.itemsize,'ni':ix.size}); print(name,n,len(a),len(ix)) if n[0] in 'OH' else 0
        part('skin',m,[e[vi] for e in ex]); part('eyes',E); part('teeth',Te); part('lash',La,[e[La.src] for e in ex])
        # per outfit visible skin index
        q2={}; fk=BF[:,:,0]
        for k,(g,vis) in O.items(): part('o:'+k,g); 
        for k,(g,vis) in O.items():
            keep=set(map(tuple,np.sort(vis,1).tolist())); T0=tris(fk); T1=tris(inv); mk=np.array([tuple(x) in keep for x in np.sort(T0,1).tolist()]); ix=T1[mk]; blobs.append(ix.astype(np.uint32).tobytes()); meta['parts'].append({'n':'v:'+k,'nv':0,'st':0,'ni':ix.size}); cs=np.where(p.V[vi][:,1:2]>p.eye[1]-.16,.0105,.019); q=np.floor(p.V[vi]/cs).astype(np.int64); isl=np.floor(np.stack([VT[ti,0],VT[ti,1]],1)*6).astype(np.int64); key2=q[:,0]*73856093^q[:,1]*19349663^q[:,2]*83492791^isl[:,0]*7919^isl[:,1]*104729; _,fi,iv=np.unique(key2,return_index=True,return_inverse=True); L2=fi[iv.ravel()][ix]; L2=L2[(L2[:,0]!=L2[:,1])&(L2[:,1]!=L2[:,2])&(L2[:,0]!=L2[:,2])]; blobs.append(L2.astype(np.uint32).tobytes()); meta['parts'].append({'n':'w:'+k,'nv':0,'st':0,'ni':L2.size}); print('lod skin',k,len(ix),len(L2))
        for k,g in H.items(): part('h:'+k,g)
        for k,(g,vis) in O1.items(): part('O:'+k,g)
        for k,g in H1.items(): part('H:'+k,g)
        # identity morphs sparse: skin verts, eyes follow
        for k,dv in zip(IDENT,ident): d=dv[vi]; i=np.flatnonzero(np.abs(d).max(1)>2e-5); blobs.append(i.astype(np.uint32).tobytes()); blobs.append(np.round(d[i]/2*32767).astype(np.int16).tobytes()+b'\0'*(len(i)*6%4)); meta['parts'].append({'n':'i:'+k,'nv':len(i),'st':12,'ni':0,'id':1})
        for k,dv in zip(IDENT,ident): d=dv[La.src]; i=np.flatnonzero(np.abs(d).max(1)>2e-5); blobs.append(i.astype(np.uint32).tobytes()); blobs.append(np.round(d[i]/2*32767).astype(np.int16).tobytes()+b'\0'*(len(i)*6%4)); meta['parts'].append({'n':'l:'+k,'nv':len(i),'st':12,'ni':0,'id':1})
        js=json.dumps(meta).encode(); js+=b' '*((-len(js))%4); fo.write(struct.pack('<I',len(js))); fo.write(js); [fo.write(b) for b in blobs]
    print(name,'sec',time.time()-t0)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    F=Person('female',macro('female',RF,prop=.9,weight=-.08),{**both('eyes/*-eye-scale-incr',.95),**both('eyes/*-eye-height2-incr',.30),'neck/neck-scale-horiz-decr':.5,'neck/neck-scale-depth-decr':.3,'torso/torso-scale-horiz-decr':.45,'torso/torso-vshape-decr':.3,'head/head-invertedtriangular':.25,'head/head-age-decr':.22,'mouth/mouth-lowerlip-volume-incr':.22,'mouth/mouth-upperlip-volume-incr':.12,'mouth/mouth-scale-horiz-decr':.12,'nose/nose-scale-horiz-decr':.45,'nose/nose-point-width-decr':.3,'nose/nose-width2-decr':.25,'head/head-oval':.45,'chin/chin-width-decr':.45,'chin/chin-prominent-incr':.15,**both('cheek/*-cheek-bones-incr',.25),'forehead/forehead-scale-vert-decr':.25,'mouth/mouth-angles-up':.25,'head/head-scale-vert-decr':.15,**both('eyes/*-eye-corner2-up',.2)}); F.photo='Female_Adult_09'; save('female','naari',F)
    M=Person('male',macro('male',RF,prop=.9,muscle=.18,weight=-.12),{**both('eyes/*-eye-scale-incr',.5),'head/head-age-decr':.15,'torso/torso-scale-horiz-decr':.25,'nose/nose-scale-horiz-decr':.25,'head/head-rectangular':.2,'chin/chin-prominent-incr':.25,'chin/chin-width-incr':.15,'mouth/mouth-lowerlip-volume-decr':.25,'mouth/mouth-upperlip-volume-decr':.35,**both('cheek/*-cheek-bones-incr',.3)}); M.photo='Male_Adult_07'; save('male','nar',M)
    import gzip
    for n in('naari','nar'): b=open(f'out/{n}.bin','rb').read(); z=gzip.compress(b,9); open(f'out/{n}.gz','wb').write(z); print(n,len(b)/1e6,len(z)/1e6)
    s=strandtex(); Image.fromarray(np.dstack([s[...,0]]*3+[s[...,1]])).save('out/strand.png')
