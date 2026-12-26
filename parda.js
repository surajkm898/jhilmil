// परदा: खेल हमेशा लेटा हुआ (लैंडस्केप) और पूरी स्क्रीन पर
'use strict';
const VP = { rot: 0, w: innerWidth, h: innerHeight, touch: matchMedia('(pointer:coarse)').matches || /[?&]touch/.test(location.search) };
const VW = () => VP.w, VH = () => VP.h, PX = e => VP.rot ? e.clientY : e.clientX, PY = e => VP.rot ? innerWidth - e.clientX : e.clientY;
function parda() {
  const r = document.documentElement, a = document.activeElement, typing = a && /INPUT|TEXTAREA/.test(a.tagName);
  if (!(typing && VP.touch)) { VP.rot = VP.touch && innerHeight > innerWidth ? 1 : 0; VP.w = VP.rot ? innerHeight : innerWidth; VP.h = VP.rot ? innerWidth : innerHeight; }
  r.classList.toggle('rot', !!VP.rot); r.classList.toggle('short', VP.h < 480); r.classList.toggle('slim', VP.w < 640); const s = r.style; s.setProperty('--w', VP.w / 100 + 'px'); s.setProperty('--h', VP.h / 100 + 'px'); s.setProperty('--W', VP.w + 'px'); s.setProperty('--H', VP.h + 'px');
  const E = n => `env(safe-area-inset-${n})`; s.setProperty('--sl', E(VP.rot ? 'top' : 'left')); s.setProperty('--sr', E(VP.rot ? 'bottom' : 'right')); s.setProperty('--st', E(VP.rot ? 'right' : 'top')); s.setProperty('--sb', E(VP.rot ? 'left' : 'bottom')); }
parda(); let rsT; addEventListener('resize', () => { clearTimeout(rsT); rsT = setTimeout(parda, 140); }); addEventListener('orientationchange', () => setTimeout(parda, 250)); document.addEventListener('focusout', () => setTimeout(parda, 300));
const isFull = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
async function poori(on = true) { try { if (on && !isFull()) { const e = document.documentElement, f = e.requestFullscreen || e.webkitRequestFullscreen; if (f) await f.call(e, { navigationUI: 'hide' }); } else if (!on && isFull()) await (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch { } if (on && isFull() && !VP.touch) try { navigator.keyboard && await navigator.keyboard.lock(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyR', 'KeyQ', 'Tab']); } catch { } if (on && VP.touch) try { await screen.orientation.lock('landscape'); } catch { } try { if (on && navigator.wakeLock && !VP.wl) { VP.wl = await navigator.wakeLock.request('screen'); VP.wl.addEventListener('release', () => VP.wl = null); } } catch { } parda(); }
// पहली छुअन पर अपने आप पूरी स्क्रीन (ब्राउज़र बिना छुए इजाज़त नहीं देते)
let fsOff = 0; try { fsOff = +localStorage.getItem('jhilmil.fsoff') || 0; } catch { }
addEventListener('click', () => { if (!VP.once && !fsOff && !/[?&]test/.test(location.search)) { VP.once = 1; poori(); } }, true);
const fsSet = on => { fsOff = on ? 0 : 1; VP.once = 1; try { localStorage.setItem('jhilmil.fsoff', fsOff); } catch { } return poori(on); };
// अपनी होस्टिंग पर: होम स्क्रीन पर जोड़ने लायक़
if (!window.claude && /^https?:$/.test(location.protocol) && !/[?&]test/.test(location.search)) { const l = document.createElement('link'); l.rel = 'manifest'; l.href = 'manifest.webmanifest'; document.head.append(l); if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => { }); }
