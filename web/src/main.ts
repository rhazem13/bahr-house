import './style.css'
import { Engine, clamp, mix, smooth, H0, H1, sunAt, COL, type V3, type View } from './engine'
import { T, type Lang } from './text'
import { planSVG } from './plan'
import { Sea } from './sound'
const $ = <E extends Element = HTMLElement>(s: string) => document.querySelector(s) as unknown as E
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, small = () => innerWidth <= 820
type Group = 'floor' | 'sofa' | 'wall' | 'kit'
const VIEWS: Record<string, View & { yaw: number; pitch: number; py?: number; mats: [Group, V3][]; go: [string, V3][] }> = {
  living: { id: 'living', C: [.1, -2.65, 1.48], box: [-4.7, -4.4, 0, 4.7, 5.2, 3.3], yaw: 0, pitch: -4, mats: [['floor', [-.75, 2.75, 0]], ['sofa', [2.25, .95, .52]], ['wall', [4.19, -1.5, 1.7]]], go: [['terrace', [.0, 6.2, 0]], ['kitchen', [4.4, 1.95, 1.35]]] },
  kitchen: { id: 'kitchen', C: [5.3, -.25, 1.5], box: [4.1, -4.4, 0, 10.2, 5.2, 3.3], yaw: 38, pitch: -6, mats: [['floor', [8.7, .55, 0]], ['kit', [7.25, -.96, .6]], ['wall', [4.56, -1.5, 1.7]]], go: [['bedroom', [10.2, 1.6, 0]], ['living', [4.0, 1.4, 0]]] },
  bedroom: { id: 'bedroom', C: [10.85, -2.75, 1.5], box: [9.6, -4.4, 0, 15, 5.2, 3.3], yaw: 40, pitch: -6, py: 58, mats: [['floor', [11.9, 1.9, 0]], ['sofa', [14.44, -1.2, .95]]], go: [['terrace', [12.3, 5.2, 0]], ['kitchen', [9.9, 1.6, 0]]] },
  terrace: { id: 'terrace', C: [.15, 6.3, 1.55], box: [-8, 2.2, -.4, 11.2, 12.8, 3.2], yaw: -24, pitch: -5, py: -30, mats: [['floor', [1.4, 7.6, -.02]]], go: [['living', [-.55, 3.4, 0]], ['kitchen', [6.6, 5.4, 0]], ['bedroom', [11.6, 5.3, 0]]] },
}
const PATHS: Record<string, V3[]> = {
  'living>terrace': [[-.62, -1.1, 1.5], [-.64, 1.3, 1.52], [-.3, 3.7, 1.52]], 'living>kitchen': [[1.9, -2.0, 1.5], [3.72, -.9, 1.52], [4.3, .95, 1.52], [4.95, .65, 1.5]],
  'kitchen>bedroom': [[6.0, .5, 1.52], [8.8, .75, 1.52], [9.92, 1.55, 1.52], [10.8, .4, 1.52]], 'kitchen>terrace': [[4.75, .8, 1.52], [4.05, 2.2, 1.52], [2.75, 3.6, 1.52], [2.3, 5.3, 1.54]], 'bedroom>terrace': [[11.3, .3, 1.52], [12.15, 3.2, 1.54], [11.4, 5.35, 1.55], [6.5, 5.55, 1.55]],
}
const via = (a: string, b: string) => PATHS[a + '>' + b] || PATHS[b + '>' + a]?.slice().reverse()
const HOP: Record<string, string[]> = { 'living>bedroom': ['kitchen', 'bedroom'], 'bedroom>living': ['kitchen', 'living'] }

let lang: Lang = new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'ar'
const t = (k: string): string => (T[lang] as any)[k]
const canvas = $<HTMLCanvasElement>('#c'); let E: Engine
try { E = new Engine(canvas, VIEWS, new URL('a/', document.baseURI).href) } catch (e) { $('#nogl').textContent = t('nogl'); $('#nogl').hidden = false; $('#sun').remove(); throw e }
const S = { hourTo: 16.9, yawTo: 0, pitchTo: -4, vy: 0, vp: 0, drag: false, walking: false, fovTo: 80, intro: true, touched: false }
const pose = (v: string) => ({ yaw: small() ? VIEWS[v].py ?? VIEWS[v].yaw : VIEWS[v].yaw, pitch: VIEWS[v].pitch })
E.eye = [...VIEWS.living.C]; E.yaw = S.yawTo = 0; E.pitch = S.pitchTo = -4; E.fov = 80; E.hour = S.hourTo = calm ? 16.9 : 15.2

// ------------------------------------------------------------ words
const ar = (s: string) => lang === 'ar' ? s.replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[+d]) : s
const solarToClock = (h: number) => h + .35
function clock(h: number) { h = Math.round(solarToClock(h) * 12) / 12; const m = Math.round((h % 1) * 60), H = Math.floor(h), p = H < 12 ? t('am') : t('pm'); return ar(`${(H + 11) % 12 + 1}:${String(m).padStart(2, '0')}`) + ' ' + p }
function words() {
  document.documentElement.lang = lang; document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr'; document.title = t('name')
  document.querySelectorAll<HTMLElement>('[data-t]').forEach(e => e.textContent = t(e.dataset.t!)); $('#lang').textContent = lang === 'ar' ? 'English' : 'العربية'; $('#lang').setAttribute('lang', lang === 'ar' ? 'en' : 'ar'); $('#snd').textContent = t(sea.on ? 'soundOn' : 'soundOff')
  $('#rooms').setAttribute('aria-label', t('rooms')); $('#time').setAttribute('aria-label', t('time')); canvas.setAttribute('aria-label', t('canvas')); $('#rooms').replaceChildren(...Object.keys(VIEWS).map(v => { const b = document.createElement('button'); b.textContent = t(v); b.dataset.v = v; b.onclick = () => go(v); return b })); mark(); spots(); notes(); if (!$('#sheet').hasAttribute('hidden')) sheet()
}
const mark = () => document.querySelectorAll<HTMLElement>('#rooms button').forEach(b => { if (b.dataset.v === E.A || b.dataset.v === E.B) b.classList.remove('soon'); b.setAttribute('aria-current', String(b.dataset.v === (E.B || E.A))) })

// ------------------------------------------------------------ things to touch
let live: { el: HTMLElement; P: V3; go: boolean }[] = []
function spots() {
  const v = VIEWS[E.A]; live = []; $('#spots').replaceChildren(...[...v.go.map(([to, P]) => { const b = document.createElement('button'); b.className = 'spot go'; b.innerHTML = '<i></i>'; b.append(t(to)); b.setAttribute('aria-label', t('goto') + ' ' + t(to)); b.onclick = () => go(to); live.push({ el: b, P, go: true }); return b }),
  ...v.mats.map(([g, P]) => { const b = document.createElement('button'); b.className = 'spot mat'; b.innerHTML = '<i></i>'; b.setAttribute('aria-label', t('change') + ' ' + t(g)); b.onclick = () => { const q = E.project(P); if (q) choose(g, P, q[0], q[1]) }; live.push({ el: b, P, go: false }); return b })])
}
function place() {
  const show = !S.walking && !S.intro
  for (const s of live) { const p = E.project(s.P), W = innerWidth, H = innerHeight, ok = show && p && p[0] > 24 && p[0] < W - 24 && p[1] > 70 && p[1] < H - (small() ? 190 : 130); s.el.style.visibility = ok ? 'visible' : 'hidden'; if (ok) { const o = s.go ? 13 : 22; s.el.style.transform = `translate(${lang === 'ar' && s.go ? `calc(${p![0] + 13}px - 100%)` : p![0] - o + 'px'},${p![1] - 22}px)` } }
}
const TEX = { floor: ['a/sw_travertine.webp', 'a/sw_oak.webp', 'a/sw_cement.webp'], sofa: ['a/sw_s0.webp', 'a/sw_s1.webp', 'a/sw_s2.webp'], wall: ['a/sw_w0.webp', 'a/sw_w1.webp', 'a/sw_w2.webp'], kit: ['a/sw_k0.webp', 'a/sw_k1.webp', 'a/sw_k2.webp'] }
let at: { g: Group; P: V3 } | null = null, opener: HTMLElement | null = null
function choose(g: Group, P: V3, x: number, y: number) {
  stopShow(); at = { g, P }; opener = document.activeElement as HTMLElement; $('#pickT').textContent = t(g); const cur = E.surf[g].to
  $('#pickS').replaceChildren(...[0, 1, 2].map(i => { const b = document.createElement('button'), s = document.createElement('span'); s.style.backgroundImage = `url(${TEX[g][i]})`; b.append(s, t(g + i)); b.setAttribute('aria-pressed', String(i === cur)); b.onclick = () => { paint(g, i, at!.P); $('#pickS').querySelectorAll('button').forEach((q, j) => q.setAttribute('aria-pressed', String(j === i))) }; return b }))
  const p = $('#pick'); p.hidden = false; const w = 326, h = p.offsetHeight; p.style.transform = `translate(${clamp(x - w / 2, 14, innerWidth - w - 14)}px,${y - h - 34 > 60 ? y - h - 34 : Math.min(innerHeight - h - 14, y + 34)}px)`; p.setAttribute('aria-label', t(g)); ($('#pickS [aria-pressed=true]') as HTMLElement).focus({ preventScroll: true })
}
const unpick = () => { if ($('#pick').hidden) return; $('#pick').hidden = true; at = null; if (opener?.isConnected && opener !== document.body) opener.focus({ preventScroll: true }) }
const spread: Partial<Record<Group, number>> = {}
async function paint(g: Group, i: number, P: V3) { await Promise.all([E.load(E.A).vars, E.rich, g === 'floor' ? E.loadFloors() : null]); const s = E.surf[g]; if (s.to === i) return; if (s.r > 1.5) s.from = s.to; s.to = i; s.P = [...P]; s.r = 0; if (calm) { s.from = i; s.r = 99 } else spread[g] = performance.now() }

// ------------------------------------------------------------ walking
const house = (n: ReturnType<Engine['load']>) => Promise.all([n.ready, E.load(E.A).rest(), E.loadHouse()])
let trip: { pts: V3[]; len: number[]; L: number; t0: number; T: number; y0: number; y1: number; p0: number; p1: number; dir: number[]; done: () => void } | null = null
function spline(P: V3[]): V3[] { const q = [P[0], ...P, P[P.length - 1]], o: V3[] = []; for (let i = 1; i < q.length - 2; i++) for (let k = 0; k < 24; k++) { const u = k / 24; o.push([0, 1, 2].map(j => .5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * u + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * u * u + (3 * q[i][j] - q[i - 1][j] - 3 * q[i + 1][j] + q[i + 2][j]) * u ** 3)) as V3) } o.push(P[P.length - 1]); return o }
/** the angle b, written so that it is the closest turn from a */
const near = (a: number, b: number) => b + Math.round((a - b) / 360) * 360
async function go(to: string) {
  if (S.walking || to === E.A || S.intro) return; stopShow(); unpick(); S.walking = true; document.querySelector(`#rooms [data-v=${to}]`)?.classList.add('soon'); const legs = HOP[E.A + '>' + to] || [to]
  try { if (!await Promise.race([E.walkable.then(() => true), new Promise<boolean>(k => setTimeout(k, 450, false))])) await fade(to); else for (let i = 0; i < legs.length; i++) { const v = legs[i], n = E.load(v); await house(n); await E.walkable; if (Object.values(E.surf).some(s => s.to)) await n.vars; await leg(v, i < legs.length - 1 ? VIEWS[legs[i + 1]].C : null) } } catch { /* a room that would not load: stay here, still free to move */ document.querySelectorAll('#rooms .soon').forEach(b => b.classList.remove('soon')) }
  S.walking = false; spots(); mark(); E.sharpen(E.A); const nx = VIEWS[E.A].go[0][0]; E.load(nx)
}
/** the walking picture is still being built by the graphics driver (first visit only): go there through a short fade, never a wait */
async function fade(to: string) {
  const n = E.load(to); await house(n); if (Object.values(E.surf).some(s => s.to)) await n.vars; const veil = (o: number) => canvas.animate([{ opacity: 1 - o }, { opacity: o }], { duration: 320, fill: 'forwards', easing: 'ease' }).finished
  await veil(0); const q = pose(to); E.A = to; E.B = null; E.mv = 0; E.eye = [...VIEWS[to].C]; S.yawTo = E.yaw = ((q.yaw + 540) % 360) - 180; S.pitchTo = E.pitch = q.pitch; S.vy = S.vp = 0; mark(); await new Promise(k => requestAnimationFrame(() => requestAnimationFrame(k))); await veil(1); canvas.getAnimations().forEach(a => a.cancel())
}
function leg(to: string, onward: V3 | null) {
  return new Promise<void>(done => {
    const p = pose(to), pts = spline([[...E.eye] as V3, ...via(E.A, to), VIEWS[to].C]), len = [0]; for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(...pts[i].map((x, j) => x - pts[i - 1][j])))
    E.B = to; E.mv = 0; mark(); const L = len[len.length - 1], y1 = onward ? Math.atan2(onward[0] - VIEWS[to].C[0], onward[1] - VIEWS[to].C[1]) * 180 / Math.PI : p.yaw
    trip = { pts, len, L, t0: performance.now(), T: calm ? 1 : clamp(900 + L * 250 + Math.abs(near(E.yaw, y1) - E.yaw) * 6, 1800, 4200), y0: E.yaw, y1, p0: E.pitch, p1: p.pitch, dir: [], done }
  })
}
function walk(now: number) {
  if (!trip) return; const q = trip, u = clamp((now - q.t0) / q.T), e = u * u * u * (u * (6 * u - 15) + 10), s = e * q.L; let i = 1; while (i < q.len.length - 1 && q.len[i] < s) i++
  const k = clamp((s - q.len[i - 1]) / (q.len[i] - q.len[i - 1] || 1)); E.eye = q.pts[i].map((x, j) => mix(q.pts[i - 1][j], x, k)) as V3; E.eye[2] += Math.sin(s * 4.2) * .012 * Math.sin(Math.PI * u)
  // one calm turn, the short way round, from wherever the visitor was looking
  E.yaw = mix(q.y0, near(q.y0, q.y1), e); E.pitch = mix(q.p0, q.p1, e); E.mv = e
  if (u >= 1) { E.A = E.B!; E.B = null; E.mv = 0; E.eye = [...VIEWS[E.A].C]; E.yaw = ((q.y1 + 540) % 360) - 180; S.yawTo = E.yaw; S.pitchTo = E.pitch = q.p1; S.vy = S.vp = 0; trip = null; q.done() }
}

// ------------------------------------------------------------ hands
const ptr = new Map<number, { x: number; y: number }>(); let moved = 0, pinch = 0
canvas.addEventListener('pointerdown', e => { if (S.intro) { skip(); return } canvas.setPointerCapture(e.pointerId); ptr.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; S.drag = true; S.vy = S.vp = 0; unpick(); stopShow(); if (ptr.size === 2) { const [a, b] = [...ptr.values()]; pinch = Math.hypot(a.x - b.x, a.y - b.y) } })
canvas.addEventListener('pointermove', e => {
  const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (S.walking) return; moved += Math.abs(dx) + Math.abs(dy)
  if (ptr.size === 2) { const [a, b] = [...ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y); S.fovTo = clamp(S.fovTo * pinch / d, 38, 92); pinch = d; return }
  const k = E.tan()[0] * 2 / innerWidth * 57.3; S.vy = -dx * k; S.vp = dy * k; S.yawTo += S.vy; S.pitchTo = clamp(S.pitchTo + S.vp, -62, 58)
})
const lift = (e: PointerEvent) => { if (!ptr.delete(e.pointerId)) return; if (!ptr.size) S.drag = false; if (moved < 7 && e.type === 'pointerup' && !S.walking) tap(e.clientX, e.clientY) }
canvas.addEventListener('pointerup', lift); canvas.addEventListener('pointercancel', lift)
canvas.addEventListener('wheel', e => { e.preventDefault(); if (S.intro) return skip(); stopShow(); S.fovTo = clamp(S.fovTo * Math.exp(e.deltaY * .0009), 38, 92) }, { passive: false })
function tap(x: number, y: number) { const h = E.pick(x, y); if (!h) return; const g: Group | null = h.id === 2 || h.id === 12 ? 'floor' : h.id === 5 ? 'sofa' : h.id === 4 ? 'wall' : h.id === 6 ? 'kit' : null; if (g) choose(g, h.P, x, y) }
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('#card').hidden) $('#card').hidden = true; else if (!$('#sheet').hidden) closeSheet(); else unpick(); return }
  if (S.intro) { if (!['Shift', 'Control', 'Alt', 'Meta'].includes(e.key)) skip(); return }
  if (document.activeElement !== canvas && document.activeElement !== document.body) return; const d = { ArrowLeft: [-9, 0], ArrowRight: [9, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key]; if (d) { e.preventDefault(); stopShow(); S.yawTo += d[0]; S.pitchTo = clamp(S.pitchTo + d[1], -62, 58) }
  if (e.key === '+' || e.key === '=') S.fovTo = clamp(S.fovTo * .9, 38, 92); if (e.key === '-') S.fovTo = clamp(S.fovTo * 1.1, 38, 92)
})
// the sun: morning on the right, evening on the left, as it crosses this house
const svg = $<SVGSVGElement>('#sun svg'), arc = $<SVGPathElement>('#arc'), arcOn = $<SVGPathElement>('#arcOn'), AL = arc.getTotalLength(); arcOn.style.strokeDasharray = `${AL}`
const setHour = (h: number) => { stopShow(); S.touched = true; $('#hint').classList.add('off'); S.hourTo = clamp(h, H0, H1) }
const byX = (e: PointerEvent) => { const r = svg.getBoundingClientRect(); setHour(H1 - clamp((e.clientX - r.left) / r.width * 600 / 560 - 20 / 560) * (H1 - H0)) }
svg.addEventListener('pointerdown', e => { svg.setPointerCapture(e.pointerId); byX(e) }); svg.addEventListener('pointermove', e => { if (svg.hasPointerCapture(e.pointerId)) byX(e) })
$<HTMLInputElement>('#time').addEventListener('input', e => setHour(+(e.target as HTMLInputElement).value))
let lastClock = ''
function knob() {
  const u = 1 - (E.hour - H0) / (H1 - H0); let a = 0, b = AL; for (let i = 0; i < 14; i++) { const m = (a + b) / 2; arc.getPointAtLength(m).x < 20 + 560 * u ? a = m : b = m } const p = arc.getPointAtLength(a); $('#knob').setAttribute('transform', `translate(${p.x},${p.y})`); arcOn.style.strokeDashoffset = String(-a)
  const el = sunAt(E.hour)[2]; $('#sun').classList.toggle('night', el < -.03); $('#sun').style.setProperty('--sun', el > .45 ? '#fff3cf' : el > .18 ? '#ffe0a0' : el > .06 ? '#ffc070' : '#ff9a55')
  const c = clock(E.hour); if (c !== lastClock) { lastClock = c; $('#clock').textContent = c; const i = $<HTMLInputElement>('#time'); if (document.activeElement !== i) i.value = String(E.hour); i.setAttribute('aria-valuetext', c) }
}

// ------------------------------------------------------------ opening: the drawing becomes the room
let ready = 0, inkAt = 0, show = 0, endShow = () => { }
function notes() {
  if (!S.intro) { $('#notes').replaceChildren(); return }
  const p = (P: V3) => E.project(P)!, a = p([-.95, 4, 3.18]), b = p([.95, 4, 3.18]), c = p([1.3, 4, 0]), d = p([1.3, 4, 2.85]), o = p([0, 4, 1.62]), line = (x: number[], y: number[]) => { const dx = y[0] - x[0], dy = y[1] - x[1], l = Math.hypot(dx, dy), nx = -dy / l * 7, ny = dx / l * 7; return `<path d="M${x[0]} ${x[1]}L${y[0]} ${y[1]}M${x[0] - nx} ${x[1] - ny}l${nx * 2} ${ny * 2}M${y[0] - nx} ${y[1] - ny}l${nx * 2} ${ny * 2}"/>` }
  $('#notes').innerHTML = `<svg>${line(a, b)}${line(c, d)}<text x="${(a[0] + b[0]) / 2}" y="${a[1] - 14}">${ar('1.90')}</text><text transform="translate(${c[0] + 26},${(c[1] + d[1]) / 2}) rotate(90)">${ar('2.85')}</text><text x="${o[0]}" y="${o[1] - 12}">${t('seaNote')}</text></svg>`
}
function skip() { if (E.draw >= 1 || !ready) return; ready = Math.min(ready, performance.now() - 1e5) }
function stopShow() { show = 0; endShow(); if (!S.intro) S.hourTo = S.touched || Math.abs(S.hourTo - E.hour) < .02 ? S.hourTo : E.hour }
function intro(now: number) {
  if (!S.intro) return; if (inkAt) E.ink = calm ? 1 : clamp((now - inkAt) / 950)
  if (ready) { const u = calm || now - ready > 5e4 ? 1 : clamp((now - Math.max(ready, inkAt + 1000)) / 2000); E.draw = u < 1 ? u * (.55 + .45 * u) : Math.min(1, E.draw + .06); if (E.draw > .08) $('#notes').classList.remove('on'); if (E.draw > .62) document.body.classList.remove('drawing')
    if (E.draw >= 1) { S.intro = false; $('#notes').replaceChildren(); spots(); comeBack(); if (!calm && Math.abs(E.hour - 15.2) < .01) { let on = true; endShow = () => { on = false }; E.load('living').rest().then(() => { if (on) show = performance.now() }) } E.sharpen('living').then(() => E.loadFloors()).then(() => E.load('terrace').ready).then(() => E.load('kitchen').ready).then(() => E.load('bedroom').ready).catch(() => { /* tried again when that room is chosen */ }) } }
}
const sea = new Sea(); $('#snd').onclick = () => { sea.toggle(); $('#snd').setAttribute('aria-pressed', String(sea.on)); $('#snd').textContent = t(sea.on ? 'soundOn' : 'soundOff') }
$('#lang').onclick = () => { lang = lang === 'ar' ? 'en' : 'ar'; lastClock = ''; unpick(); words() }

// ------------------------------------------------------------ the close
function sheet() {
  const f = E.surf, L: [string, Group][] = [['floor', 'floor'], ['sofa', 'sofa'], ['wall', 'wall'], ['kit', 'kit']]
  $('#plan').innerHTML = planSVG({ floor: TEX.floor[f.floor.to].replace('sw_', 'pl_'), sofa: '#' + COL.sofa[f.sofa.to], wall: '#' + COL.wall[f.wall.to], kit: '#' + COL.kit[f.kit.to], sun: sunAt(E.hour), at: VIEWS[E.A].C, t })
  $('#list').innerHTML = L.map(([k, g]) => `<dt>${t(k)}</dt><dd><span style="background-image:url(${TEX[g][f[g].to]})"></span>${t(g + f[g].to)}</dd>`).join('') + `<dt>${t('visit')}</dt><dd>${clock(E.hour)}</dd>`
  $('#cardB').textContent = [t('cardL'), ...L.map(([k, g]) => `${t(k)}: ${t(g + f[g].to)}`), `${t('visit')}: ${clock(E.hour)}`].join('\n')
}
function closeSheet() { $('#sheet').hidden = true; $('#card').hidden = true; $('#book').focus({ preventScroll: true }) }
$('#book').onclick = () => { if (S.walking) return; unpick(); stopShow(); sheet(); $('#sheet').hidden = false; $('#back').focus({ preventScroll: true }) }; $('#back').onclick = closeSheet
$('#go').onclick = () => { $('#card').hidden = false; $('#cardX').focus({ preventScroll: true }) }; $('#cardX').onclick = () => { $('#card').hidden = true; $('#go').focus({ preventScroll: true }) }
$('#sheet').addEventListener('keydown', e => { const k = e as KeyboardEvent; if (k.key !== 'Tab') return; const r = $('#card').hidden ? $('#sheet') : $('#card'), b = [...r.querySelectorAll('button')].filter(q => q.offsetParent), i = b.indexOf(document.activeElement as any); k.preventDefault(); b[(i + (k.shiftKey ? -1 : 1) + b.length) % b.length]?.focus() })

// ------------------------------------------------------------ frame
let dpr = 1, slow = 0, last = 0, frames = 0
const size = () => { dpr = Math.min(devicePixelRatio || 1, E.phone ? 1.6 : innerWidth > 1700 ? 1.25 : 1.5) * E.quality; E.resize(innerWidth, innerHeight, dpr); notes() }
addEventListener('resize', () => { size(); unpick(); if (!$('#sheet').hidden) sheet() })
function tick(now: number) {
  requestAnimationFrame(tick); const dt = Math.min(50, now - last || 16); last = now; if (document.hidden) return
  if (!$('#sheet').hidden) return
  intro(now); walk(now)
  if (!S.walking) { if (!S.drag) { S.yawTo += S.vy; S.pitchTo = clamp(S.pitchTo + S.vp, -62, 58); const d = Math.exp(-dt / 190); S.vy *= d; S.vp *= d } else { S.vy *= .8; S.vp *= .8 } const k = calm ? 1 : 1 - Math.exp(-dt / 55); E.yaw += (S.yawTo - E.yaw) * k; E.pitch += (S.pitchTo - E.pitch) * k }
  E.fov += (S.fovTo - E.fov) * (1 - Math.exp(-dt / 90))
  if (show) { const u = clamp((now - show - 250) / 6500); S.hourTo = mix(15.2, 17.05, u * u * (3 - 2 * u)); if (u >= 1) show = 0 } E.hour += (S.hourTo - E.hour) * (calm ? 1 : 1 - Math.exp(-dt / (show ? 40 : 130)))
  for (const g in spread) { const s = E.surf[g as Group], u = (now - spread[g as Group]!) / 1000; s.r = .05 + u * 1.4 + u * u * 2.6; if (s.r > 16) { s.from = s.to; s.r = 99; delete spread[g as Group] } }
  E.frame(now / 1000); place(); if (!S.intro || E.draw > .5) knob()
  // hold 60 on weak machines by trading resolution, never by dropping light
  if (!S.intro && !E.pending && ++frames > 90) { slow = slow * .96 + (dt > 21 ? .04 : 0); if (slow > .5 && E.quality > .62) { E.quality *= .85; slow = 0; frames = 0; size() } }
}
// the graphics card can drop a page (sleep, driver restart, memory): come back to the same room, hour and colours
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); const f = E.surf; sessionStorage.setItem('bahr-back', JSON.stringify({ at: E.B || E.A, h: E.hour, s: [f.floor.to, f.sofa.to, f.wall.to, f.kit.to] })); const n = +(sessionStorage.getItem('bahr-n') || 0); if (n < 3) { sessionStorage.setItem('bahr-n', String(n + 1)); setTimeout(() => location.reload(), 700) } })
setTimeout(() => sessionStorage.removeItem('bahr-n'), 60000)
async function comeBack() { const q = sessionStorage.getItem('bahr-back'); if (!q) return; sessionStorage.removeItem('bahr-back'); const b = JSON.parse(q); S.touched = true; S.hourTo = E.hour = b.h; await Promise.all([E.loadFloors(), E.rich]); (['floor', 'sofa', 'wall', 'kit'] as Group[]).forEach((g, i) => { const c = E.surf[g]; c.from = c.to = b.s[i]; c.r = 99 }); if (b.at !== E.A) go(b.at) }
E.surf.floor.P = [0, 0, 0]; size(); words(); const h = Promise.all([E.loadLine(), document.fonts.load('26px Ruq', 'بحر ١').catch(() => { })]).then(() => { inkAt = performance.now(); canvas.classList.add('on'); $('#notes').classList.add('on') }).catch(() => { canvas.classList.add('on'); inkAt = 1 })
Promise.all([h, E.load('living', !calm).ready, E.loadGeo('room'), E.still, document.fonts.ready]).then(() => { ready = performance.now(); E.load('living').rest().then(() => E.loadHouse()).catch(() => { /* tried again when a room is chosen */ }) }); requestAnimationFrame(tick)
Object.assign(window, { bahr: { E, S, go, paint, set: (h: number) => { stopShow(); S.touched = true; S.hourTo = E.hour = h }, look: (y: number, p = E.pitch) => { stopShow(); S.yawTo = E.yaw = y; S.pitchTo = E.pitch = p } } })
