# आख़िरी जाँच: दो सुनने वाले, चाल, और हर किरदार की आवाज़ अलग है या नहीं
import sys; sys.path[:0]=['../../swar','./lao','./lao/st']
import path,pickle,os,re,tez,sun,numpy as np
from insaan import saaf; from jaanch import naam,khol
import injan as I
seen=set(); B=[]; R=[]; U={}
for v,t,p in path.L:
    if (v,t) in seen or not os.path.exists(naam(v,t)): continue
    seen.add((v,t)); f=naam(v,t); d=pickle.load(open(f,'rb')); s=saaf(t); n=len(re.sub(r'[ ़्.,!?।…]','',s)); R.append(n/d[2]); U.setdefault(v,[]).append((d[2],f))
    if d[3]>.2 and p!='naam':
        x=khol(d[0]); g=min(tez.galti(t,tez.suno(x,16000)),tez.galti(t,sun.suno(np.pad(x,(4000,8000)),16000))); 
        if g>.25: B.append((v,t,round(g,2),p))
print(len(seen),'अक्षर/सेकंड',np.percentile(R,[5,50,95]).round(1),'शक',len(B)); [print(b) for b in B]
pickle.dump(B,open('bure.pk','wb'))
from cast import emb
N=list(U); E=[]
for v in N: x=np.concatenate([khol(pickle.load(open(f,'rb'))[0]) for _,f in sorted(U[v],reverse=True)[:3]]); E.append(emb(x,16000))
E=np.array(E); S=E@E.T; np.fill_diagonal(S,0); print(sorted([(round(float(S[i,j]),2),N[i],N[j]) for i in range(len(N)) for j in range(i)],reverse=True)[:8])
