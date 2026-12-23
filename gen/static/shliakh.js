/* About page, «Де ми працюємо»: two drawn stories (Lviv: workshop, van, fitting; online: computer, box, the same kitchen). */
{
const W = 480, H = 270, G = 232, T = 12;              // stage size, ground line, length in seconds
const INK = '#6F5A44', CREAM = '#F6EFE6', SAND = '#DDD0B6', WOOD = '#CDB391', DARK = '#2B241D';
let c;                                                // the context being drawn on
const clamp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const S = (t, a, b) => { const u = clamp(t, a, b); return u * u * (3 - 2 * u); };
const mix = (a, b, u) => a + (b - a) * u;

function path(pts, close) { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); if (close) c.closePath(); }
function ink(w = 2.2, col = INK) { c.lineWidth = w; c.strokeStyle = col; c.stroke(); }
function fill(col) { c.fillStyle = col; c.fill(); }
function box(x, y, w, h, r = 2, f = '#fff', lw = 2.2) { c.beginPath(); c.roundRect(x, y, w, h, r); if (f) fill(f); if (lw) ink(lw); }
function seg(x1, y1, x2, y2, w = 2.2, col = INK) { path([[x1, y1], [x2, y2]]); ink(w, col); }
function disc(x, y, r, f = '#fff', lw = 2.2) { c.beginPath(); c.arc(x, y, r, 0, 7); if (f) fill(f); if (lw) ink(lw); }
function fade(a, fn) { if (a <= 0) return; c.save(); c.globalAlpha *= a; fn(); c.restore(); }

// ---- people: outlined limbs, two-bone arms and legs ----
function joint(a, b, l, bend) {
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || .01, m = Math.min(d, 2 * l - .05);
  if (d > m) { b = [a[0] + dx * m / d, a[1] + dy * m / d]; dx = b[0] - a[0]; dy = b[1] - a[1]; d = m; }
  const h = Math.sqrt(l * l - d * d / 4) * bend;
  return [a, [a[0] + dx / 2 - dy / d * h, a[1] + dy / 2 + dx / d * h], b];
}
function limb(pts, w, col) { path(pts); ink(w + 4); path(pts); ink(w, col); }
function person(x, o) {
  const dir = o.dir || 1, g = o.ground || G, p = o.walk, bob = p == null ? 0 : Math.abs(Math.sin(p)) * 1.6;
  const hip = o.hip || [x, g - 38 - bob], sh = [hip[0] + dir * (o.lean || 2), hip[1] - 25], head = [sh[0] + dir * 2, sh[1] - 17];
  const foot = q => p == null ? null : [x + dir * 13 * Math.cos(q), g - 3 - Math.max(0, -Math.sin(q)) * 7];
  const f1 = o.foot1 || foot(p) || [x + 6, g - 3], f2 = o.foot2 || foot(p + Math.PI) || [x - 6, g - 3];
  const arm = (h, b) => limb(joint([sh[0], sh[1] + 2], h, 16, b), 5, o.shirt || CREAM);
  const leg = f => { limb(o.knee ? [hip, [f[0] - 2, o.knee], f] : joint(hip, f, 19, -dir), 6, o.legs || WOOD); path([f, [f[0] + dir * 6, f[1]]]); ink(5); };
  const h1 = o.hand1 || [x + dir * 9, hip[1] + 6], h2 = o.hand2 || [x - dir * 5, hip[1] + 7];
  arm(h2, dir); leg(f2); leg(f1);
  limb([sh, hip], 13, o.shirt || CREAM);
  disc(head[0], head[1], 9, '#fff');
  c.beginPath();                                       // cap, short hair or long hair
  if (o.hair === 'cap') { c.arc(head[0], head[1], 9.5, Math.PI, 0); c.closePath(); fill(INK); seg(head[0] + dir * 6, head[1] - .5, head[0] + dir * 14, head[1] - .5, 3); }
  else if (o.hair === 'long') { c.arc(head[0], head[1], 10, Math.PI * .95, Math.PI * 1.9); c.quadraticCurveTo(head[0] - dir, head[1] - 4, head[0] - dir * 6, head[1] + 13); c.lineTo(head[0] - dir * 12, head[1] + 11); c.closePath(); fill(INK); }
  else { c.arc(head[0], head[1], 9.5, Math.PI * (dir > 0 ? .85 : 1.2), Math.PI * (dir > 0 ? 1.8 : 2.15)); c.closePath(); fill(INK); }
  arm(h1, dir);
}
// two workers carrying something between them, moving right
function pair(x, half, y, walk, load) {
  person(x + half, { walk, hair: 'cap', hand1: [x + half - 9, y], hand2: [x + half - 9, y - 3], shirt: '#fff' });
  load();
  person(x - half, { walk: walk == null ? null : walk + 1.4, hair: 'cap', hand1: [x - half + 9, y], hand2: [x - half + 9, y - 3] });
}

// ---- furniture ----
function unit(k, w, h) {                               // k: kind; origin at the top left
  box(0, 0, w, h, 1.5, k === 'tall' || k === 'up' ? WOOD : '#fff');
  if (k === 'door') { seg(w / 2, 0, w / 2, h, 1.6); seg(w / 2 - 5, 9, w / 2 - 5, 17); seg(w / 2 + 5, 9, w / 2 + 5, 17); }
  if (k === 'draw') { seg(0, h / 3, w, h / 3, 1.6); seg(0, h * 2 / 3, w, h * 2 / 3, 1.6); for (let i = 0; i < 3; i++) seg(w / 2 - 6, h * (i + .5) / 3, w / 2 + 6, h * (i + .5) / 3); }
  if (k === 'oven') { box(6, 12, w - 12, h - 19, 2, SAND, 1.8); seg(8, 6, w - 8, 6); }
  if (k === 'up') { seg(w / 2, 0, w / 2, h, 1.6); }
  if (k === 'tall') { seg(0, h * .55, w, h * .55, 1.6); box(7, 14, w - 14, 28, 2, CREAM, 1.8); seg(w - 8, h * .62, w - 8, h * .75); }
}
const TOP = 44;                                        // kitchen parts: kind, x, y above the floor, w, h
const PARTS = [['door', 0, TOP, 52, TOP], ['draw', 52, TOP, 52, TOP], ['oven', 104, TOP, 52, TOP], ['door', 156, TOP, 52, TOP], ['tall', 208, 128, 50, 128], ['up', 0, 128, 52, 36], ['up', 52, 128, 52, 36], ['up', 156, 128, 52, 36]];
function top_(u) {                                     // worktop, tap, hob, hood
  fade(u, () => { box(-3, -TOP - 6, 211, 6, 1.5, INK, 1.5); c.beginPath(); c.moveTo(26, -TOP - 6); c.lineTo(26, -TOP - 20); c.arc(32, -TOP - 20, 6, Math.PI, 0); ink(2.4); seg(114, -TOP - 8, 146, -TOP - 8, 3);
    path([[112, -92], [148, -92], [140, -106], [140, -128], [120, -128], [120, -106]], true); fill('#fff'); ink(); });
}
function kitchen(x, y, state) {                        // state(i) -> null | {dx,dy,a,r,s}
  c.save(); c.translate(x, y);
  PARTS.forEach((p, i) => { const s = state(i); if (!s) return; fade(s.a, () => { c.translate(p[1] + p[3] / 2 + s.dx, -p[2] + p[4] / 2 + s.dy); c.rotate(s.r || 0); c.scale(s.s || 1, s.s || 1); c.translate(-p[3] / 2, -p[4] / 2); unit(p[0], p[3], p[4]); }); });
  c.restore();
}
const still = { dx: 0, dy: 0, a: 1 };

// ---- places ----
function ground(a, b) { seg(a, G, b, G); }
function tree(x, s) { seg(x, G, x, G - 30 * s); disc(x, G - 44 * s, 18 * s, CREAM); }
function room(light) {
  path([[1262, 74], [1490, 12], [1718, 74]]); ink(3);
  path([[1290, 67], [1290, 132]]); ink(3); path([[1690, 67], [1690, G]]); ink(3); ground(1240, 1760);
  seg(1290, 74, 1690, 74, 1.6, SAND);
  seg(1345, 74, 1345, 96); path([[1333, 108], [1338, 96], [1352, 96], [1357, 108]], true); fill(light > 0 ? WOOD : '#fff'); ink();
  fade(light, () => { for (const [a, b] of [[-14, 8], [0, 12], [14, 8]]) seg(1345 + a, 114, 1345 + a * 1.5, 114 + b, 2.2, WOOD); });
}
function van(x, turn, bounce) {
  c.save(); c.translate(x, bounce);
  path([[0, G - 14], [0, G - 84], [6, G - 90], [104, G - 90], [132, G - 56], [152, G - 48], [156, G - 40], [156, G - 14]], true); fill('#fff'); ink(2.6);
  path([[104, G - 82], [104, G - 54], [126, G - 54]], true); fill(CREAM); ink(2); seg(94, G - 88, 94, G - 16, 1.6); seg(82, G - 48, 89, G - 48, 2.6);
  c.fillStyle = INK; c.font = '800 12px Manrope,system-ui,sans-serif'; c.textAlign = 'center'; c.fillText('Fabriture', 45, G - 50);
  c.restore();
  for (const w of [30, 126]) { c.save(); c.translate(x + w, G - 13); disc(0, 0, 13, INK, 0); disc(0, 0, 6, '#fff', 0); c.rotate(turn); seg(-5, 0, 5, 0, 1.6); seg(0, -5, 0, 5, 1.6); c.restore(); }
}
function workshop(t) {
  const busy = t > 2.3 && t < 3.4;
  path([[130, G], [130, 104], [215, 62], [300, 104], [300, G]], true); fill('#fff'); ink(2.8);
  box(174, 128, 82, G - 128, 1, SAND, 2.2);
  c.save(); c.translate(215, 98); c.rotate(busy ? t * 14 : .2); c.beginPath(); for (let i = 0; i < 20; i++) { const a = i * Math.PI / 10, r = i % 2 ? 10 : 14; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } c.closePath(); fill(WOOD); ink(2); disc(0, 0, 2.5, '#fff', 1.6); c.restore();
  if (busy) for (let i = 0; i < 6; i++) { const u = ((t * 1.4 + i / 6) % 1); fade(1 - u, () => disc(256 + u * 34, G - 14 - u * 34 - (i % 3) * 9, 2 + u * 3, WOOD, 0)); }
}

// ---- story 1: workshop, van, fitting ----
function lviv(t) {
  const drive = S(t, 4.9, 7.1), carry = clamp(t, 7.1, 9), cam = 1075 * drive + 175 * S(t, 7.4, 9);
  c.translate(-cam, 0);
  ground(-60, 1300); tree(60, .9); tree(620, 1.1); tree(760, .8); tree(930, 1.2);
  workshop(t);
  room(S(t, 11, 11.5));
  van(mix(352, 1100, drive), drive * 58, drive > 0 && drive < 1 ? Math.sin(t * 22) * .8 : 0);
  if (t < 2.5) { const u = clamp(t, 0, 2.4), x = mix(-70, 215, u); fade(1 - clamp(t, 2.1, 2.4), () => pair(x, 52, G - 46, t * 8, () => { for (let i = 0; i < 3; i++) box(x - 62, G - 50 - i * 5, 124, 5, 1, i % 2 ? CREAM : WOOD, 1.8); })); }
  const cab = x => () => { c.save(); c.translate(x - 26, G - 66); unit('door', 52, TOP); c.restore(); };
  if (t > 3.3 && t < 5) { const x = mix(215, 352, clamp(t, 3.4, 4.8)); fade(Math.min(clamp(t, 3.3, 3.6), 1 - clamp(t, 4.6, 4.85)), () => pair(x, 42, G - 30, t * 8, cab(x))); }
  if (t > 7.1) {
    if (t < 9) { const x = mix(1120, 1406, carry); fade(clamp(t, 7.1, 7.35), () => pair(x, 42, G - 30, t * 8.5, cab(x))); }
    else {
      kitchen(1380, G, i => { const a = i ? 9.1 + i * .22 : 0, u = S(t, a, a + .35); return u ? { dx: 0, dy: i ? -22 * (1 - u) : -22 * (1 - S(t, 9, 9.25)), a: u } : null; });
      c.save(); c.translate(1380, G); top_(S(t, 10.9, 11.2)); c.restore();
      const go = S(t, 9.1, 10), done = S(t, 11.1, 11.5), work = t < 11 ? Math.sin(t * 16) * 1.5 : 0;
      person(mix(1364, 1336, S(t, 9, 9.4)), { hair: 'cap', hand1: [mix(1372 + work, 1348, done), mix(G - 82, G - 34, done)], lean: mix(5, 1, done) });
      const x2 = mix(1448, 1664, go); person(x2, { hair: 'cap', shirt: '#fff', dir: go < 1 ? 1 : -1, walk: go < 1 ? t * 9 : null, hand1: go < 1 ? null : [mix(x2 - 18 + work, x2 - 27, done), mix(G - 70, G - 82, done)] });
    }
  }
}

// ---- story 2: computer, box, the same kitchen ----
function parcel(x, y, open, r) {
  c.save(); c.translate(x, y); c.rotate(r || 0); box(-33, -34, 66, 34, 1.5, WOOD, 2.4); box(-6, -34, 12, 13, 0, CREAM, 1.6);
  for (const s of [-1, 1]) { c.save(); c.translate(s * 33, -34); c.rotate(s * open * 2.2); seg(0, 0, -s * 33, 0, 3.4); c.restore(); }
  c.restore();
}
function online(t) {
  const fly = S(t, 5.5, 7.7), cam = 1250 * fly;
  c.translate(-cam, 0);
  ground(-60, 450);
  // the world between the desk and the client
  c.save(); c.beginPath(); c.arc(820, 420, 250, Math.PI * 1.02, Math.PI * 1.98); fill(CREAM); ink(2.2, SAND);
  for (const k of [.35, .75]) { c.beginPath(); c.ellipse(820, 420, 250 * k, 250, 0, Math.PI, 0); ink(1.6, SAND); } c.beginPath(); c.ellipse(820, 330, 233, 40, 0, Math.PI, 0); ink(1.6, SAND); c.restore();
  for (const [x, y] of [[690, 212], [800, 178], [935, 206]]) { c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x - 16, y - 20, x - 9, y - 32, x, y - 32); c.bezierCurveTo(x + 9, y - 32, x + 16, y - 20, x, y); fill('#fff'); ink(); disc(x, y - 21, 3.5, INK, 0); }
  // desk
  box(150, 72, 146, 92, 5, '#fff', 2.6); seg(223, 164, 223, 180, 5); seg(204, 180, 242, 180, 3.4);
  box(118, 180, 196, 7, 2, WOOD); seg(130, 187, 130, G); seg(302, 187, 302, G);
  seg(48, 150, 52, 194, 4); seg(50, 194, 90, 194, 5); seg(70, 194, 70, 222, 3); seg(54, G - 3, 86, G - 3, 3); seg(70, 222, 54, G - 3, 3); seg(70, 222, 86, G - 3, 3);
  const jig = t < 5.2 ? Math.sin(t * 9) * 2.5 : 0;
  person(76, { hip: [74, 188], foot1: [106, G - 4], foot2: [98, G - 4], knee: 190, lean: 6, hand1: [133 + jig, 177], hand2: [122 - jig * .5, 177], shirt: CREAM });
  box(116, 177, 28, 3, 1, '#fff', 1.6);
  // the kitchen appears on the screen, then its parts go into the box
  const k = .47, sx = 163, sy = 152;
  c.save(); c.translate(sx, sy); c.scale(k, k);
  const out = i => S(t, 3.3 + i * .18, 4.0 + i * .18);
  kitchen(0, 0, i => { const u = S(t, .4 + i * .28, .75 + i * .28); return u ? { dx: 0, dy: 0, a: u * (out(i) > 0 ? .28 : 1) } : null; });
  top_(S(t, 2.6, 2.9) * (1 - .72 * S(t, 3.2, 3.6)));
  c.restore();
  const bx = 392;
  PARTS.forEach((p, i) => { const u = out(i); if (u <= 0 || u >= 1) return; const x = mix(sx + (p[1] + p[3] / 2) * k, bx, u), y = mix(sy + (-p[2] + p[4] / 2) * k, G - 26, u) - Math.sin(u * Math.PI) * 70;
    fade(1 - clamp(u, .9, 1), () => { c.translate(x, y); c.rotate(u * 1.57); const w = mix(p[3] * k, 9, u), h = mix(p[4] * k, 44, u); box(-w / 2, -h / 2, w, h, 1.5, p[0] === 'up' || p[0] === 'tall' ? WOOD : '#fff'); }); });
  // the box on its way
  const at = u => [mix(bx, 1338, u), G - Math.sin(u * Math.PI) * 150];
  room(S(t, 11, 11.5));
  if (fly > 0) { c.setLineDash([.1, 9]); c.beginPath(); for (let u = 0; u <= fly; u += .01) { const q = at(u); c.lineTo(q[0], q[1] - 17); } fade(1 - S(t, 7.8, 8.4), () => ink(3)); c.setLineDash([]); }
  const open = t < 5 ? 1 - S(t, 4.95, 5.35) : S(t, 7.9, 8.3), q = at(fly), land = 1 - S(t, 11, 11.5);
  if (t > 7.6) {
    kitchen(1380, G, i => { const a = 8.3 + i * .3, u = S(t, a, a + .6), p = PARTS[i]; if (!u) return null; return { dx: (1338 - 1380 - p[1] - p[3] / 2) * (1 - u), dy: (p[2] - p[4] / 2 - 30) * (1 - u) - Math.sin(u * Math.PI) * 34, a: clamp(u, 0, .15), r: (1 - u) * -1.2, s: mix(.45, 1, u) }; });
    c.save(); c.translate(1380, G); top_(S(t, 10.9, 11.2)); c.restore();
  }
  fade(land, () => parcel(q[0], q[1], open, Math.sin(fly * Math.PI * 2) * .12));
  const joy = S(t, 11, 11.4); person(1664, { dir: -1, hair: 'long', shirt: '#fff', legs: INK, hand1: [mix(1655, 1637, joy), mix(G - 32, G - 84, joy)], hand2: [mix(1669, 1684, joy), mix(G - 32, G - 86, joy)] });
}

// ---- player ----
const stages = [['lviv', lviv], ['online', online]].map(([id, story]) => ({ el: document.getElementById(id), story, from: null, t: 0 }));
function paint(s) {
  const el = s.el, w = el.clientWidth, d = Math.min(3, devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(w * H / W * d);
  if (el.width !== pw || el.height !== ph) { el.width = pw; el.height = ph; }
  c = el.getContext('2d'); c.setTransform(pw / W, 0, 0, pw / W, 0, 0); c.clearRect(0, 0, W, H); c.lineCap = c.lineJoin = 'round'; c.save(); s.story(s.t); c.restore();
}
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let running = false;
function tick(now) {
  let more = false;
  for (const s of stages) { if (s.from == null) continue; s.t = Math.min(T, (now - s.from) / 1000); paint(s); if (s.t < T) more = true; else s.from = null; }
  running = more; if (more) requestAnimationFrame(tick);
}
function play(s) { if (calm) { s.t = T; paint(s); return; } s.from = performance.now(); if (!running) { running = true; requestAnimationFrame(tick); } }
stages.forEach(s => s.el.addEventListener('click', () => play(s)));   // a tap plays it again
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); play(stages.find(s => s.el === e.target)); } }), { threshold: .4 });
stages.forEach(s => { s.t = calm ? T : 0; paint(s); seen.observe(s.el); });
const fit = new ResizeObserver(() => stages.forEach(paint)); stages.forEach(s => fit.observe(s.el));
}
