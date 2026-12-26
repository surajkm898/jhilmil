import os,subprocess,struct,gzip
s=open('./game/sculpt.h').read()
prim=s[s.index("static float smin"):s.index("enum{M_SKIN")]
nets=s[s.index("static void nets("):s.index("static void strands(")]
comp=s[s.index("static void compact()"):s.index("static void buildChar(")]
i=s.index("static v3 grad("); grad=s[i:s.index("\n",s.index("}",i))]
typ="typedef float(*Sdf)(v3);\n" if "typedef float(*Sdf)" not in grad else ""
open('prani_parts.h','w').write(prim+"static int gM,gOnly=-1; static float gD; static void U(float d,int m){ if((gOnly<0||m==gOnly)&&d<gD){gD=d;gM=m;} }\nstatic void skinW(Vx*v,v3 p);\n"+typ+grad+"\n"+nets+comp)
