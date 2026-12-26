// हर बिंदु पर कितना आसमान दिखता है (किरणें फेंककर)
#include <math.h>
#include <stdlib.h>
void ao(const float*P,const float*N,int nv,const float*T,int nt,int nr,float R,float*out){
 float*e=malloc(nt*48),*bc=malloc(nt*16); for(int t=0;t<nt;t++){const float*q=T+t*9; float c[3]={0},r=0; for(int k=0;k<3;k++){c[k]=(q[k]+q[3+k]+q[6+k])/3;} for(int j=0;j<3;j++){float d=0;for(int k=0;k<3;k++)d+=(q[j*3+k]-c[k])*(q[j*3+k]-c[k]); if(d>r)r=d;} bc[t*4]=c[0];bc[t*4+1]=c[1];bc[t*4+2]=c[2];bc[t*4+3]=sqrtf(r);}
 int*L=malloc(nt*4);
 for(int i=0;i<nv;i++){ const float*n=N+i*3; float o[3]={P[i*3]+n[0]*.0012f,P[i*3+1]+n[1]*.0012f,P[i*3+2]+n[2]*.0012f}; int m=0; for(int t=0;t<nt;t++){float dx=bc[t*4]-o[0],dy=bc[t*4+1]-o[1],dz=bc[t*4+2]-o[2],r=bc[t*4+3]; if(dx*dx+dy*dy+dz*dz<(R+r)*(R+r)&&dx*n[0]+dy*n[1]+dz*n[2]>-r)L[m++]=t;}
  float up[3]={fabsf(n[1])<.9f?0:1,fabsf(n[1])<.9f?1:0,0},a[3]={up[1]*n[2]-up[2]*n[1],up[2]*n[0]-up[0]*n[2],up[0]*n[1]-up[1]*n[0]}; float l=sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]); for(int k=0;k<3;k++)a[k]/=l; float b[3]={n[1]*a[2]-n[2]*a[1],n[2]*a[0]-n[0]*a[2],n[0]*a[1]-n[1]*a[0]}; float s=0;
  for(int r=0;r<nr;r++){ float u=(r+.5f)/nr,ph=r*2.399963f+i*.7f,sr=sqrtf(u),cz=sqrtf(1-u); float d[3]; for(int k=0;k<3;k++)d[k]=a[k]*cosf(ph)*sr+b[k]*sinf(ph)*sr+n[k]*cz; float best=R;
   for(int j=0;j<m;j++){ int t=L[j]; float cx=bc[t*4]-o[0],cy=bc[t*4+1]-o[1],cz_=bc[t*4+2]-o[2],pd=cx*d[0]+cy*d[1]+cz_*d[2],rr=bc[t*4+3]; if(cx*cx+cy*cy+cz_*cz_-pd*pd>rr*rr)continue; const float*q=T+t*9; float e1[3],e2[3],p[3],v[3],w[3]; for(int k=0;k<3;k++){e1[k]=q[3+k]-q[k];e2[k]=q[6+k]-q[k];v[k]=o[k]-q[k];} p[0]=d[1]*e2[2]-d[2]*e2[1];p[1]=d[2]*e2[0]-d[0]*e2[2];p[2]=d[0]*e2[1]-d[1]*e2[0]; float de=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2]; if(fabsf(de)<1e-12f)continue; de=1/de; float uu=(v[0]*p[0]+v[1]*p[1]+v[2]*p[2])*de; if(uu<0||uu>1)continue; w[0]=v[1]*e1[2]-v[2]*e1[1];w[1]=v[2]*e1[0]-v[0]*e1[2];w[2]=v[0]*e1[1]-v[1]*e1[0]; float vv=(d[0]*w[0]+d[1]*w[1]+d[2]*w[2])*de; if(vv<0||uu+vv>1)continue; float tt=(e2[0]*w[0]+e2[1]*w[1]+e2[2]*w[2])*de; if(tt>.0002f&&tt<best)best=tt; }
   s+=best/R>=1?1:best/R*.75f; } out[i]=s/nr; } free(e);free(bc);free(L); }
