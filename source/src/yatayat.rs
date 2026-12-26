//! ===== यातायात (Rust): कार, ऑटो, बस, जीप. बाएँ चलते हैं, सिग्नल मानते हैं, लोगों के लिए रुकते हैं =====
#![no_std]
#![allow(static_mut_refs, clippy::missing_safety_doc)]
use core::panic::PanicInfo;
#[panic_handler]
fn panic(_: &PanicInfo) -> ! { loop {} }
extern "C" {
    fn w_sn(x: f32) -> f32;
    fn w_at2(y: f32, x: f32) -> f32;
    fn w_sq(x: f32) -> f32;
    fn w_road(k: i32) -> *const f32;
    fn w_roadn(k: i32) -> i32;
    fn w_peds(n: *mut i32) -> *const f32;
}
const N: usize = 28;
const RX: [f32; 5] = [-242.0, -188.0, -134.0, -80.0, -26.0];
const RZ: [f32; 7] = [-162.0, -108.0, -54.0, 0.0, 54.0, 108.0, 162.0];
const LANE: f32 = 2.05;
const RAD: f32 = 7.0;
#[derive(Clone, Copy)]
#[repr(C)]
pub struct Out { on: f32, kind: f32, x: f32, y: f32, z: f32, yaw: f32, v: f32, steer: f32, col: f32, honk: f32, pitch: f32, brake: f32 }
#[derive(Clone, Copy, PartialEq)]
enum Way { Grid, Turn, Hw(bool) }
#[derive(Clone, Copy)]
struct Car { way: Way, a: usize, b: usize, c: usize, s: f32, len: f32, p: [[f32; 2]; 3], wait: f32, gone: f32, y1: f32 }
static mut OUT: [Out; N] = [Out { on: 0.0, kind: 0.0, x: 0.0, y: 0.0, z: 0.0, yaw: 0.0, v: 0.0, steer: 0.0, col: 0.0, honk: 0.0, pitch: 0.0, brake: 0.0 }; N];
static mut CARS: [Car; N] = [Car { way: Way::Grid, a: 0, b: 1, c: 2, s: 0.0, len: 40.0, p: [[0.0; 2]; 3], wait: 0.0, gone: 0.0, y1: 5.0 }; N];
static mut SEED: u32 = 0x9E3779B9;
static mut CUM: [f32; 900] = [0.0; 900];
static mut TIME: f32 = 0.0;
static mut CNT: usize = 0;
fn rnd() -> f32 { unsafe { SEED ^= SEED << 13; SEED ^= SEED >> 17; SEED ^= SEED << 5; (SEED & 0xffffff) as f32 / 16777216.0 } }
fn node(n: usize) -> [f32; 2] { [RX[n % 5], RZ[n / 5]] }
fn dist(a: [f32; 2], b: [f32; 2]) -> f32 { let (x, z) = (a[0] - b[0], a[1] - b[1]); unsafe { w_sq(x * x + z * z) } }
fn cos(x: f32) -> f32 { unsafe { w_sn(x + 1.570_796_3) } }
fn sin(x: f32) -> f32 { unsafe { w_sn(x) } }
fn dir(a: [f32; 2], b: [f32; 2]) -> [f32; 2] { let l = dist(a, b).max(1e-3); [(b[0] - a[0]) / l, (b[1] - a[1]) / l] }
fn left(p: [f32; 2], d: [f32; 2], o: f32) -> [f32; 2] { [p[0] + d[1] * o, p[1] - d[0] * o] }
fn hw_ends(a: usize, b: usize) -> Option<bool> { if a == 32 && b == 0 { Some(true) } else if a == 0 && b == 32 { Some(false) } else { None } }
fn hw_len() -> f32 { unsafe { let n = w_roadn(0) as usize; CUM[n.max(1) - 1] } }
fn hw_at(s: f32, fwd: bool) -> ([f32; 2], [f32; 2], f32, f32) {
    unsafe {
        let n = w_roadn(0) as usize; let r = core::slice::from_raw_parts(w_road(0), n * 3);
        let q = if fwd { s } else { CUM[n - 1] - s }; let (mut lo, mut hi) = (0usize, n - 1);
        while hi - lo > 1 { let m = (lo + hi) / 2; if CUM[m] > q { hi = m } else { lo = m } }
        let t = ((q - CUM[lo]) / (CUM[hi] - CUM[lo]).max(1e-3)).clamp(0.0, 1.0);
        let p = [r[lo * 3] + (r[hi * 3] - r[lo * 3]) * t, r[lo * 3 + 2] + (r[hi * 3 + 2] - r[lo * 3 + 2]) * t];
        let (i0, i1) = (lo.saturating_sub(1), (hi + 1).min(n - 1));
        let d0 = dir([r[i0 * 3], r[i0 * 3 + 2]], [r[hi * 3], r[hi * 3 + 2]]); let d1 = dir([r[lo * 3], r[lo * 3 + 2]], [r[i1 * 3], r[i1 * 3 + 2]]);
        let mut d = [d0[0] + (d1[0] - d0[0]) * t, d0[1] + (d1[1] - d0[1]) * t]; if !fwd { d = [-d[0], -d[1]]; }
        let y = r[lo * 3 + 1] + (r[hi * 3 + 1] - r[lo * 3 + 1]) * t; let g = (r[hi * 3 + 1] - r[lo * 3 + 1]) / (CUM[hi] - CUM[lo]).max(0.1);
        (left(p, d, 1.85), d, y + 0.05, if fwd { g } else { -g })
    }
}
fn entry(a: usize, b: usize) -> ([f32; 2], [f32; 2]) { if let Some(f) = hw_ends(a, b) { let (p, d, _, _) = hw_at(16.0, f); return (p, d); } let (pa, pb) = (node(a), node(b)); let d = dir(pa, pb); (left([pa[0] + d[0] * RAD, pa[1] + d[1] * RAD], d, LANE), d) }
fn exit(a: usize, b: usize) -> ([f32; 2], [f32; 2]) { if let Some(f) = hw_ends(a, b) { let (p, d, _, _) = hw_at(hw_len() - 16.0, f); return (p, d); } let (pa, pb) = (node(a), node(b)); let d = dir(pa, pb); (left([pb[0] - d[0] * RAD, pb[1] - d[1] * RAD], d, LANE), d) }
fn choose(a: usize, b: usize) -> usize {
    let (i, j) = (b % 5, b / 5); let mut o = [0usize; 5]; let mut n = 0;
    let mut add = |c: usize| { if c != a { o[n] = c; n += 1; } };
    if i < 4 { add(b + 1); } if i > 0 { add(b - 1); } if j < 6 { add(b + 5); } if j > 0 { add(b - 5); } if b == 32 { add(0); } if b == 0 { add(32); }
    if n == 0 { a } else { o[((rnd() * n as f32) as usize).min(n - 1)] }
}
fn start(c: &mut Car, a: usize, b: usize, s: f32) { c.a = a; c.b = b; c.c = choose(a, b); c.s = s; c.wait = 0.0; if let Some(f) = hw_ends(a, b) { c.way = Way::Hw(f); c.len = hw_len() - 32.0; } else { c.way = Way::Grid; c.len = dist(node(a), node(b)) - 2.0 * RAD; } }
fn place(c: &Car, o: &mut Out) {
    match c.way {
        Way::Grid => { let (p, d) = entry(c.a, c.b); o.x = p[0] + d[0] * c.s; o.z = p[1] + d[1] * c.s; o.yaw = unsafe { w_at2(d[0], d[1]) }; o.y = 5.03; o.pitch = 0.0; }
        Way::Hw(f) => { let (p, d, y, g) = hw_at(c.s + 16.0, f); o.x = p[0]; o.z = p[1]; o.yaw = unsafe { w_at2(d[0], d[1]) }; o.y = y; o.pitch = -g; }
        Way::Turn => { let t = (c.s / c.len).clamp(0.0, 1.0); let u = 1.0 - t; let q = |k: usize| u * u * c.p[0][k] + 2.0 * u * t * c.p[1][k] + t * t * c.p[2][k]; o.x = q(0); o.z = q(1); let e = |k: usize| u * (c.p[1][k] - c.p[0][k]) + t * (c.p[2][k] - c.p[1][k]); o.yaw = unsafe { w_at2(e(0), e(1)) }; o.y = 5.03; o.pitch = 0.0; }
    }
}
#[export_name = "trInit"]
pub unsafe extern "C" fn tr_init(n: i32, seed: u32) {
    SEED = seed | 1; let rn = w_roadn(0) as usize; let r = core::slice::from_raw_parts(w_road(0), rn * 3); CUM[0] = 0.0;
    for i in 1..rn { CUM[i] = CUM[i - 1] + dist([r[i * 3], r[i * 3 + 2]], [r[i * 3 - 3], r[i * 3 - 1]]); }
    CNT = (n as usize).min(N);
    for i in 0..N { let o = &mut OUT[i]; o.on = if i < CNT { 1.0 } else { 0.0 }; o.kind = [0.0, 1.0, 0.0, 1.0, 3.0, 0.0, 1.0, 2.0][i % 8]; o.col = rnd(); let c = &mut CARS[i];
        if i % 5 == 3 { let l = hw_len() - 32.0; if rnd() < 0.5 { start(c, 32, 0, rnd() * l) } else { start(c, 0, 32, rnd() * l) } } else { let a = ((rnd() * 35.0) as usize).min(34); let b = choose(99, a); if hw_ends(a, b).is_none() { start(c, a, b, rnd() * 38.0) } else { start(c, a, if a == 0 { 1 } else { 31 }, rnd() * 38.0) } }
        place(c, o); }
}
#[export_name = "trOut"]
pub unsafe extern "C" fn tr_out() -> *const Out { OUT.as_ptr() }
#[export_name = "trTake"]
pub unsafe extern "C" fn tr_take(i: i32) { let i = i as usize; if i < N { OUT[i].on = 0.0; CARS[i].gone = 25.0; } }
#[export_name = "trGreen"]
pub unsafe extern "C" fn tr_green(n: i32, ns: i32) -> i32 { green(n as usize, ns != 0) as i32 }
fn green(n: usize, ns: bool) -> bool { let t = unsafe { TIME } + ((n % 5 + n / 5) as f32) * 5.0; let k = (t / 20.0) as i32 as f32; let ph = t - k * 20.0; if ns { ph < 9.0 } else { ph > 10.0 && ph < 19.0 } }
fn signal(n: usize) -> bool { let (i, j) = (n % 5, n / 5); i > 0 && i < 4 && j > 0 && j < 6 && (i + j) % 2 == 0 }
#[export_name = "trStep"]
pub unsafe extern "C" fn tr_step(dt: f32, px: f32, pz: f32) {
    TIME += dt; let mut np = 0i32; let pp = w_peds(&mut np); let peds = core::slice::from_raw_parts(pp, np as usize * 2);
    for i in 0..CNT {
        if CARS[i].gone > 0.0 { CARS[i].gone -= dt; if CARS[i].gone > 0.0 { continue; } }
        let far = dist([OUT[i].x, OUT[i].z], [px, pz]);
        if OUT[i].on == 0.0 || (far > 210.0 && !matches!(CARS[i].way, Way::Hw(_)) && rnd() < dt * 0.6) {
            let a = ((rnd() * 35.0) as usize).min(34); let b = choose(99, a); if hw_ends(a, b).is_some() { continue; }
            let m = node(a); let d = dist(m, [px, pz]); if (d < 75.0 || d > 170.0) && OUT[i].on > 0.0 { continue; } if d < 60.0 { continue; }
            start(&mut CARS[i], a, b, 4.0); OUT[i].on = 1.0; OUT[i].v = 5.0; place(&CARS[i], &mut OUT[i]); continue;
        }
        let o = OUT[i]; let (sy, cy) = (sin(o.yaw), cos(o.yaw)); let hl = [2.1, 1.35, 4.0, 1.85][(o.kind as usize).min(3)];
        let mut want: f32 = match CARS[i].way { Way::Grid => [9.5, 7.5, 7.5, 9.0][(o.kind as usize).min(3)], Way::Turn => 4.2, Way::Hw(_) => [15.0, 10.0, 11.5, 14.0][(o.kind as usize).min(3)] };
        let c = &mut CARS[i]; let rest = c.len - c.s; if c.way != Way::Turn { want = want.min(4.0 + rest.max(0.0) * 0.45); }
        let mut block = false; let patient = c.wait < 11.0;
        for j in 0..CNT { if j == i || OUT[j].on == 0.0 { continue; } let q = &OUT[j]; let (dx, dz) = (q.x - o.x, q.z - o.z); if dx * dx + dz * dz > 700.0 { continue; } let f = dx * sy + dz * cy; let s = dx * cy - dz * sy; let same = sin(q.yaw) * sy + cos(q.yaw) * cy; let ql = [2.1, 1.35, 4.0, 1.85][(q.kind as usize).min(3)]; let gap = f - hl - ql; if f > 0.0 && gap < 2.0 + o.v * 1.1 && (if s < 0.0 { -s } else { s }) < 1.7 && same > -0.3 && (patient || same > 0.7) { want = want.min(((gap - 1.6) * 1.2).max(0.0)); if gap < 2.4 { block = true; } } }
        let mut ped = false;
        for k in 0..np as usize { let (dx, dz) = (peds[k * 2] - o.x, peds[k * 2 + 1] - o.z); if dx * dx + dz * dz > 500.0 { continue; } let f = dx * sy + dz * cy; let s = dx * cy - dz * sy; let gap = f - hl; if f > 0.0 && gap < 2.0 + o.v * 1.0 && (if s < 0.0 { -s } else { s }) < 1.55 { want = want.min(((gap - 1.4) * 1.3).max(0.0)); if gap < 2.6 { ped = true; } } }
        if c.way == Way::Grid && signal(c.b) { let ns = (c.a % 5) == (c.b % 5); if !green(c.b, ns) && rest < 9.0 && rest > 0.3 { want = want.min(((rest - 1.2) * 1.0).max(0.0)); } }
        let out = &mut OUT[i]; out.brake = if want < o.v - 0.6 { 1.0 } else { 0.0 }; let acc = if want > o.v { 3.2 } else { -9.5 }; let nv = o.v + acc * dt; out.v = if (acc > 0.0 && nv > want) || (acc < 0.0 && nv < want) { want } else { nv };
        if out.v < 0.4 && (block || ped) { c.wait += dt; } else if out.v > 2.0 { c.wait = 0.0; } out.honk = if ped && c.wait > 1.6 && c.wait < 1.6 + dt * 1.5 { 1.0 } else { 0.0 };
        c.s += out.v * dt;
        if c.s >= c.len { let over = c.s - c.len; if c.way == Way::Turn { let (a, b) = (c.b, c.c); start(c, a, b, over); } else { let (p0, d0) = exit(c.a, c.b); let (p2, d2) = entry(c.b, c.c); let cr = d0[0] * d2[1] - d0[1] * d2[0]; let p1 = if (if cr < 0.0 { -cr } else { cr }) < 0.2 { [(p0[0] + p2[0]) * 0.5, (p0[1] + p2[1]) * 0.5] } else { let t = ((p2[0] - p0[0]) * d2[1] - (p2[1] - p0[1]) * d2[0]) / cr; [p0[0] + d0[0] * t, p0[1] + d0[1] * t] }; c.p = [p0, p1, p2]; c.len = (dist(p0, p1) + dist(p1, p2)).max(1.0) * 0.86; c.s = over; c.way = Way::Turn; } }
        let y0 = out.yaw; place(c, out); let mut dy = out.yaw - y0; if dy > 3.1416 { dy -= 6.2832 } if dy < -3.1416 { dy += 6.2832 } out.steer = out.steer * 0.8 + 0.2 * (dy / dt.max(0.001)); let _ = c.y1;
    }
}
