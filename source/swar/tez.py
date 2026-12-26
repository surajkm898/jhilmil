# तेज़ सुनने वाला: बोली सही निकली या नहीं
import sherpa_onnx as so, glob, numpy as np, os
from scipy.signal import resample_poly
_d=glob.glob('./lao/st/sherpa-onnx-omnilingual*/')[0]
R=so.OfflineRecognizer.from_omnilingual_asr_ctc(model=glob.glob(_d+'*.onnx')[0],tokens=_d+'tokens.txt',num_threads=int(os.environ.get('BOL_T','1')))
def suno(x,sr):
    x=resample_poly(x,16000,sr).astype(np.float32); s=R.create_stream(); s.accept_waveform(16000,x); R.decode_stream(s); return s.result.text.strip()
import re
_U=dict(zip('بپتٹجچحخدڈذرڑزژسشصضطظغفقکگلمنںہھثك','बपतटजचहखदडजरडजजसशसजतजगफककगलमन हहसक'.replace(' ','न')))
_U.update({'ع':'','ا':'','آ':'','و':'','ی':'','ے':'','ئ':'','ي':'','ۓ':'','ؤ':''})
_J={'ख':'क','घ':'ग','छ':'च','झ':'ज','ठ':'ट','ढ':'ड','थ':'त','ध':'द','फ':'प','भ':'ब','ट':'त','ड':'द','ण':'न','ष':'स','श':'स','ङ':'न','ञ':'न','ं':'न','ँ':'','य':'','व':'','ह':''}
_L={'t':'त','k':'क','g':'ग','r':'र','l':'ल','m':'म','n':'न','s':'स','p':'प','b':'ब','d':'द','j':'ज','c':'च','z':'ज','f':'फ'}
def dhancha(t):
    t=''.join(chr(0x900+(ord(c)&0x7f)) if 0x980<=ord(c)<0xd80 else _L.get(c,c) for c in t.replace('gh','g').lower())
    t=''.join(_U.get(c,c) for c in t.replace('\u093c','')); t=''.join(_J.get(c,c) for c in t if 'क'<=c<='ह' or c=='ं'); return re.sub(r'न(?=न)','',t)
def galti(t,y):
    a,b=dhancha(t),dhancha(y); d=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        p,d[0]=d[0],i
        for j,e in enumerate(b,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(c!=e))
    return d[-1]/max(3,len(a))
