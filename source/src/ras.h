// ===== रस: एक छोटी हिंदी भाषा. lexer -> one-pass compiler -> bytecode -> cooperative VM =====
// कहानी नाम ... बस | मान x = .. | अगर .. वरना .. बस | जबतक .. बस | बार n .. बस | काम f(a,b) .. लौटाओ x .. बस | रुको s | बाकी नाम host को जाते हैं
typedef double f64;
#ifdef __wasm__
__attribute__((import_module("env"),import_name("host"))) f64 host(int name,int argc,int argp,int task);
#else
static f64 host(int n,int c,int p,int t){return 0;}
#endif
enum{RT_EOF,RT_NUM,RT_STR,RT_ID,RT_OP,RT_NL}; enum{O_NUM,O_STR,O_GET,O_SET,O_LGET,O_LSET,O_ADD,O_SUB,O_MUL,O_DIV,O_MOD,O_EQ,O_NE,O_LT,O_GT,O_LE,O_GE,O_AND,O_OR,O_NOT,O_NEG,O_JMP,O_JZ,O_CALL,O_HOST,O_POP,O_WAIT,O_RET,O_END,O_DUP};
// मान: संख्या या लेख (NaN-box जैसा सरल tag)
typedef struct{f64 n;int s;}Val; // s>=0 -> string id
#define RC 60000
#define RSTR 200000
static int rcode[RC],rln[RC],rn_; static f64 rnum[4000]; static int rnn; static char rs[RSTR]; static int rsp_; static int rso[6000],rsl[6000],rsn;
static char rsrc[120000],rerr[400]; static const char*rp; static int rline,rt,rtv; static f64 rtn; static int rcalls;
#define RST 640
typedef struct{int name,addr,argc;}Fn; static Fn rf[300]; static int rfn; static int rg[600],rgn; static Val rgv[600]; static int rl[32],rlnn,inFn; static int rst[300][2],rstn; // stories
typedef struct{int on,pc,sp,fp,csp,wait; f64 t; Val st[RST]; struct{int pc,fp;}cs[24]; int story; Val ret;}Task; static Task rtk[24]; static Val rarg[16]; static int rsteps;
static int seq(const char*a,const char*b,int n){for(int i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static int intern(const char*s,int n){ for(int i=0;i<rsn;i++)if(rsl[i]==n&&seq(rs+rso[i],s,n))return i; if(rsn>=6000||rsp_+n+1>=RSTR)return 0; rso[rsn]=rsp_;rsl[rsn]=n; for(int i=0;i<n;i++)rs[rsp_++]=s[i]; rs[rsp_++]=0; return rsn++; }
static int slen(const char*s){int n=0;while(s[n])n++;return n;} static int K(const char*s){return intern(s,slen(s));}
static void fail(const char*m){ if(rerr[0])return; int n=0; const char*a="पंक्ति "; while(*a)rerr[n++]=*a++; char b[8];int k=0,l=rline;do{b[k++]='0'+l%10;l/=10;}while(l);while(k)rerr[n++]=b[--k]; a=": ";while(*a)rerr[n++]=*a++; while(*m&&n<380)rerr[n++]=*m++; rerr[n]=0; }
static int idc(unsigned char c){return c>=128||(c>='a'&&c<='z')||(c>='A'&&c<='Z')||c=='_'||(c>='0'&&c<='9');}
static int radj; static void nx(){ radj=1; for(;;){ if(*rp==' '||*rp=='\t')radj=0; while(*rp==' '||*rp=='\t'||*rp=='\r')rp++; if(*rp=='#'){while(*rp&&*rp!='\n')rp++;} else break; } rtv=0; unsigned char c=*rp; if(!c){rt=RT_EOF;return;} if(c=='\n'||c==';'){rp++;if(c=='\n')rline++;rt=RT_NL;return;}
  if(c>='0'&&c<='9'){ f64 v=0;while(*rp>='0'&&*rp<='9')v=v*10+(*rp++-'0'); if(*rp=='.'){rp++;f64 f=.1;while(*rp>='0'&&*rp<='9'){v+=f*(*rp++-'0');f*=.1;}} rt=RT_NUM;rtn=v;return; }
  if((unsigned char)rp[0]==0xE0&&(unsigned char)rp[1]==0xA5&&(unsigned char)rp[2]>=0xA6&&(unsigned char)rp[2]<=0xAF){ f64 v=0; while((unsigned char)rp[0]==0xE0&&(unsigned char)rp[1]==0xA5&&(unsigned char)rp[2]>=0xA6&&(unsigned char)rp[2]<=0xAF){v=v*10+((unsigned char)rp[2]-0xA6);rp+=3;} rt=RT_NUM;rtn=v;return; } // देवनागरी अंक
  if(c=='"'){ rp++; const char*s=rp; while(*rp&&*rp!='"'&&*rp!='\n')rp++; if(*rp!='"'){fail("उद्धरण चिह्न \" बंद नहीं हुआ");rt=RT_EOF;return;} rtv=intern(s,rp-s);rp++;rt=RT_STR;return; }
  if(idc(c)){ const char*s=rp; while(idc(*rp))rp++; rtv=intern(s,rp-s);rt=RT_ID;return; }
  rp++; rt=RT_OP; rtv=c; if((c=='='||c=='!'||c=='<'||c=='>')&&*rp=='='){rp++;rtv=c+256;} }
static void em(int o){ if(rn_<RC){rln[rn_]=rline;rcode[rn_++]=o;}else fail("कोड बहुत लंबा है"); }
static int kw_[16]; enum{K_STORY,K_LET,K_IF,K_ELSE,K_WHILE,K_REP,K_FN,K_RET,K_WAIT,K_END,K_AND,K_OR,K_NOT,K_YES,K_NO}; static int isK(int k){return rt==RT_ID&&rtv==kw_[k];}
static int isOp(int c){return rt==RT_OP&&rtv==c;} static void expr_(int p);
static int lfind(int n){for(int i=0;i<rlnn;i++)if(rl[i]==n)return i;return -1;} static int gfind(int n){for(int i=0;i<rgn;i++)if(rg[i]==n)return i; if(rgn>=600)return 0; rg[rgn]=n;rgv[rgn].n=0;rgv[rgn].s=-1;return rgn++;}
static int ffind(int n){for(int i=0;i<rfn;i++)if(rf[i].name==n)return i;return -1;}
static void call_(int name,int paren){ int ac=0; if(paren){ nx(); if(!isOp(')'))for(;;){expr_(0);ac++;if(isOp(','))nx();else break;} if(!isOp(')'))fail("कोष्ठक ) बंद करो");else nx(); } else if(rt!=RT_NL&&rt!=RT_EOF)for(;;){expr_(0);ac++;if(isOp(','))nx();else break;}
  int f=ffind(name); if(ac>12)fail("इतनी सारी चीज़ें एक साथ नहीं"); if(f>=0){ if(rf[f].argc!=ac)fail("काम को दी गई चीज़ों की गिनती ग़लत है"); em(O_CALL);em(f);em(ac);} else {em(O_HOST);em(name);em(ac);} }
static void prim(){ if(rt==RT_NUM){ if(rnn>=4000){fail("बहुत सारी संख्याएँ");return;} rnum[rnn]=rtn;em(O_NUM);em(rnn++);nx(); } else if(rt==RT_STR){em(O_STR);em(rtv);nx();} else if(isOp('(')){nx();expr_(0);if(!isOp(')'))fail("कोष्ठक ) बंद करो");else nx();} else if(isOp('-')){nx();prim();em(O_NEG);} else if(isK(K_NOT)){nx();expr_(5);em(O_NOT);} else if(isK(K_YES)||isK(K_NO)){rnum[rnn]=isK(K_YES);em(O_NUM);em(rnn++);nx();}
  else if(rt==RT_ID){ for(int i=0;i<=K_END;i++)if(rtv==kw_[i]){fail("यहाँ कोई मान चाहिए था");return;} int n=rtv;nx(); if(isOp('('))call_(n,1); else { int l=lfind(n); if(l>=0){em(O_LGET);em(l);} else {em(O_GET);em(gfind(n));} } } else fail("यहाँ कोई मान चाहिए था"); }
static void expr_(int p){ if(++rcalls>200){fail("बहुत उलझा हुआ हिसाब");rcalls--;return;} prim(); while(!rerr[0]){ int o=-1,q=0; if(isK(K_OR)){o=O_OR;q=1;} else if(isK(K_AND)){o=O_AND;q=2;} else if(rt==RT_OP)switch(rtv){case '='+256:o=O_EQ;q=3;break;case '!'+256:o=O_NE;q=3;break;case '<':o=O_LT;q=4;break;case '>':o=O_GT;q=4;break;case '<'+256:o=O_LE;q=4;break;case '>'+256:o=O_GE;q=4;break;case '+':o=O_ADD;q=5;break;case '-':o=O_SUB;q=5;break;case '*':o=O_MUL;q=6;break;case '/':o=O_DIV;q=6;break;case '%':o=O_MOD;q=6;break;} if(o<0||q<=p)break; nx();expr_(q);em(o); } rcalls--; }
static void rblock();
static void stmt(){ if(rt==RT_NL){nx();return;}
  if(isK(K_LET)){ nx(); if(rt!=RT_ID){fail("मान के बाद नाम चाहिए");return;} int n=rtv;nx(); if(!isOp('=')){fail("नाम के बाद = चाहिए");return;} nx();expr_(0); if(inFn){int l=lfind(n);if(l<0){if(rlnn>=32){fail("बहुत सारे नाम");return;}l=rlnn;rl[rlnn++]=n;}em(O_LSET);em(l);} else {em(O_SET);em(gfind(n));} }
  else if(isK(K_IF)){ nx();expr_(0);em(O_JZ);int a=rn_;em(0);rblock(); if(isK(K_ELSE)){em(O_JMP);int b=rn_;em(0);rcode[a]=rn_;nx(); if(isK(K_IF)){stmt();rcode[b]=rn_;return;} rblock();rcode[b]=rn_;} else rcode[a]=rn_; if(!isK(K_END)){fail("अगर को 'बस' से बंद करो");return;} nx(); }
  else if(isK(K_WHILE)){ int s=rn_;nx();expr_(0);em(O_JZ);int a=rn_;em(0);rblock();em(O_JMP);em(s);rcode[a]=rn_;if(!isK(K_END)){fail("जबतक को 'बस' से बंद करो");return;}nx(); }
  else if(isK(K_REP)){ nx();expr_(0); if(rlnn>=31){fail("बहुत सारे नाम");return;} int l=rlnn;rl[rlnn++]=-1-rn_; int was=inFn; em(O_LSET);em(l); int s=rn_;em(O_LGET);em(l);em(O_JZ);int a=rn_;em(0);rblock();em(O_LGET);em(l);rnum[rnn]=1;em(O_NUM);em(rnn++);em(O_SUB);em(O_LSET);em(l);em(O_JMP);em(s);rcode[a]=rn_;(void)was; if(!isK(K_END)){fail("बार को 'बस' से बंद करो");return;}nx(); }
  else if(isK(K_WAIT)){nx();expr_(0);em(O_WAIT);} else if(isK(K_RET)){nx(); if(rt==RT_NL||rt==RT_EOF){rnum[rnn]=0;em(O_NUM);em(rnn++);}else expr_(0);em(O_RET);}
  else if(rt==RT_ID){ for(int i=0;i<=K_END;i++)if(rtv==kw_[i]){fail("ये शब्द यहाँ नहीं आ सकता");return;} int n=rtv;nx(); if(isOp('=')){ nx();expr_(0);int l=lfind(n);if(l>=0){em(O_LSET);em(l);}else{em(O_SET);em(gfind(n));} } else {call_(n,isOp('(')&&radj);em(O_POP);} }
  else {fail("ये समझ नहीं आया");return;} if(rt!=RT_NL&&rt!=RT_EOF)fail("एक पंक्ति में एक ही बात लिखो"); }
static void rblock(){ while(!rerr[0]&&rt!=RT_EOF&&!isK(K_END)&&!isK(K_ELSE))stmt(); }
EX(rasSrc) char* rasSrc(){return rsrc;} EX(rasErr) char* rasErr(){return rerr;} EX(rasStr) char* rasStr(int i){return i<0||i>=rsn?rs:rs+rso[i];} EX(rasLen) int rasLen(int i){return i<0||i>=rsn?0:rsl[i];}
static int rinit; static void rin(){ if(rinit)return; rinit=1; static const char*w[]={"कहानी","मान","अगर","वरना","जबतक","बार","काम","लौटाओ","रुको","बस","और","या","नहीं","हाँ","ना"}; for(int i=0;i<15;i++)kw_[i]=K(w[i]); }
// add=0: सब नया; add=1: पुराने के साथ जोड़ो. लौटाता है पहली कहानी का नंबर, या -1
EX(rasCompile) int rasCompile(int add){ rin(); if(!add){rn_=rnn=rfn=rgn=rstn=0;for(int i=0;i<24;i++)rtk[i].on=0;} rerr[0]=0;rp=rsrc;rline=1;rcalls=0; int first=rstn,cs=rn_,n0=rnn,f0=rfn; // पहले सारे काम ढूँढो ताकि बाद में लिखे काम भी चलें
  { const char*save=rp; int prevNL=1; nx(); while(rt!=RT_EOF&&!rerr[0]){ if(prevNL&&isK(K_FN)){ nx(); if(rt!=RT_ID){fail("काम का नाम चाहिए");break;} if(rfn>=300){fail("बहुत सारे काम");break;} int n=rtv,ac=0;nx(); if(isOp('(')){nx();while(rt==RT_ID){ac++;nx();if(isOp(','))nx();} } int f=ffind(n); if(f<0||add){ if(f<0)f=rfn++; rf[f].name=n; } rf[f].argc=ac; } prevNL=rt==RT_NL; nx(); } rp=save;rline=1; }
  if(!rerr[0]){ nx(); while(rt!=RT_EOF&&!rerr[0]){ if(rt==RT_NL){nx();continue;} if(isK(K_FN)){ nx();int f=ffind(rtv);nx(); rlnn=0;inFn=1; if(isOp('(')){nx();while(rt==RT_ID){rl[rlnn++]=rtv;nx();if(isOp(','))nx();} if(!isOp(')')){fail("कोष्ठक ) बंद करो");break;}nx();} rf[f].addr=rn_; rblock(); if(!isK(K_END)){fail("काम को 'बस' से बंद करो");break;} nx(); rnum[rnn]=0;em(O_NUM);em(rnn++);em(O_RET);inFn=0; }
    else if(isK(K_STORY)){ nx(); if(rt!=RT_STR&&rt!=RT_ID){fail("कहानी का नाम चाहिए");break;} if(rstn>=300){fail("बहुत सारी कहानियाँ");break;} rst[rstn][0]=rtv;rst[rstn++][1]=rn_;nx();rlnn=0;inFn=1; rblock(); if(!isK(K_END)){fail("कहानी को 'बस' से बंद करो");break;} nx(); em(O_END);inFn=0; }
    else { if(rstn>=300)break; int j=rstn; rst[j][0]=K("मंत्र");rst[j][1]=rn_;rstn++; rlnn=0;inFn=0; while(!rerr[0]&&rt!=RT_EOF&&!isK(K_STORY)&&!isK(K_FN)){ if(isK(K_END)||isK(K_ELSE)){fail("यहाँ 'बस' या 'वरना' ज़्यादा है");break;} stmt(); } em(O_END); } } }
  if(rerr[0]){ rn_=cs;rnn=n0;rfn=add?f0:0;rstn=first;return -1; } return first; }
EX(rasFind) int rasFind(){ int n=K(rsrc); for(int i=rstn-1;i>=0;i--)if(rst[i][0]==n)return i; return -1; } EX(rasSize) int rasSize(){return rn_;}
EX(rasStart) int rasStart(int s){ if(s<0||s>=rstn)return -1; for(int i=0;i<24;i++)if(!rtk[i].on){ Task*t=&rtk[i]; t->on=1;t->pc=rst[s][1];t->sp=32;t->fp=0;t->csp=0;t->t=0;t->wait=0;t->story=s; for(int k=0;k<32;k++){t->st[k].n=0;t->st[k].s=-1;} return i; } return -1; }
EX(rasStop) void rasStop(int i){if(i>=0&&i<24)rtk[i].on=0;} EX(rasOn) int rasOn(int i){return i>=0&&i<24&&rtk[i].on;} EX(rasWake) void rasWake(int i,f64 v){ if(i>=0&&i<24&&rtk[i].on&&rtk[i].wait){Task*t=&rtk[i];t->wait=0;t->st[t->sp-1].n=v;t->st[t->sp-1].s=-1;} }
EX(rasArgN) f64 rasArgN(int i){return rarg[i].n;} EX(rasArgS) int rasArgS(int i){return rarg[i].s;}
static int retS=-1; EX(rasRetS) void rasRetS(int s){retS=s;} EX(rasIntern) int rasIntern(){return K(rsrc);} EX(rasBlock) void rasBlock(int i){rtk[i].wait=1;}
EX(rasGet) f64 rasGet(){return rgv[gfind(K(rsrc))].n;} EX(rasSet) void rasSet(f64 v){int g=gfind(K(rsrc));rgv[g].n=v;rgv[g].s=-1;}
static int truth(Val v){return v.s>=0?rsl[v.s]>0:v.n!=0;}
static Val cat(Val a,Val b){ static char t[2000];int n=0; Val v[2]={a,b}; for(int k=0;k<2;k++){ if(v[k].s>=0)for(int i=0;i<rsl[v[k].s]&&n<1900;i++)t[n++]=rs[rso[v[k].s]+i]; else { f64 x=v[k].n; if(x<0){t[n++]='-';x=-x;} if(x>1e9)x=1e9; int q=(int)(x*100+.5),w=q/100,f=q%100; char d[12];int m=0;do{d[m++]='0'+w%10;w/=10;}while(w);while(m)t[n++]=d[--m]; if(f){t[n++]='.';t[n++]='0'+f/10;if(f%10)t[n++]='0'+f%10;} } } Val r={0,intern(t,n)};return r; }
EX(rasTick) void rasTick(f64 dt){ for(int i=0;i<24;i++){ Task*t=&rtk[i]; if(!t->on||t->wait)continue; if(t->t>0){t->t-=dt;if(t->t>0)continue;} int bud=20000; 
  #define PU(N_,S_) {if(t->sp>=RST-1){t->on=0;break;}t->st[t->sp].n=N_;t->st[t->sp++].s=S_;}
  #define L_(k) t->st[t->fp+(k)]
  while(t->on&&bud-->0){ int o=rcode[t->pc++]; Val*T=&t->st[t->sp]; switch(o){ case O_NUM:PU(rnum[rcode[t->pc]],-1)t->pc++;break; case O_STR:PU(0,rcode[t->pc])t->pc++;break; case O_GET:{Val v=rgv[rcode[t->pc++]];PU(v.n,v.s)}break; case O_SET:rgv[rcode[t->pc++]]=T[-1];t->sp--;break; case O_LGET:{Val v=L_(rcode[t->pc++]);PU(v.n,v.s)}break; case O_LSET:L_(rcode[t->pc++])=T[-1];t->sp--;break;
    case O_ADD: if(T[-2].s>=0||T[-1].s>=0)T[-2]=cat(T[-2],T[-1]);else T[-2].n+=T[-1].n; t->sp--;break; case O_SUB:T[-2].n-=T[-1].n;t->sp--;break; case O_MUL:T[-2].n*=T[-1].n;t->sp--;break; case O_DIV:T[-2].n=T[-1].n==0?0:T[-2].n/T[-1].n;t->sp--;break; case O_MOD:{int b=(int)T[-1].n;T[-2].n=b?((int)T[-2].n)%b:0;t->sp--;}break;
    case O_EQ:case O_NE:{int e=(T[-2].s>=0)==(T[-1].s>=0)&&(T[-2].s>=0?T[-2].s==T[-1].s:T[-2].n==T[-1].n);T[-2].n=o==O_EQ?e:!e;T[-2].s=-1;t->sp--;}break; case O_LT:T[-2].n=T[-2].n<T[-1].n;t->sp--;break;case O_GT:T[-2].n=T[-2].n>T[-1].n;t->sp--;break;case O_LE:T[-2].n=T[-2].n<=T[-1].n;t->sp--;break;case O_GE:T[-2].n=T[-2].n>=T[-1].n;t->sp--;break;
    case O_AND:T[-2].n=truth(T[-2])&&truth(T[-1]);T[-2].s=-1;t->sp--;break; case O_OR:T[-2].n=truth(T[-2])||truth(T[-1]);T[-2].s=-1;t->sp--;break; case O_NOT:T[-1].n=!truth(T[-1]);T[-1].s=-1;break; case O_NEG:T[-1].n=-T[-1].n;break; case O_JMP:t->pc=rcode[t->pc];break; case O_JZ:{int a=rcode[t->pc++];t->sp--;if(!truth(t->st[t->sp]))t->pc=a;}break; case O_POP:t->sp--;break; case O_WAIT:t->t=T[-1].n;t->sp--;if(t->t<=0)t->t=.0001;bud=0;break;
    case O_CALL:{int f=rcode[t->pc++],ac=rcode[t->pc++]; if(t->csp>=23||t->sp+40>=RST){t->on=0;host(K("गड़बड़"),0,0,i);break;} int nf=t->sp-ac; t->cs[t->csp].pc=t->pc;t->cs[t->csp++].fp=t->fp; for(int k=ac;k<16;k++){t->st[nf+k].n=0;t->st[nf+k].s=-1;} t->fp=nf;t->sp=nf+16;t->pc=rf[f].addr;}break; case O_RET:{Val v=T[-1]; if(!t->csp){t->on=0;break;} int nf=t->fp;t->csp--;t->pc=t->cs[t->csp].pc;t->fp=t->cs[t->csp].fp;t->sp=nf;PU(v.n,v.s)}break;
    case O_HOST:{int n=rcode[t->pc++],ac=rcode[t->pc++]; for(int k=0;k<ac;k++)rarg[k]=t->st[t->sp-ac+k]; t->sp-=ac; retS=-1; f64 v=host(n,ac,0,i); PU(v,retS) if(t->wait)bud=0;}break; default:t->on=0; } }
  if(t->on&&bud==0&&!t->wait&&t->t<=0)t->t=.0001; } }
