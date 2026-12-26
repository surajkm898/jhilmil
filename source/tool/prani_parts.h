static float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return lerp(b,a,h)-k*h*(1-h);}
static float smax(float a,float b,float k){return -smin(-a,-b,k);}
static float sph(v3 p,v3 c,float r){return len(sub(p,c))-r;}
static float ell(v3 p,v3 c,v3 r){p=sub(p,c);float k0=len(V(p.x/r.x,p.y/r.y,p.z/r.z)),k1=len(V(p.x/(r.x*r.x),p.y/(r.y*r.y),p.z/(r.z*r.z)));return k1<1e-6f?-mn(r.x,mn(r.y,r.z)):k0*(k0-1)/k1;}
static float cone(v3 p,v3 a,v3 b,float r1,float r2){v3 ba=sub(b,a),pa=sub(p,a);float t=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,t)))-lerp(r1,r2,t);}
static float box(v3 p,v3 c,v3 h,float r){p=sub(p,c);float x=ab(p.x)-h.x+r,y=ab(p.y)-h.y+r,z=ab(p.z)-h.z+r;return len(V(mx(x,0),mx(y,0),mx(z,0)))+mn(mx(x,mx(y,z)),0)-r;}
static float torus(v3 p,v3 c,float R,float r){p=sub(p,c);float q=sq(p.x*p.x+p.z*p.z)-R;return sq(q*q+p.y*p.y)-r;}
static int gM,gOnly=-1; static float gD; static void U(float d,int m){ if((gOnly<0||m==gOnly)&&d<gD){gD=d;gM=m;} }
static void skinW(Vx*v,v3 p);
typedef float(*Sdf)(v3);
static v3 grad(Sdf s,v3 p,float e){ return nrm(V(s(V(p.x+e,p.y,p.z))-s(V(p.x-e,p.y,p.z)),s(V(p.x,p.y+e,p.z))-s(V(p.x,p.y-e,p.z)),s(V(p.x,p.y,p.z+e))-s(V(p.x,p.y,p.z-e)))); }
static void nets(Sdf s,v3 lo,v3 hi,float c,float scale,int skin,int fixedMat){ static u8*hid; if(!hid)hid=halloc(MAXV); 
  int X=(int)((hi.x-lo.x)/c)+2,Y=(int)((hi.y-lo.y)/c)+2,Z=(int)((hi.z-lo.z)/c)+2; unsigned long mk=hmark(); float*g=halloc(X*Y*Z*4); int*id=halloc(X*Y*Z*4);
  #define AT(i,j,k) ((k)*X*Y+(j)*X+(i))
  const int B=6; float rad=B*c*.87f*1.7f+.012f*(skin?1:4);
  for(int k=0;k<Z;k+=B)for(int j=0;j<Y;j+=B)for(int i=0;i<X;i+=B){ float d=s(V(lo.x+(i+B*.5f)*c,lo.y+(j+B*.5f)*c,lo.z+(k+B*.5f)*c)); int far=ab(d)>rad; for(int z=k;z<mn(k+B,Z);z++)for(int y=j;y<mn(j+B,Y);y++)for(int x=i;x<mn(i+B,X);x++) g[AT(x,y,z)]=far?d:s(V(lo.x+x*c,lo.y+y*c,lo.z+z*c)); }
  for(int k=0;k<Z-1;k++)for(int j=0;j<Y-1;j++)for(int i=0;i<X-1;i++){ int a=AT(i,j,k); float q[8]; int m=0; for(int e=0;e<8;e++){ q[e]=g[a+(e&1)+((e>>1)&1)*X+(e>>2)*X*Y]; if(q[e]<0)m|=1<<e; } id[a]=-1; if(m==0||m==255||nv>=MAXV-1)continue;
    v3 sm=V(0,0,0);int n=0; for(int e=0;e<8;e++)for(int ax=0;ax<3;ax++){ int o=e|(1<<ax); if(o==e||((m>>e)&1)==((m>>o)&1))continue; float t=q[e]/(q[e]-q[o]); v3 r=V(e&1,(e>>1)&1,e>>2); if(ax==0)r.x=t;else if(ax==1)r.y=t;else r.z=t; sm=add(sm,r);n++; }
    v3 p=add(lo,mul(add(V(i,j,k),mul(sm,1.f/n)),c)); v3 n_=grad(s,p,c*.35f); for(int it=0;it<2;it++){ float d=s(p); p=sub(p,mul(n_,cl(d,-c*.4f,c*.4f))); } n_=grad(s,p,c*.45f);
    float ao=0; for(int h=1;h<=4;h++){ float r=(skin?.012f:.09f)*h*(skin&&h>2?1.8f:1); ao+=(r-mn(r,mx(0,s(add(p,mul(n_,r))))))/r*(1.f/h); } ao=1-cl(ao*.42f,0,.92f);
    int mt=fixedMat>=0?fixedMat:gOnly; hid[nv]=0; if(skin){ int o=gOnly; gOnly=-1; float da=s(p); hid[nv]=da<-c*.55f-.001f; ao=0; for(int h=1;h<=4;h++){ float r=.012f*h*(h>2?1.8f:1); ao+=(r-mn(r,mx(0,s(add(p,mul(n_,r))))))/r*(1.f/h); } ao=1-cl(ao*.42f,0,.92f); gOnly=o; } id[a]=vert(mul(p,scale),n_,mt,ao); if(skin) skinW(&mv_[nv-1],p); }
  for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){ int a=AT(i,j,k); int in=g[a]<0; 
    if(ni>MAXI-20)break;
    #define FQ(n,p1,p2) if((g[a+n]<0)!=in){ int A=id[a],B_=id[a-p1],C=id[a-p1-p2],D=id[a-p2]; if(A>=0&&B_>=0&&C>=0&&D>=0&&!(hid[A]&&hid[B_]&&hid[C]&&hid[D])){ if(in)quad(A,B_,C,D);else quad(A,D,C,B_);} }
    FQ(1,X,X*Y) FQ(X,X*Y,1) FQ(X*Y,1,X) }
  hreset(mk); }
static void compact(){ int*m=halloc(nv*4); for(int i=0;i<nv;i++)m[i]=-1; for(int i=0;i<ni;i++)m[mi_[i]]=0; int k=0; for(int i=0;i<nv;i++)if(m[i]==0){m[i]=k;mv_[k++]=mv_[i];} for(int i=0;i<ni;i++)mi_[i]=m[mi_[i]]; nv=k; }
