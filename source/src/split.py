w=open('../../game/world.h').read()
tex=w[:w.index('// ===== terrain =====')]
col=w[w.index('// ===== colliders ====='):w.index('// ===== static architecture')]
arch=w[w.index('// ===== static architecture'):w.index('static int doorCol;')]
hut=w[w.index('static void tube(v3 a,v3 b,float r1,float r2,int sg,float u0);'):w.index('static void village(){')]
plants=w[w.index('// ===== plants ====='):w.index('// ===== props =====')]
cull=w[w.index('// instance culling'):]
hterr=w[w.index('static float hAt(float x,float z)'):w.index('// ===== colliders =====')]
# extra textures
tex=tex.replace("    default:{ // 11 carved","""    case 14:{ float n=fbm(u*5,v*5,5,5,171),g=pn(u*200,v*200,200,172),w=worley(u*70,v*70,70,173,&b2,0); float cr=0; { float wn=.4f*fbm(u*8,v*8,3,8,174); float q=worley(u*4+wn,v*4+wn,4,175,&b2,0); cr=ss(.022f,.0f,b2-q)*ss(.05f,.35f,pn(u*4,v*4,4,176)); } float st=ss(.42f,.15f,w); h=.45f+.22f*st+.1f*g+.12f*n-.35f*cr; float d=(.80f+.30f*n+.22f*st+.10f*g)*(1-.5f*cr); px(i,.155f*d,.152f*d,.150f*d,h,.88f-.10f*st,.6f+.4f*st); str=3.2f; break; }
    case 15:{ float cx=u*4,cy=v*4; int r=(int)cy; cx+=(r&1)*.5f; int k=(int)fl(cx); float fx=cx-k,fy=cy-r; id=ih(wr(k,4),r,181); float e=mn(mn(fx,1-fx),mn(fy,1-fy))+.004f*pn(u*30,v*30,30,182); float bev=ss(.008f,.04f,e); float n=fbm(u*9,v*9,5,9,183),g=fbm(u*60,v*60,3,60,184); h=.2f+.55f*bev+.12f*n+.1f*g+.06f*((id&255)/255.f); float d=(.78f+.26f*((id>>8&255)/255.f)+.35f*n+.2f*g)*(.5f+.5f*bev); float wm=((id>>16)&255)/255.f; px(i,(.47f+.05f*wm)*d,.435f*d,(.385f-.04f*wm)*d,h,.80f,.4f+.6f*bev); str=5; break; }
    case 16:{ float n=fbm(u*3,v*3,6,3,191),g=fbm(u*40,v*40,4,40,192); float st=fbm(u*14,v*2,4,0,0); st=pn(u*14,v*2,0,193); st=fbm(u*16,v*16,3,16,193); float pe=ss(.34f,.46f,fbm(u*4,v*4,6,4,194))*.75f; h=.6f+.10f*g+.06f*n-.22f*pe; float d=1+.16f*n+.10f*g+.07f*st; px(i,lerp(.80f,.55f,pe)*d,lerp(.80f,.50f,pe)*d,lerp(.80f,.45f,pe)*d,h,.90f,1-.3f*pe); str=3.5f; break; }
    case 17:{ float n=fbm(u*4,v*4,6,4,201); float vein=1-ab(fbm(u*3+.6f*n,v*3+.6f*n,5,3,202))*7; vein=mx(vein,0); vein*=vein; float g=pn(u*90,v*90,90,203); h=.6f+.05f*g; float d=.93f+.10f*n-.20f*vein+.02f*g; px(i,.82f*d,.80f*d,.765f*d,h,.38f+.12f*n,1); str=1.5f; break; }
    default:{ // 11 carved""")
# blossom / marigold leaf textures: L 0 leaf, 1 palm, 2 fern, 3 flower, 4 blossom
tex=tex.replace("  else { for(int b=0;b<7;b++){ float x0","  else if(L==4){ for(int b=0;b<30;b++){ float x=.5f+rr(-.30f,.30f),y=.5f+rr(-.30f,.30f); for(int k=0;k<7;k++){ float br=rr(.75f,1.15f); float a0=rnd()*6.28f; float px_=x+rr(-.09f,.09f),py=y+rr(-.09f,.09f); for(int q=0;q<5;q++) leaf(px_,py,a0+q*1.2566f,rr(.030f,.045f),rr(.013f,.018f),V(.86f*br,.36f*br,.50f*br),0);} if(b%3==0)leaf(x,y,rnd()*6.28f,.07f,.017f,V(.2f,.3f,.1f),0);} }\n  else { for(int b=0;b<7;b++){ float x0")
tex=tex.replace("v3 bg=L==1?V(.20f,.26f,.08f)","v3 bg=L==4?V(.62f,.28f,.36f):L==1?V(.20f,.26f,.08f)")
plants=plants.replace("else if(t==7){ crownC","else if(t==3){ crownC=V(0,4.3f,0); for(int k=0;k<4;k++){float a=k*1.571f; tube(V(cs(a)*.45f,-.35f,sn(a)*.45f),V(cs(a)*.08f,.8f,sn(a)*.08f),.09f,.09f,5,0);} branch(V(0,-.4f,0),V(.1f,.95f,.04f),5.2f,.25f,0,.85f,lod); for(int i=0;i<nv;i++)if(mv_[i].c[0]==20)mv_[i].c[0]=24; }\n  else if(t==7){ crownC")
arch=arch.replace("mxcol","mxcol")
col=col.replace("Col C_[6000]","Col C_[9000]").replace("nC>=6000","nC>=9000").replace("stamp[6000]","stamp[9000]").replace("gNext[24000],gItem[24000]","gNext[60000],gItem[60000]").replace("nG>=24000","nG>=60000")
open('parts.h','w').write(tex+"""// ===== terrain =====
#define N 513
#define WS 768.f
#define CS (WS/(N-1))
static float H[N*N]; static u8 CT[N*N*4];
EX(hmap) float* hmap(){return H;} EX(ctrl) u8* ctrl(){return CT;}
"""+hterr+col+arch)
open('parts2.h','w').write(hut); open('plants.h','w').write(plants); open('cull.h','w').write(cull)
