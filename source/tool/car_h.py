# कॉन्सेप्ट कार (Eric Chadwick, Darmstadt Graphics Group, CC BY 4.0) -> src/car_asli.h
import numpy as np
z=np.load('./lao/model/car/car.npz'); V=z['V'].copy(); F=z['F']
V[:,2]-=.24; V[:,0]*=.80; V[:,2]*=.97; y=V[:,1]; V[:,1]=np.where(y<.62,y*1.06,.657+(y-.62)*1.34); V[:,3]/=.80; V[:,4]/=1.2; V[:,3:6]/=np.linalg.norm(V[:,3:6],axis=1)[:,None]
pal=sorted({tuple(r) for r in V[:,6:10].tolist()}); idx=[pal.index(tuple(r)) for r in V[:,6:10].tolist()]
o='// अपने आप बनी फ़ाइल: tool/car_h.py. मॉडल: Car Concept, Eric Chadwick / Darmstadt Graphics Group GmbH, CC BY 4.0 (घटाया और बदला हुआ)\n#define CARN %d\n#define CARF %d\nstatic const float carC[][4]={%s};\n'%(len(V),len(F),','.join('{%g,%g,%g,%g}'%p for p in pal))
o+='static const short carP[]={'+','.join(map(str,np.round(V[:,:3]*8000).astype(int).ravel()))+'};\nstatic const signed char carN[]={'+','.join(map(str,np.round(V[:,3:6]*127).astype(int).ravel()))+'};\nstatic const unsigned char carM[]={'+','.join(map(str,idx))+'};\nstatic const unsigned short carI[]={'+','.join(map(str,F.ravel()))+'};\n'
open('../../src/car_asli.h','w').write(o); print(V[:,:3].min(0),V[:,:3].max(0),len(o))
