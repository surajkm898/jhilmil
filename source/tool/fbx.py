import struct,zlib,numpy as np
def load(f):
    b=open(f,'rb').read(); ver=struct.unpack('<I',b[23:27])[0]; big=ver>=7500; H='<QQQ' if big else '<III'; hs=struct.calcsize(H)
    def node(o):
        end,n,pl=struct.unpack_from(H,b,o); o+=hs; ln=b[o]; name=b[o+1:o+1+ln].decode('latin1'); o+=1+ln
        if end==0: return None,o
        P=[]
        for _ in range(n):
            t=chr(b[o]); o+=1
            if t in 'CB': P.append(b[o]); o+=1
            elif t=='Y': P.append(struct.unpack_from('<h',b,o)[0]); o+=2
            elif t=='I': P.append(struct.unpack_from('<i',b,o)[0]); o+=4
            elif t=='L': P.append(struct.unpack_from('<q',b,o)[0]); o+=8
            elif t=='F': P.append(struct.unpack_from('<f',b,o)[0]); o+=4
            elif t=='D': P.append(struct.unpack_from('<d',b,o)[0]); o+=8
            elif t in 'SR': l=struct.unpack_from('<I',b,o)[0]; o+=4; P.append(b[o:o+l] if t=='R' else b[o:o+l].decode('utf8','replace')); o+=l
            else:
                l,e,c=struct.unpack_from('<III',b,o); o+=12; r=b[o:o+c]; o+=c; r=zlib.decompress(r) if e else r; P.append(np.frombuffer(r,{'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'u1','c':'u1'}[t],l))
        K=[]
        while o<end:
            k,o=node(o)
            if k is None: break
            K.append(k)
        return (name,P,K),end
    o=27; R=[]
    while o<len(b)-200:
        k,o=node(o)
        if k is None: break
        R.append(k)
    return ver,R
def kid(n,k): return next((x for x in n[2] if x[0]==k),None)
def kids(n,k): return [x for x in n[2] if x[0]==k]
