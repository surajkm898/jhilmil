import sherpa_onnx,glob,numpy as np,soundfile as sf,sys,re
from scipy.signal import resample_poly
D='sherpa-onnx-whisper-small/'
import os; os.environ.setdefault('SANDBOX_X','1')
D='./lao/sherpa-onnx-whisper-small/'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=glob.glob(D+'*encoder.int8.onnx')[0],decoder=glob.glob(D+'*decoder.int8.onnx')[0],tokens=glob.glob(D+'*tokens.txt')[0],language='hi',task='transcribe',num_threads=2)
def suno(x,sr):
    if x.ndim>1: x=x.mean(1)
    x=resample_poly(x,16000,sr).astype(np.float32); s=R.create_stream(); s.set_option('max_tokens_per_second','30'); s.accept_waveform(16000,x); R.decode_stream(s); return s.result.text.strip()
def saf(t): return re.sub(r'[^\u0900-\u0963]','',t.replace('ँ','ं').replace('\u093c',''))
def cer(a,b):
    a,b=saf(a),saf(b); d=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        p,d[0]=d[0],i
        for j,e in enumerate(b,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(c!=e))
    return d[-1]/max(1,len(a))
if __name__=='__main__':
    for f in sys.argv[1:]: x,sr=sf.read(f); print(f,suno(x,sr))
