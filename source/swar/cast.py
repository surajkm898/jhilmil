import sys,itertools,pickle; sys.path[:0]=['../../swar','./lao/st']
import injan as I, tez, numpy as np, sherpa_onnx as so, pyworld as pw
from scipy.signal import resample_poly
X=so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model='./lao/st/spk.onnx',num_threads=2))
def emb(x,sr=44100):
    s=X.create_stream(); s.accept_waveform(16000,resample_poly(x,16000,sr).astype(np.float32)); s.input_finished(); e=np.array(X.compute(s)); return e/np.linalg.norm(e)
if __name__=='__main__':
    T=['बचपन में मैं भी इसी घाट पर दीया जलाती थी, और दादी मुझे कहानी सुनाती थीं।','रात के नौ बजे हैं। अरे, वहाँ कोई सुन रहा है क्या? जल्दी चलो!']; R=[]
    for P in (range(5),range(5,10)):
        C=[{a:1.} for a in P]+[{a:.7,b:.3} for a in P for b in P if a!=b]
        for d in C:
            st=I.milao(d); x=[I.bolo(t,st,steps=6,seed=1) for t in T]; g=max(tez.galti(t,tez.suno(q,44100)) for t,q in zip(T,x)); y=np.concatenate(x); f,_=pw.harvest(resample_poly(y,1,2),22050,f0_floor=60,f0_ceil=500,frame_period=10); f=f[f>0]; R.append((d,emb(y),g,float(np.median(f)),float(12*np.log2(np.percentile(f,90)/np.percentile(f,10))),len(y)/44100)); print(d,round(g,2),round(R[-1][3]),round(R[-1][4],1),round(R[-1][5],1),flush=True)
    pickle.dump(R,open('./lao/st/cast.pk','wb'))
    E=np.array([r[1] for r in R]); S=E@E.T; print(np.round(S[np.ix_(range(5),range(5))],2)); print(np.round(S[np.ix_(range(25,30),range(25,30))],2))
