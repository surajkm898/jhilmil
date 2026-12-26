// rasteriser: preview + UV baking. gcc -shared
#include <math.h>
#include <string.h>
// interpolate K attributes over screen/uv triangles with z test
void ras(int W,int H,int nt,const int*t,const float*xyz,int K,const float*at,float*zb,float*out,int cull){
 for(int i=0;i<nt;i++){ const float*a=xyz+3*t[i*3],*b=xyz+3*t[i*3+1],*c=xyz+3*t[i*3+2]; float A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(fabsf(A)<1e-9f||(cull&&A>0))continue; int x0=(int)fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=(int)fminf(W-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=(int)fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=(int)fminf(H-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/A,v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/A; if(u<-1e-4f||v<-1e-4f||u+v>1.0001f)continue; float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]); int o=y*W+x; if(z<=zb[o])continue; zb[o]=z; const float*p=at+K*t[i*3],*q=at+K*t[i*3+1],*r=at+K*t[i*3+2]; for(int k=0;k<K;k++)out[o*K+k]=p[k]+u*(q[k]-p[k])+v*(r[k]-p[k]); } } }
