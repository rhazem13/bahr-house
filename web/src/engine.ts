import { PAPER } from './shaders'
import { MeshoptDecoder } from 'meshoptimizer'
import { COMMON, GV, GF, ZF, CF, FSV, SKY, MAIN } from './shaders'
export type V3 = [number, number, number]
const { sin, cos, PI, min, max, tan, hypot, abs } = Math
export const clamp = (x: number, a = 0, b = 1) => min(b, max(a, x)), mix = (a: number, b: number, t: number) => a + (b - a) * t
export const smooth = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) }
const mul = (a: number[], b: number[]) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o }
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const norm = (a: V3): V3 => { const l = hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l] }
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const viewM = (r: V3, u: V3, b: V3, e: V3) => [r[0], u[0], b[0], 0, r[1], u[1], b[1], 0, r[2], u[2], b[2], 0, -dot(r, e), -dot(u, e), -dot(b, e), 1]
const persp = (tx: number, ty: number, n: number, f: number) => [1 / tx, 0, 0, 0, 0, 1 / ty, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]

export const HOURS = [6.6, 7.6, 9, 10.5, 12, 13.5, 15, 16.2, 17.1, 17.7], OPEN = [6, 7] /* the two around the opening hour, 15.2 */
export function sunAt(h: number): V3 {
  const H = (h - 12) * 15 * PI / 180, d = -3 * PI / 180, l = 31 * PI / 180
  const e = sin(l) * sin(d) + cos(l) * cos(d) * cos(H), n = cos(l) * sin(d) - sin(l) * cos(d) * cos(H), w = cos(d) * sin(H), q = Math.atan2(-w, n) - 300 * PI / 180, c = hypot(n, w)
  return [sin(q) * c, cos(q) * c, e]
}
/** the day, keyed by solar hour. all colours are linear light */
type Key = { h: number; sky: V3; sun: V3; glow: V3; lamp: number; ex: number; zen: V3; hor: V3; sg: V3; deep: V3; shal: V3; night: number; cloud: number }
const DAY: Key[] = [
  { h: 6.6, sky: [.52, .47, .50], sun: [2.6, 1.55, .85], glow: [0, 0, 0], lamp: 0, ex: 1.75, zen: [.13, .24, .47], hor: [.72, .60, .55], sg: [.5, .25, .12], deep: [.016, .085, .125], shal: [.085, .30, .30], night: 0, cloud: .9 },
  { h: 8, sky: [.86, .82, .80], sun: [4.1, 3.25, 2.35], glow: [0, 0, 0], lamp: 0, ex: 1.6, zen: [.09, .28, .56], hor: [.60, .72, .78], sg: [.2, .14, .08], deep: [.012, .095, .17], shal: [.10, .43, .43], night: 0, cloud: .8 },
  { h: 12, sky: [1.05, 1, .98], sun: [4.9, 4.45, 3.95], glow: [0, 0, 0], lamp: 0, ex: 1.5, zen: [.065, .26, .58], hor: [.52, .70, .80], sg: [0, 0, 0], deep: [.010, .105, .20], shal: [.11, .50, .49], night: 0, cloud: .7 },
  { h: 15.2, sky: [1.05, 1, .98], sun: [4.7, 4.15, 3.5], glow: [0, 0, 0], lamp: 0, ex: 1.5, zen: [.075, .27, .56], hor: [.58, .72, .78], sg: [.12, .08, .04], deep: [.011, .10, .185], shal: [.10, .46, .46], night: 0, cloud: .8 },
  { h: 16.7, sky: [.92, .87, .88], sun: [4.6, 3.7, 2.75], glow: [.14, .08, .04], lamp: 0, ex: 1.62, zen: [.095, .275, .52], hor: [.74, .72, .67], sg: [.60, .38, .15], deep: [.018, .085, .14], shal: [.10, .34, .35], night: 0, cloud: 1 },
  { h: 17.45, sky: [.50, .47, .54], sun: [3.9, 2.15, .98], glow: [.85, .42, .19], lamp: .12, ex: 1.8, zen: [.10, .19, .35], hor: [.80, .53, .33], sg: [1.05, .42, .12], deep: [.028, .062, .095], shal: [.11, .20, .22], night: 0, cloud: 1.1 },
  { h: 17.95, sky: [.22, .205, .27], sun: [.6, .17, .04], glow: [.85, .30, .13], lamp: .5, ex: 2.2, zen: [.075, .10, .22], hor: [.50, .27, .24], sg: [.95, .27, .09], deep: [.022, .040, .070], shal: [.065, .10, .13], night: .05, cloud: 1.15 },
  { h: 18.6, sky: [.075, .088, .15], sun: [0, 0, 0], glow: [.17, .065, .055], lamp: .9, ex: 2.7, zen: [.013, .035, .085], hor: [.078, .104, .14], sg: [.24, .075, .045], deep: [.009, .019, .038], shal: [.020, .038, .058], night: .45, cloud: .8 },
  { h: 20.4, sky: [.020, .027, .052], sun: [0, 0, 0], glow: [.0, .0, .0], lamp: 1, ex: 3.1, zen: [.0022, .0075, .020], hor: [.0085, .021, .040], sg: [0, 0, 0], deep: [.003, .0065, .014], shal: [.007, .015, .025], night: 1, cloud: .35 },
]
export const H0 = 6.6, H1 = 20.4
function day(h: number): Key {
  let i = 0; while (i < DAY.length - 2 && h > DAY[i + 1].h) i++
  const a = DAY[i], b = DAY[i + 1], t = clamp((h - a.h) / (b.h - a.h)), o: any = {}; for (const k in a) { const x = (a as any)[k], y = (b as any)[k]; o[k] = Array.isArray(x) ? x.map((v: number, j: number) => mix(v, y[j], t)) : mix(x, y, t) } return o
}
const L = (h: string): V3 => [0, 2, 4].map(i => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c < .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4 }) as V3
export const COL = { sofa: ['ddd1bd', '9c5c42', '41656b'], wall: ['efe8dc', 'cfa882', '9fa88c'], kit: ['a58964', '8a9a86', '2f4b57'] }

export type View = { id: string; C: V3; box: number[] }
type Loaded = { sky: WebGLTexture; alb: WebGLTexture; lo: boolean; arr: WebGLTexture; sun: WebGLTexture; vis: WebGLTexture | null; ready: Promise<void>; vars: Promise<void>; whole: boolean; rest: () => Promise<void>; used: number; full?: Promise<void>; loSky: WebGLTexture; loAlb: WebGLTexture }
type Surf = { from: number; to: number; P: V3; r: number }

/** how far the eye opens in each room through the day: [hour, gain] */
const EYE: Record<string, [number, number][]> = { living: [[6.6, 2], [9, 1.65], [12, 1.2], [15, 1.05], [17, 1], [18.2, 1.1], [20.4, 1.15]], kitchen: [[6.6, 4.2], [9, 4.5], [12, 4], [14.5, 2.9], [16.5, 1.7], [17.4, 1.55], [18.2, 2.9], [20.4, 2.9]], bedroom: [[6.6, 5.4], [9, 5.6], [12, 4.7], [14.5, 3.4], [16.5, 2], [17.4, 1.85], [18.2, 2.7], [20.4, 2.9]], terrace: [[6.6, 1], [20.4, 1]] }
/** a little lamp light through the day, so the rooms facing away from the sea stay warm */
const LAMP: Record<string, number> = { living: 0, kitchen: .1, bedroom: .05, terrace: 0 }, AWAY: Record<string, number> = { living: .25, kitchen: .4, bedroom: .25, terrace: 0 }
const eyeAt = (v: string, h: number) => { const L = EYE[v]; let i = 0; while (i < L.length - 2 && h > L[i + 1][0]) i++; return mix(L[i][1], L[i + 1][1], smooth(L[i][0], L[i + 1][0], h)) }
export class Engine {
  gl: WebGL2RenderingContext; W = 1; H = 1; gs = 1; phone: boolean; quality = 1
  eye: V3 = [0, 0, 1.5]; yaw = 0; pitch = 0; fov = 78; hour = 16.8; draw = 0; ink = 0; mv = 0; A = 'living'; B: string | null = null
  surf: Record<'floor' | 'sofa' | 'wall' | 'kit', Surf> = { floor: { from: 0, to: 0, P: [0, 0, 0], r: 99 }, sofa: { from: 0, to: 0, P: [0, 0, 0], r: 99 }, wall: { from: 0, to: 0, P: [0, 0, 0], r: 99 }, kit: { from: 0, to: 0, P: [0, 0, 0], r: 99 } }
  private plain: any; private main: any; /** ready for changed materials */ rich: Promise<void> = Promise.resolve(); private walkP: any; private paper: any; still: Promise<void>; walkable: Promise<void> = Promise.resolve(); private g: any; private z: any; private cube: any; private loaded = new Map<string, Loaded>(); private chunks: any[] = []; geo = false; private all = false
  private gfb!: WebGLFramebuffer; private gtex!: WebGLTexture; private grb!: WebGLRenderbuffer; private shO!: WebGLTexture; private shA!: WebGLTexture; private shFb: WebGLFramebuffer; private lastSh = ''; private lvp: number[] = []; private lvp2: number[] = []; private ext = 10; private range = 60
  private line: WebGLTexture; private floorT: WebGLTexture; private wave: WebGLTexture; private blank: WebGLTexture; private blankArr: WebGLTexture; private blankCube: WebGLTexture; private queue: (() => void)[] = []
  private SO: number; private SA: number; private vao: WebGLVertexArrayObject; vp: number[] = []
  constructor(public cv: HTMLCanvasElement, public views: Record<string, View>, public base: string) {
    const gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: false })!; if (!gl) throw new Error('webgl2'); this.gl = gl
    this.phone = matchMedia('(pointer:coarse)').matches && min(innerWidth, innerHeight) < 600; this.SO = this.phone ? 2048 : 3072; this.SA = this.phone ? 1024 : 2048
    gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear')
    this.paper = this.prog(FSV, COMMON + PAPER); this.still = Promise.all([this.later(FSV, COMMON.replace('\n', '\n#define PLAIN\n') + SKY + MAIN), this.later(GV, GF), this.later(GV, ZF), this.later(GV, CF), new Promise<void>(k => setTimeout(k, 60)).then(() => { this.wave = this.waves(); this.shO = this.depth(this.SO, 0); this.shA = this.depth(this.SA * 2, 0) })]).then(([p, g, z, c]) => { this.plain = p; this.g = g; this.z = z; this.cube = c; this.rich = this.later(FSV, COMMON + SKY + MAIN).then(p => { this.main = p }); this.walkable = this.later(FSV, COMMON.replace('\n', '\n#define WALK\n') + SKY + MAIN).then(p => { this.walkP = p }) });
    this.vao = gl.createVertexArray()!; this.shFb = gl.createFramebuffer()!
    this.blank = this.tex2(1, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); this.line = this.blank
    this.blankArr = this.arr(1, 1, 16); this.floorT = this.blankArr
    this.blankCube = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_CUBE_MAP, this.blankCube); for (let i = 0; i < 6; i++) gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, 0, gl.R32F, 1, 1, 0, gl.RED, gl.FLOAT, new Float32Array([0])); this.np(gl.TEXTURE_CUBE_MAP)
    this.wave = this.blank
  }
  private np(t: number, f?: number) { const gl = this.gl, F = f ?? gl.NEAREST; gl.texParameteri(t, gl.TEXTURE_MIN_FILTER, F); gl.texParameteri(t, gl.TEXTURE_MAG_FILTER, F); gl.texParameteri(t, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(t, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE) }
  private link(v: string, f: string) { const gl = this.gl, p = gl.createProgram()!; for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]] as [number, string][]) { const o = gl.createShader(t)!; gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o) } gl.linkProgram(p); return p }
  private names(p: WebGLProgram) {
    const gl = this.gl; if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error((gl.getProgramInfoLog(p) || '') + gl.getAttachedShaders(p)!.map(s => gl.getShaderInfoLog(s)).join('\n'))
    const u: any = { p }; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i)!.name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n) } return u
  }
  private prog(v: string, f: string) { return this.names(this.link(v, f)) }
  /** the large programs are built by the driver in the background while the drawing is on screen */
  private async later(v: string, f: string) { const x = this.gl.getExtension('KHR_parallel_shader_compile'), p = this.link(v, f); while (x && !this.gl.getProgramParameter(p, x.COMPLETION_STATUS_KHR)) await new Promise(k => setTimeout(k, 30)); return this.names(p) }
  private tex2(w: number, h: number) { const gl = this.gl, t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); this.np(gl.TEXTURE_2D, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); return t }
  private arr(w: number, h: number, n: number, mips = false) { const gl = this.gl, t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, mips ? 11 : 1, gl.RGBA8, w, h, n); this.np(gl.TEXTURE_2D_ARRAY, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.REPEAT); if (mips) { gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.REPEAT) } return t }
  private depth(s: number, n: number) {
    const gl = this.gl, t = gl.createTexture()!, T = n ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D; gl.bindTexture(T, t); n ? gl.texStorage3D(T, 1, gl.DEPTH_COMPONENT24, s, s, n) : gl.texStorage2D(T, 1, gl.DEPTH_COMPONENT24, s, s)
    this.np(T, gl.LINEAR); gl.texParameteri(T, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(T, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); return t
  }
  /** tileable water slopes (rg) and two soft noises (ba), a sum of whole-number waves */
  private waves() {
    const n = 256, a = new Float32Array(n * n), b = new Float32Array(n * n), sx = new Float32Array(n * n), sy = new Float32Array(n * n); let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647
    for (let k = 0; k < 64; k++) { const f = 2 + 22 * R() ** 1.6, th = PI / 2 + (R() - .5) * 2.1, fx = Math.round(f * cos(th)), fy = Math.round(f * sin(th)) || 1, ph = R() * 6.28, am = 1 / (2 + f); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const q = 2 * PI * (fx * x + fy * y) / n + ph, c = cos(q) * am, i = y * n + x; sx[i] += c * fx; sy[i] += c * fy; (k % 2 ? a : b)[i] += sin(q) * am } }
    const nz = (q: Float32Array, k: number) => { let m = 0; for (const v of q) m += v * v; m = Math.sqrt(m / q.length); return (i: number) => clamp(.5 + q[i] / m * k) * 255 }, X = nz(sx, .15), Y = nz(sy, .15), Aa = nz(a, .2), Bb = nz(b, .2), o = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) { o[i * 4] = X(i); o[i * 4 + 1] = Y(i); o[i * 4 + 2] = Aa(i); o[i * 4 + 3] = Bb(i) }
    const gl = this.gl, t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, o); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    const af = gl.getExtension('EXT_texture_filter_anisotropic'); if (af) gl.texParameterf(gl.TEXTURE_2D, af.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t
  }
  private async bmp(f: string) { let r = await fetch(this.base + f + '.avif').catch(() => null); if (!r?.ok && r?.status !== 404) { await new Promise(k => setTimeout(k, 600)); r = await fetch(this.base + f + '.avif') } if (!r?.ok) throw new Error(f); return createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }) }
  private up(fn: () => void) { return new Promise<void>(k => this.queue.push(() => { fn(); k() })) }
  private put(t: WebGLTexture, b: ImageBitmap, x = 0, y = 0, layer = -1) {
    return this.up(() => { const gl = this.gl, T = layer < 0 ? gl.TEXTURE_2D : gl.TEXTURE_2D_ARRAY; gl.bindTexture(T, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); layer < 0 ? gl.texSubImage2D(T, 0, x, y, gl.RGBA, gl.UNSIGNED_BYTE, b) : gl.texSubImage3D(T, 0, x, y, layer, b.width, b.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close() })
  }
  /** a colour change multiplies the light of a room by a stored picture. A room that has no such picture, or does not have it yet, must be multiplied by one, never by an empty (black) one */
  private neutral(t: WebGLTexture, from: number, to: number) {
    const gl = this.gl, fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.disable(gl.SCISSOR_TEST)
    for (let i = from; i < to; i++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t, 0, i); gl.clearBufferfv(gl.COLOR, 0, [.5, .5, .5, 1]) }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb)
  }
  async loadLine() { const b = await this.bmp('line'); const t = this.tex2(b.width, b.height); await this.put(t, b); this.line = t }
  private floors?: Promise<void>
  loadFloors() { return this.floors ??= this.fetchFloors() }
  private async fetchFloors() { const t = this.arr(2048, 2048, 2, true); await Promise.all(['floor_oak', 'floor_cement'].map(async (f, i) => this.put(t, await this.bmp(f), 0, 0, i))); await this.up(() => { const gl = this.gl; gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); const af = gl.getExtension('EXT_texture_filter_anisotropic'); if (af) gl.texParameterf(gl.TEXTURE_2D_ARRAY, af.TEXTURE_MAX_ANISOTROPY_EXT, 8) }); this.floorT = t }
  /** quick: only what the opening hour needs. rest() brings the other hours, the lamps and the evening glow */
  load(id: string, quick = false): Loaded {
    let v = this.loaded.get(id); if (v) return v
    const w = 1536, sky = this.tex2(w, w / 2), alb = this.tex2(w, w / 2), arr = this.arr(2048, 1024, 5), sun = this.arr(w, w / 2, 16); this.neutral(sun, 10, 16)
    v = { sky, alb, loSky: sky, loAlb: alb, lo: true, arr, sun, vis: null, used: 0, ready: null as any, vars: null as any, whole: !quick, rest: null as any }; this.loaded.set(id, v); const d = id + '/'
    const lay = async (t: WebGLTexture, f: string, i: number) => { try { await this.put(t, await this.bmp(d + f), 0, 0, i) } catch { /* that variant is not visible from this point */ } }
    const first = Promise.all([(async () => this.put(sky, await this.bmp(d + 's_lo')))(), (async () => this.put(alb, await this.bmp(d + 'b_lo')))(), lay(arr, 'n', 4), ...HOURS.map((_, i) => quick && !OPEN.includes(i) ? null : lay(sun, 'sun' + i, i)), ...quick ? [] : [lay(arr, 'glow', 0), lay(arr, 'lamps', 1)]]).then(() => { })
    const full = quick ? new Promise<void>(k => { let on: Promise<void> | undefined; v!.rest = () => on ??= first.then(() => Promise.all([lay(arr, 'glow', 0), lay(arr, 'lamps', 1), ...HOURS.map((_, i) => OPEN.includes(i) ? null : lay(sun, 'sun' + i, i))])).then(() => { v!.whole = true; k() }) }) : first; if (!quick) v.rest = () => first
    v.ready = first; v.vars = full.then(() => Promise.all([lay(arr, 'skyF1', 2), lay(arr, 'skyF2', 3), ...['S1', 'S2', 'W1', 'W2', 'K1', 'K2'].map((n, i) => VAR[id]?.includes(n) ? lay(sun, 'r' + n, 10 + i) : null)])).then(() => { }); first.catch(() => { this.loaded.delete(id); for (const t of [sky, alb, arr, sun]) this.gl.deleteTexture(t) }); v.vars.catch(() => { }); return v
  }
  /** sharp version, tile by tile; only two are kept in memory */
  sharpen(id: string) {
    const v = this.load(id); v.used = performance.now(); if (v.full) return v.full
    const mid = this.phone || this.gl.getParameter(this.gl.MAX_TEXTURE_SIZE) < 6144
    return v.full = (async () => { try {
      await v.ready
      for (const [k, q] of this.loaded) if (k !== id && !q.lo && k !== this.A && k !== this.B) { const olds = [q.sky, q.alb]; q.sky = q.loSky; q.alb = q.loAlb; q.lo = true; q.full = undefined; olds.forEach(t => this.gl.deleteTexture(t)) }
      const sky = mid ? this.tex2(4096, 2048) : this.tex2(6144, 3072), alb = mid ? this.tex2(4096, 2048) : this.tex2(6144, 3072), d = id + '/'
      if (mid) await Promise.all([this.bmp(d + 's_m').then(b => this.put(sky, b)), this.bmp(d + 'b_m').then(b => this.put(alb, b))])
      else await Promise.all([0, 1].flatMap(r => [0, 1, 2, 3].flatMap(c => [this.bmp(d + `s${r}${c}`).then(b => this.put(sky, b, c * 1536, r * 1536)), this.bmp(d + `b${r}${c}`).then(b => this.put(alb, b, c * 1536, r * 1536))])))
      v.sky = sky; v.alb = alb; v.lo = false
    } catch { v.full = undefined /* the small version stays on screen; the next visit tries again */ } })()
  }
  private house?: Promise<void>
  /** the other rooms and the dunes: nobody walks before they are here. A failed download is tried again the next time */
  loadHouse() { return this.house ??= this.loadGeo('rest').then(() => { this.all = true }).catch(e => { this.house = undefined; throw e }) }
  async loadGeo(file: string) {
    const r = await fetch(this.base + file + '.bin'); if (!r.ok) throw new Error(file); const b = await r.arrayBuffer(); await MeshoptDecoder.ready; const n = new DataView(b).getUint32(0, true), man = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n, gl = this.gl
    for (const m of man) {
      const v = new Uint8Array(m.nv * 8), ix = new Uint8Array(m.ni * 4); const s = new Uint8Array(b, o + m.v[0], m.v[1]), q = new Uint16Array(v.buffer), N = m.nv; for (let a = 0; a < 4; a++) for (let i = 0, x = 0; i < N; i++) { const z = s[a * 2 * N + i] | s[(a * 2 + 1) * N + i] << 8; q[i * 4 + a] = x += (z >> 1) ^ -(z & 1) } MeshoptDecoder.decodeIndexBuffer(ix, m.ni, 4, new Uint8Array(b, o + m.i[0], m.i[1]))
      await this.up(() => { const vao = gl.createVertexArray()!; gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribIPointer(0, 4, gl.UNSIGNED_SHORT, 8, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); gl.bindVertexArray(null); this.chunks.push({ ...m, vao }) })
    }
    this.geo = true; this.lastSh = ''
  }
  private drawGeo(p: any, vp: number[], kinds: string, sway: number, t: number, cull = true) {
    const gl = this.gl; gl.uniformMatrix4fv(p.vp, false, vp); gl.uniform1f(p.time, t)
    for (const c of this.chunks) {
      if (!kinds.includes(c.c)) continue
      if (cull) { let out = false; for (let pl = 0; pl < 6 && !out; pl++) { const a = pl >> 1, s = pl & 1 ? -1 : 1, q = [0, 1, 2, 3].map(k => vp[k * 4 + 3] + s * vp[k * 4 + a]); out = q[3] + (q[0] > 0 ? c.mx[0] : c.mn[0]) * q[0] + (q[1] > 0 ? c.mx[1] : c.mn[1]) * q[1] + (q[2] > 0 ? c.mx[2] : c.mn[2]) * q[2] < 0 } if (out) continue }
      gl.uniform3fv(p.lo, c.lo); gl.uniform1f(p.ext, c.ext); gl.uniform1i(p.sway, c.c === 'leaf' ? sway : 0); gl.bindVertexArray(c.vao); gl.drawElements(gl.TRIANGLES, c.ni, gl.UNSIGNED_INT, 0)
    }
  }
  private visCube(v: Loaded, C: V3) {
    const gl = this.gl, S = 512, t = gl.createTexture()!, fb = gl.createFramebuffer()!, rb = gl.createRenderbuffer()!; gl.bindTexture(gl.TEXTURE_CUBE_MAP, t); gl.texStorage2D(gl.TEXTURE_CUBE_MAP, 1, gl.R32F, S, S); this.np(gl.TEXTURE_CUBE_MAP)
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, S, S); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); gl.viewport(0, 0, S, S); gl.useProgram(this.cube.p); gl.uniform3fv(this.cube.eye, C); gl.enable(gl.DEPTH_TEST); gl.depthMask(true)
    const F: [V3, V3, V3][] = [[[0, 0, -1], [0, -1, 0], [1, 0, 0]], [[0, 0, 1], [0, -1, 0], [-1, 0, 0]], [[1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, -1], [0, -1, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, -1]]]
    F.forEach(([r, u, f], i) => { gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + i, t, 0); gl.clearBufferfv(gl.COLOR, 0, [999, 0, 0, 0]); gl.clear(gl.DEPTH_BUFFER_BIT); this.drawGeo(this.cube, mul(persp(1, 1, .03, 400), viewM(r, u, [-f[0], -f[1], -f[2]], C)), 'near sheer leaf far', 0, 0) })
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteRenderbuffer(rb); v.vis = t
  }
  resize(w: number, h: number, dpr: number) {
    const W = Math.round(w * dpr), H = Math.round(h * dpr), gs = dpr >= 1.4 ? 1 : 2; if (W === this.W && H === this.H && gs === this.gs) return; this.W = this.cv.width = W; this.H = this.cv.height = H; this.gs = gs; const gl = this.gl
    if (this.gtex) { gl.deleteTexture(this.gtex); gl.deleteRenderbuffer(this.grb) } else this.gfb = gl.createFramebuffer()!
    this.gtex = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, this.gtex); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R32UI, W * gs, H * gs); this.np(gl.TEXTURE_2D); this.grb = gl.createRenderbuffer()!; gl.bindRenderbuffer(gl.RENDERBUFFER, this.grb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, W * gs, H * gs)
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.gfb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.gtex, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.grb); gl.bindFramebuffer(gl.FRAMEBUFFER, null)
  }
  tan(): [number, number] { const a = this.W / this.H; const t = tan(this.fov * PI / 360); return a >= 1.2 ? [t, t / a] : [t * a / 1.2 * 1.02, t / 1.2 * 1.02] }
  basis(): [V3, V3, V3] { const y = this.yaw * PI / 180, p = this.pitch * PI / 180, f: V3 = [sin(y) * cos(p), cos(y) * cos(p), sin(p)], r: V3 = [cos(y), -sin(y), 0]; return [r, cross(r, f), f] }
  /** world point → css pixels, or null behind */
  project(P: V3): [number, number, number] | null { const [r, u, f] = this.basis(), d: V3 = [P[0] - this.eye[0], P[1] - this.eye[1], P[2] - this.eye[2]], z = dot(d, f); if (z < .15) return null; const [tx, ty] = this.tan(); return [(dot(d, r) / z / tx * .5 + .5) * this.cv.clientWidth, (.5 - dot(d, u) / z / ty * .5) * this.cv.clientHeight, z] }
  pick(x: number, y: number): { id: number; P: V3 } | null {
    if (!this.geo) return null; const gl = this.gl, o = new Uint32Array(4), w = this.cv.clientWidth, h = this.cv.clientHeight; gl.bindFramebuffer(gl.FRAMEBUFFER, this.gfb); gl.readPixels(clamp(Math.floor(x / w * this.W * this.gs), 0, this.W * this.gs - 1), clamp(Math.floor((1 - y / h) * this.H * this.gs), 0, this.H * this.gs - 1), 1, 1, gl.RGBA_INTEGER, gl.UNSIGNED_INT, o); gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    const d = (o[0] >>> 8) / 20000; if (!d) return null; const [r, u, f] = this.basis(), [tx, ty] = this.tan(), a = (x / w * 2 - 1) * tx, b = (1 - y / h * 2) * ty, v = norm([0, 1, 2].map(i => f[i] + r[i] * a + u[i] * b) as V3); return { id: o[0] & 255, P: [0, 1, 2].map(i => this.eye[i] + v[i] * d) as V3 }
  }
  private shadows(s: V3, t: number) {
    const gl = this.gl, vA = this.views[this.A], vB = this.B ? this.views[this.B] : null; let b = vA.box.slice(); if (vB) b = b.map((x, i) => i < 3 ? min(x, vB.box[i]) : max(x, vB.box[i]))
    const r = norm(cross([0, 0, 1], s)), u = cross(s, r)
    const fit = (b: number[], S: number) => { let lx = 1e9, hx = -1e9, ly = 1e9, hy = -1e9; for (let i = 0; i < 8; i++) { const p: V3 = [b[i & 1 ? 3 : 0], b[i & 2 ? 4 : 1], b[i & 4 ? 5 : 2]], x = dot(p, r), y = dot(p, u); lx = min(lx, x); hx = max(hx, x); ly = min(ly, y); hy = max(hy, y) } const e = Math.ceil(max(hx - lx, hy - ly) * 1.04 * 2) / 2, tx = e / S; const cx = Math.round((lx + hx) / 2 / tx) * tx, cy = Math.round((ly + hy) / 2 / tx) * tx; return { e, m: mul([2 / e, 0, 0, 0, 0, 2 / e, 0, 0, 0, 0, -2 / this.range, 0, 0, 0, 0, 1], [r[0], u[0], s[0], 0, r[1], u[1], s[1], 0, r[2], u[2], s[2], 0, -cx, -cy, 0, 1]) } }
    const near = fit(b, this.SO), wide = fit([-16, -13, -1.5, 18, 14, 3.5], this.SA); this.lvp = near.m; this.lvp2 = wide.m; this.ext = near.e
    const key = near.m.concat(wide.m).map(x => x.toFixed(6)).join(); const stat = key !== this.lastSh; this.lastSh = key
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.shFb); gl.useProgram(this.z.p); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.2, 2)
    const pass = (att: () => void, S: number, m: number[], k: string, sw: number) => { gl.viewport(0, 0, S, S); att(); gl.clear(gl.DEPTH_BUFFER_BIT); this.drawGeo(this.z, m, k, sw, t); gl.disable(gl.SCISSOR_TEST) }, A = (l: number) => () => { const x = (l & 1) * this.SA, y = (l >> 1) * this.SA; gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.shA, 0); gl.viewport(x, y, this.SA, this.SA); gl.enable(gl.SCISSOR_TEST); gl.scissor(x, y, this.SA, this.SA) }
    if (stat) { pass(() => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.shO, 0), this.SO, near.m, 'near', 0); pass(A(1), this.SA, near.m, 'sheer', 0); pass(A(2), this.SA, wide.m, 'near leaf', 0) }
    pass(A(0), this.SA, near.m, 'leaf', 1); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null)
  }
  frame(t: number) {
    const gl = this.gl; let n = 0; const t0 = performance.now(); while (this.queue.length && n < 6 && performance.now() - t0 < 7) { gl.bindVertexArray(null); this.queue.shift()!(); n++ }
    const a = this.load(this.A), b = this.B ? this.load(this.B) : a, s = sunAt(this.hour), k = day(this.hour), up = smooth(-.012, .03, s[2]), sunOn = !!this.plain && this.geo && s[2] > -.005 && k.sun[0] > .01
    if (!this.plain) { gl.bindVertexArray(this.vao); gl.viewport(0, 0, this.W, this.H); gl.disable(gl.DEPTH_TEST); const [r, u, f] = this.basis(), [tx, ty] = this.tan(); this.sheet(r, u, f, tx, ty); gl.bindVertexArray(null); return }
    if (this.all) { if (!a.vis) this.visCube(a, this.views[this.A].C); if (!b.vis) this.visCube(b, this.views[this.B!].C) }
    const [r, u, f] = this.basis(), [tx, ty] = this.tan(), vp = mul(persp(tx, ty, .04, 700), viewM(r, u, [-f[0], -f[1], -f[2]], this.eye)); this.vp = vp
    if (sunOn) this.shadows(s, t)
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.gfb); gl.viewport(0, 0, this.W * this.gs, this.H * this.gs); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clearBufferuiv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(this.g.p); gl.uniform3fv(this.g.eye, this.eye); gl.uniform1i(this.g.ortho, 0); this.drawGeo(this.g, vp, 'near sheer leaf far', 0, t)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.W, this.H); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.vao); if (this.plain && (this.draw > 0 || !this.ink)) this.room(a, b, vp, r, u, f, tx, ty, s, k, up, sunOn, t); if (this.draw < 1) this.sheet(r, u, f, tx, ty); gl.bindVertexArray(null)
  }
  private sheet(r: V3, u: V3, f: V3, tx: number, ty: number) {
    const gl = this.gl, p = this.paper; gl.useProgram(p.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.SRC_ALPHA); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.gtex); gl.uniform1i(p.gbuf, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.line); gl.uniform1i(p.lineT, 1); gl.activeTexture(gl.TEXTURE0)
    gl.uniformMatrix3fv(p.cam, false, [...r, ...u, -f[0], -f[1], -f[2]]); gl.uniform2f(p.tanf, tx, ty); gl.uniform3fv(p.eye, this.eye); gl.uniform1i(p.gscale, this.gs); gl.uniform1f(p.draw, this.draw); gl.uniform1f(p.inkIn, this.ink); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND)
  }
  private room(a: Loaded, b: Loaded, vp: number[], r: V3, u: V3, f: V3, tx: number, ty: number, s: V3, k: ReturnType<typeof day>, up: number, sunOn: boolean, t: number) {
    const gl = this.gl, p = this.B ? this.walkP : Object.values(this.surf).some(z => z.from || z.to) && this.main || this.plain; gl.useProgram(p.p); let unit = 0
    const T = (n: string, kind: number, x: WebGLTexture | null) => { if (p[n] === undefined) return; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(kind, x); gl.uniform1i(p[n], unit++) }, D2 = gl.TEXTURE_2D, DA = gl.TEXTURE_2D_ARRAY, CM = gl.TEXTURE_CUBE_MAP
    T('gbuf', D2, this.gtex); T('skyA', D2, a.sky); T('skyB', D2, b.sky); T('albA', D2, a.alb); T('albB', D2, b.alb); T('arrA', DA, a.arr); T('arrB', DA, b.arr); T('sunA', DA, a.sun); T('sunB', DA, b.sun); T('visA', CM, a.vis || this.blankCube); T('visB', CM, b.vis || this.blankCube); T('floorT', DA, this.floorT); T('shOpq', D2, this.shO); T('shAux', D2, this.shA); T('waveT', D2, this.wave)
    const f1 = (n: string, x: number) => gl.uniform1f(p[n], x), f3 = (n: string, x: number[]) => gl.uniform3fv(p[n], x), i1 = (n: string, x: number) => gl.uniform1i(p[n], x)
    gl.uniform2f(p.res, this.W, this.H); gl.uniform2f(p.tanf, tx, ty); gl.uniformMatrix3fv(p.cam, false, [...r, ...u, -f[0], -f[1], -f[2]]); f3('eye', this.eye); i1('gscale', this.gs); f3('CA', this.views[this.A].C); f3('CB', this.views[this.B || this.A].C); f1('mv', this.B ? max(this.mv, 1e-4) : 0); f1('aspect', this.W / this.H)
    if (this.lvp.length) { gl.uniformMatrix4fv(p.lvp, false, this.lvp); gl.uniformMatrix4fv(p.lvp2, false, this.lvp2) } f1('lz', .0052 / this.ext); f1('lz2', this.range)
    let i = 0; while (i < HOURS.length - 2 && this.hour > HOURS[i + 1]) i++; if (!a.whole) i = OPEN[0]; i1('si', i); f1('sf', clamp((this.hour - HOURS[i]) / (HOURS[i + 1] - HOURS[i])))
    gl.uniform4f(p.gains, 1, sunOn ? up : 0, 1, 1); f3('skyTint', k.sky); f3('glowTint', a.whole ? k.glow : [0, 0, 0]); const to = smooth(.2, .9, this.B ? this.mv : 0), B = this.B || this.A, lamp = a.whole ? max(k.lamp, mix(LAMP[this.A], LAMP[B], to)) : 0, away = 1 + mix(AWAY[this.A], AWAY[B], to) * smooth(-.2, .9, -cos(this.yaw * PI / 180)); f3('lampTint', [1.28 * lamp, 1.24 * lamp, 1.16 * lamp]); f3('sunCol', k.sun); const eye = mix(mix(eyeAt(this.A, this.hour), eyeAt(B, this.hour), to) * away, 1, smooth(2.6, 4.4, this.eye[1])) /* outdoors the eye has already closed again */; f1('room', max(1, eye)); f1('expo', eye * k.ex * mix(1, .70, smooth(3.4, 5.4, this.eye[1]) * smooth(-.04, .12, s[2])))
    f3('sunDir', s); f1('sunUp', up); f3('skyZen', k.zen); f3('skyHor', k.hor); f3('skyGlow', k.sg); f3('seaDeep', k.deep); f3('seaShal', k.shal); f1('time', t); f1('night', k.night); f1('cloud', k.cloud); f1('grain', .010)
    for (const [n, q] of [['fl', 'floor'], ['sofa', 'sofa'], ['wall', 'wall'], ['kit', 'kit']] as const) { const z = this.surf[q]; gl.uniform2i(p[n], z.from, z.to); gl.uniform4f(p[n + 'P'], ...z.P, z.r) }
    f3('sofaC', COL.sofa.flatMap(L)); f3('wallC', COL.wall.flatMap(L)); f3('kitC', COL.kit.flatMap(L)); 
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }
  get pending() { return this.queue.length }
  get sun() { return sunAt(this.hour) }
}
export const VAR: Record<string, string[]> = { living: ['S1', 'S2', 'W1', 'W2'], kitchen: ['K1', 'K2', 'W1', 'W2'], bedroom: ['S1', 'S2'], terrace: [] }
export { L as linear, abs, tan }
