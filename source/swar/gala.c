// "स्वर" इंजन का गला: LF ग्लॉटल स्रोत + पूरी नली (all-pole tube) + नाक + रगड़ वाला शोर. सब गणित अपना.
// gcc -O3 -march=native -ffast-math -shared -fPIC gala.c -o gala.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define PI 3.14159265358979323846
#define NRD 56
typedef struct { double te, tp, ta, alpha, eps, E0, wg; } LF;
static LF T[NRD]; static int ok = 0;
// Rd से LF का आकार (Fant 1995), अल्फ़ा और एप्सिलन हल करके
static void lf(double Rd, LF *o) { double Ra = (-1 + 4.8 * Rd) / 100, Rk = (22.4 + 11.8 * Rd) / 100, Rg = 1 / (4 * ((0.11 * Rd / (0.5 + 1.2 * Rk)) - Ra) / Rk); if (Ra < .004) Ra = .004; double tp = 1 / (2 * Rg), te = tp * (Rk + 1); if (te > .93) { tp *= .93 / te; te = .93; } double ta = Ra; if (ta > (1 - te) * .8) ta = (1 - te) * .8; double wg = PI / tp;
  double e = 1 / ta; for (int i = 0; i < 60; i++) { double f = 1 - exp(-e * (1 - te)) - e * ta, d = (1 - te) * exp(-e * (1 - te)) - ta; double n = e - f / d; if (!(n > 1e-3)) n = e * .5; if (fabs(n - e) < 1e-9) break; e = n; }
  double Ar = -(1 / (e * ta)) * ((1 - exp(-e * (1 - te))) / e - (1 - te) * exp(-e * (1 - te))); // वापसी का क्षेत्रफल
  double lo = -40, hi = 120; for (int i = 0; i < 90; i++) { double a = (lo + hi) / 2, E0 = -1 / (exp(a * te) * sin(wg * te)); double A = E0 * ((exp(a * te) * (a * sin(wg * te) - wg * cos(wg * te)) + wg) / (a * a + wg * wg)) + Ar; if (A > 0) lo = a; else hi = a; }
  double a = (lo + hi) / 2; *o = (LF){ te, tp, ta, a, e, -1 / (exp(a * te) * sin(wg * te)), wg }; }
static double pulse(const LF *l, double t) { if (t < l->te) return l->E0 * exp(l->alpha * t) * sin(l->wg * t); return -(1 / (l->eps * l->ta)) * (exp(-l->eps * (t - l->te)) - exp(-l->eps * (1 - l->te))); }
typedef struct { double a, b, c, y1, y2; } R; static void rs(R *r, double f, double bw, double fs) { if (f > fs * .485) f = fs * .485; double e = exp(-PI * bw / fs); r->c = -e * e; r->b = 2 * e * cos(2 * PI * f / fs); r->a = 1 - r->b - r->c; } static inline double rr(R *r, double x) { double y = r->a * x + r->b * r->y1 + r->c * r->y2; r->y2 = r->y1; r->y1 = y; return y; }
typedef struct { double a, b, c, x1, x2; } Z; static void zs(Z *z, double f, double bw, double fs) { R r = { 0 }; rs(&r, f, bw, fs); z->a = 1 / r.a; z->b = -r.b / r.a; z->c = -r.c / r.a; } static inline double zz(Z *z, double x) { double y = z->a * x + z->b * z->x1 + z->c * z->x2; z->x2 = z->x1; z->x1 = x; return y; }
static unsigned long long S = 88172645463325252ULL; static inline double nz(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return (double)(S >> 11) / 4503599627370496.0 - 1; }
static double gs(void) { double s = 0; for (int i = 0; i < 6; i++) s += nz(); return s * .7; }
// P: फ़्रेम (1ms) x 24. 0 f0,1 AV,2 Rd,3 AH,4 F1,5 F2,6 F3,7 F4,8 B1,9 B2,10 B3,11 नाक खंभा,12 नाक शून्य,13 AF,14 ff1,15 fb1,16 fg1,17 ff2,18 fb2,19 fg2,20 खनक(jitter),21 डगमग(shimmer),22 tube spacing,23 AVs(बंद मुँह की गूँज)
int gala(const float *P, int M, double fs, float *out, int N, unsigned long long seed) { if (!ok) { for (int i = 0; i < NRD; i++) lf(.3 + i * .05, &T[i]); ok = 1; } S = seed * 2654435761ULL + 88172645463325252ULL; for (int i = 0; i < 9; i++) nz();
  const int OS = 2; double F = fs * OS; R r[26] = { 0 }, np = { 0 }, f1 = { 0 }, f2 = { 0 }, vb = { 0 }; Z zn = { 0 }; double ph = 0, T0 = 1 / 120., am = 1, y1 = 0, asp = 0, asp2 = 0, dc = 0, dcx = 0, fl = 0, alt = 1; LF L = T[14]; int step = (int)(F / 1000), nr = 0; double h1 = 0, h2 = 0, h3 = 0, d1 = 0, d2 = 0, d3 = 0, d4 = 0, op = 0, frh = 0, b1c[2][3]; int st = 0;
  for (int j = 0; j < M; j++) { const float *p = P + j * 24, *q = P + (j + 1 < M ? j + 1 : j) * 24; double sp = p[22]; nr = 0; double fq[26], bw[26]; for (int k = 0; k < 4; k++) { fq[nr] = p[4 + k]; bw[nr] = k < 3 ? p[8 + k] : 190; nr++; } for (double f = p[7] + sp; f < 17500 && nr < 24; f += sp) { fq[nr] = f; bw[nr] = 90 + f * f * 1.25e-5; nr++; } for (int k = 0; k < nr; k++) rs(&r[k], fq[k], bw[k], F); { R a = r[0]; b1c[0][0] = a.a; b1c[0][1] = a.b; b1c[0][2] = a.c; rs(&a, fq[0] * 1.03, bw[0] * 1.7 + 15, F); b1c[1][0] = a.a; b1c[1][1] = a.b; b1c[1][2] = a.c; } rs(&np, p[11], 110, F); zs(&zn, p[12], 110, F); rs(&f1, p[14], p[15], F); rs(&f2, p[17], p[18], F); rs(&vb, 190, 170, F);
    for (int i = 0; i < step; i++) { double w = (double)i / step, av = p[1] + (q[1] - p[1]) * w, ah = p[3] + (q[3] - p[3]) * w, af = p[13] + (q[13] - p[13]) * w, avs = p[23] + (q[23] - p[23]) * w; ph += 1 / (T0 * F); if (ph >= 1) { ph -= 1; double f0 = p[0] + (q[0] - p[0]) * w; alt = -alt; T0 = 1 / (f0 * (1 + p[20] * gs() + alt * p[21] * .10)); am = 1 + p[21] * gs() + alt * p[21] * .5; double k = (p[2] + .03 * gs() - .3) / .05; int a = (int)k; if (a < 0) a = 0; if (a > NRD - 1) a = NRD - 1; L = T[a]; }
      double g = pulse(&L, ph) * am; op += ((ph > L.tp * .35 && ph < L.te + .04 ? 1. : 0.) - op) * .02; double n = nz(); /* साँस: हवा के खुलने के साथ */ asp += (n - asp) * .55; double a_ = (asp - asp2); asp2 += (asp - asp2) * .03; double src = g * av + a_ * ah * (.35 + .95 * op);
      int o = op > .5; if (o != st) st = o; r[0].a = b1c[st][0]; r[0].b = b1c[st][1]; r[0].c = b1c[st][2];
      double x = src; x = zz(&zn, rr(&np, x)); for (int k = nr - 1; k >= 0; k--) x = rr(&r[k], x); double v = rr(&vb, g * avs); /* रगड़ */ double n2 = nz(); double fx = rr(&f1, n2) * p[16] + rr(&f2, n2) * p[19]; double fh = fx - frh; frh += (fx - frh) * .10; double y = x + v * 1.2 + fh * af * (1 - .35 * (av > .05) * (1 - op));
      // 2x से 1x: चिकना निचला छन्ना
      d1 += (y - d1) * .78; d2 += (d1 - d2) * .78; if (i % OS == OS - 1) { int id = j * (step / OS) + i / OS; if (id < N) { double z = d2 - dcx + .9945 * dc; dcx = d2; dc = z; out[id] = (float)z; } } } }
  return 0; }
