import re,numpy as np,time,onnxruntime as ort
from kokoro_onnx import Kokoro
import pyworld as pw
_o=ort.SessionOptions(); _o.intra_op_num_threads=1
K=Kokoro.from_session(ort.InferenceSession('./lao/kokoro.onnx',_o),'./lao/voices.bin')
VO={k:np.load('./lao/voices.bin')[k] for k in np.load('./lao/voices.bin').files}
def mix(d): s=sum(d.values()); return sum(VO[k]*(w/s) for k,w in d.items()).astype(np.float32)
def ph(t): return K.tokenizer.phonemize(t,'hi')
def bolo(t,style,speed=1.,p=None):
    a,sr=K.create(p or ph(t),voice=style,speed=speed,lang='hi',is_phonemes=True); return a.astype(np.float64),sr
def f0(a,sr):
    f,_=pw.harvest(a,sr,f0_floor=60,f0_ceil=500); return float(np.median(f[f>0])) if (f>0).any() else 0
