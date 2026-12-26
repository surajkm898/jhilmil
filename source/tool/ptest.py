import sys; from maps import *; from build import both,macro,RF,Person
import re; src=open('build.py').read(); i=src.index("    F=Person("); j=src.index("    import gzip"); code=src[i:j].replace("save('female','naari',F)","pass").replace("save('male','nar',M)","pass"); import textwrap; exec(textwrap.dedent(code))
for n,p in (('f',F),('m',M)): A,B=skinmaps(p,1024); Image.fromarray(np.dstack([A[...,0]]*3)).save(f'/tmp/a_{n}.png'); Image.fromarray(A[...,3]).save(f'/tmp/b_{n}.png'); Image.fromarray(A[...,1]).save(f'/tmp/c_{n}.png')
