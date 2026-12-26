#include "core.h"
#define MAXBIG 1
#include "parts.h"
typedef struct{float x,y,z,s,yaw,tint;}Inst; static Inst IN[10][20000]; static int nI[10];
static void inst(int t,float x,float y,float z,float s,float yaw){ if(nI[t]<20000){Inst i={x,y,z,s,yaw,rnd()};IN[t][nI[t]++]=i;} }
#include "parts2.h"
#include "ghar.h"
#include "city.h"
#include "bahar.h"
#include "plants.h"
#include "cull.h"

#include "sim.h"
#include "props.h"
#include "prani.h"
#include "yatayat.h"
#include "ras.h"
