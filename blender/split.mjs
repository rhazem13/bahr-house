// blender/home.bin (the whole house) -> web/public/a/room.bin (all that the opening view and its shadows need) + rest.bin (the other rooms, the dunes).
// Nothing is lost: vertices are only stored as differences, one byte plane after another, which the web server's gzip packs smaller.   node blender/split.mjs
import fs from 'node:fs'; import { MeshoptDecoder as D } from 'meshoptimizer'
await D.ready
// chunks of home.bin that change a pixel of the living room at the opening, all the way round and through the day
const ROOM = [0, 1, 2, 3, 10, 11, 12, 13, 16, 17, 20, 22, 24, 25, 26, 27]
const b = fs.readFileSync('blender/home.bin'), n = b.readUInt32LE(0), man = JSON.parse(b.subarray(4, 4 + n)), o = 4 + n
if (man.length !== 29) throw new Error('home.bin changed: measure again which chunks the opening needs')
const pack = (file, L) => {
  const head = [], blobs = []; let off = 0; const push = x => { const r = [off, x.length]; blobs.push(x); off += x.length; return r }
  for (const m of L) {
    const v = new Uint8Array(m.nv * 8), N = m.nv, p = Buffer.alloc(N * 8); D.decodeVertexBuffer(v, N, 8, b.subarray(o + m.v[0], o + m.v[0] + m.v[1])); const q = new Uint16Array(v.buffer)
    for (let a = 0; a < 4; a++) for (let i = 0, last = 0; i < N; i++) { const x = q[i * 4 + a], d = (x - last) << 16 >> 16, z = (d << 1) ^ (d >> 15); last = x; p[a * 2 * N + i] = z & 255; p[(a * 2 + 1) * N + i] = z >> 8 & 255 }
    head.push({ ...m, v: push(p), i: push(b.subarray(o + m.i[0], o + m.i[0] + m.i[1])) })
  }
  const h = Buffer.from(JSON.stringify(head)), l = Buffer.alloc(4); l.writeUInt32LE(h.length); fs.writeFileSync('web/public/a/' + file, Buffer.concat([l, h, ...blobs])); console.log(file, L.length, 'chunks')
}
pack('room.bin', man.filter((_, i) => ROOM.includes(i))); pack('rest.bin', man.filter((_, i) => !ROOM.includes(i)))
