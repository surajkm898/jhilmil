// नागद्वीप engine core: math, noise, mesh buffers
typedef unsigned char u8; typedef signed char i8; typedef unsigned short u16; typedef unsigned int u32;
#ifdef __wasm__
#define EX(n) __attribute__((export_name(#n)))
extern u8 __heap_base; static u32 hp_=0;
static void* halloc(u32 n){ if(!hp_) hp_=((u32)&__heap_base+15)&~15u; u32 p=hp_; hp_=(hp_+n+15)&~15u;
  u32 need=(hp_+65535)>>16, have=__builtin_wasm_memory_size(0); if(need>have) __builtin_wasm_memory_grow(0,need-have+16); return (void*)p; }
static u32 hmark(){ halloc(0); return hp_; } static void hreset(u32 m){ hp_=m; }
void* memset(void*d,int c,unsigned long n){ u8*p=d; while(n--)*p++=c; return d; }
void* memcpy(void*d,const void*s,unsigned long n){ u8*p=d;const u8*q=s; while(n--)*p++=*q++; return d; }
#else
#include <stdlib.h>
#include <string.h>
#define EX(n)
static u8* pool_; static size_t hp_=0;
static void* halloc(size_t n){ if(!pool_) pool_=calloc(1,900u<<20); size_t p=hp_; hp_=(hp_+n+15)&~(size_t)15; return pool_+p; }
static size_t hmark(){ return hp_; } static void hreset(size_t m){ hp_=m; }
#endif
#define PI 3.14159265f
#define sq(x) __builtin_sqrtf(x)
#define fl(x) __builtin_floorf(x)
#define ab(x) __builtin_fabsf(x)
#define mn(a,b) ((a)<(b)?(a):(b))
#define mx(a,b) ((a)>(b)?(a):(b))
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float lerp(float a,float b,float t){return a+(b-a)*t;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float sn(float x){ x=x*(1/(2*PI)); x-=fl(x+.5f); x*=2*PI; if(x>PI/2)x=PI-x; else if(x<-PI/2)x=-PI-x; float y=x*x; return x*(1+y*(-.16666667f+y*(.0083333f+y*(-.00019841f+y*2.7557e-6f)))); }
static float cs(float x){return sn(x+PI/2);}
static float at2(float y,float x){ float a=ab(x),b=ab(y); if(a+b<1e-9f)return 0; float m=mx(a,b),t=mn(a,b)/m,s=t*t; float r=((-.0464964749f*s+.15931422f)*s-.327622764f)*s*t+t; if(b>a)r=PI/2-r; if(x<0)r=PI-r; return y<0?-r:r; }
static float ex(float x){ x*=1.44269504f; if(x<-60)return 0; if(x>60)x=60; float i=fl(x),f=x-i; union{float f;int i;}u; u.i=((int)i+127)<<23; return u.f*(1+f*(.693147f+f*(.240227f+f*(.0555f+f*(.00961f+f*.00134f))))); }
static float lg2(float x){ union{float f;int i;}u; u.f=x; int e=((u.i>>23)&255)-127; u.i=(u.i&0x7fffff)|0x3f800000; float m=u.f,t=(m-1)/(m+1),s=t*t; return e+2.885390f*t*(1+s*(.333333f+s*(.2f+s*.142857f))); }
static float pw(float x,float y){ return x<=0?0:ex(y*lg2(x)*.693147f); }
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(v3 a){return sq(dot(a,a));}
static inline v3 nrm(v3 a){float l=len(a);return l>1e-9f?mul(a,1/l):V(0,1,0);}
static inline v3 mix3(v3 a,v3 b,float t){return add(a,mul(sub(b,a),t));}
typedef struct{v3 x,y,z;}m3; // columns
static inline v3 mv(m3 m,v3 v){return add(add(mul(m.x,v.x),mul(m.y,v.y)),mul(m.z,v.z));}
static inline v3 mtv(m3 m,v3 v){return V(dot(m.x,v),dot(m.y,v),dot(m.z,v));}
static inline m3 mm(m3 a,m3 b){m3 r={mv(a,b.x),mv(a,b.y),mv(a,b.z)};return r;}
static m3 rx(float a){float c=cs(a),s=sn(a);m3 r={{1,0,0},{0,c,s},{0,-s,c}};return r;}
static m3 ry(float a){float c=cs(a),s=sn(a);m3 r={{c,0,-s},{0,1,0},{s,0,c}};return r;}
static m3 rz(float a){float c=cs(a),s=sn(a);m3 r={{c,s,0},{-s,c,0},{0,0,1}};return r;}
static const m3 I3={{1,0,0},{0,1,0},{0,0,1}};
// ---- random + noise
static u32 rs_=1234567; static float rnd(){ rs_^=rs_<<13; rs_^=rs_>>17; rs_^=rs_<<5; return (rs_&0xffffff)/16777216.f; }
static float rr(float a,float b){return a+(b-a)*rnd();}
static inline u32 ih(int x,int y,int z){ u32 h=(u32)x*374761393u+(u32)y*668265263u+(u32)z*2147483647u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline float h01(int x,int y,int z){return (ih(x,y,z)&0xffffff)/16777216.f;}
static inline int wr(int a,int p){ if(!p)return a; a%=p; return a<0?a+p:a; }
static float pn(float x,float y,int per,int seed){ // gradient noise, tileable
  int X=(int)fl(x),Y=(int)fl(y); float fx=x-X,fy=y-Y,u=fx*fx*fx*(fx*(fx*6-15)+10),v=fy*fy*fy*(fy*(fy*6-15)+10); float g[4];
  for(int i=0;i<4;i++){ int a=i&1,b=i>>1; u32 h=ih(wr(X+a,per),wr(Y+b,per),seed)&7; static const float gx[8]={1,-1,0,0,.7f,-.7f,.7f,-.7f},gy[8]={0,0,1,-1,.7f,.7f,-.7f,-.7f}; g[i]=gx[h]*(fx-a)+gy[h]*(fy-b);} 
  return 1.5f*lerp(lerp(g[0],g[1],u),lerp(g[2],g[3],u),v); }
static float fbm(float x,float y,int o,int per,int seed){ float s=0,a=.5f; for(int i=0;i<o;i++){ s+=a*pn(x,y,per,seed+i); x*=2;y*=2;per*=2;a*=.5f;} return s; }
static float n3(v3 p){ int X=(int)fl(p.x),Y=(int)fl(p.y),Z=(int)fl(p.z); float x=p.x-X,y=p.y-Y,z=p.z-Z; x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
  #define Q(a,b,c) h01(X+a,Y+b,Z+c)
  return lerp(lerp(lerp(Q(0,0,0),Q(1,0,0),x),lerp(Q(0,1,0),Q(1,1,0),x),y),lerp(lerp(Q(0,0,1),Q(1,0,1),x),lerp(Q(0,1,1),Q(1,1,1),x),y),z)*2-1; }
static float worley(float x,float y,int per,int seed,float*second,int*id){ int X=(int)fl(x),Y=(int)fl(y); float a=9,b=9; for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ int cx=wr(X+i,per),cy=wr(Y+j,per); float dx=X+i+h01(cx,cy,seed)-x,dy=Y+j+h01(cx,cy,seed+7)-y,d=dx*dx+dy*dy; if(d<a){b=a;a=d;if(id)*id=ih(cx,cy,seed+3);}else if(d<b)b=d;} if(second)*second=sq(b); return sq(a); }
// ---- mesh buffer. 28 byte vertex
typedef struct{ float p[3]; i8 n[4]; u8 c[4]; u8 b[4]; u8 w[4]; } Vx;
static Vx*mv_; static u32*mi_; static int nv,ni; static const int MAXV=1400000,MAXI=4000000;
static void mbegin(){ if(!mv_){mv_=halloc(MAXV*sizeof(Vx));mi_=halloc(MAXI*4);} nv=ni=0; }
static int vert(v3 p,v3 n,int mat,float ao){ Vx*v=&mv_[nv]; v->p[0]=p.x;v->p[1]=p.y;v->p[2]=p.z; v->n[0]=(i8)(n.x*127);v->n[1]=(i8)(n.y*127);v->n[2]=(i8)(n.z*127);v->n[3]=(i8)(cl(ao,0,1)*127); v->c[0]=mat;v->c[1]=v->c[2]=v->c[3]=0; *(u32*)v->b=0;*(u32*)v->w=0; return nv++; }
static void uvw(int i,float u,float v,float sway,float ph){ u16*q=(u16*)mv_[i].b; q[0]=(u16)(cl(u,0,1)*65535);q[1]=(u16)(cl(v,0,1)*65535); mv_[i].w[0]=(u8)(cl(sway,0,1)*255);mv_[i].w[1]=(u8)(ph*255); }
static void tri(int a,int b,int c){mi_[ni++]=a;mi_[ni++]=b;mi_[ni++]=c;}
static void quad(int a,int b,int c,int d){tri(a,b,c);tri(a,c,d);}
EX(meshV) Vx* meshV(){return mv_;} EX(meshI) u32* meshI(){return mi_;} EX(meshNV) int meshNV(){return nv;} EX(meshNI) int meshNI(){return ni;}
