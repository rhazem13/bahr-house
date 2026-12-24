/** the sea, made from noise: a low bed and three slow, unequal swells */
export class Sea {
  on = false; private c?: AudioContext; private g?: GainNode
  toggle() {
    this.on = !this.on
    if (!this.c) {
      const c = this.c = new AudioContext(), n = c.sampleRate * 6, b = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let p = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; p = p * .985 + w * .015; d[i] = p * 5 + w * .12 } for (let i = 0; i < 4000; i++) { const f = i / 4000; d[i] = d[i] * f + d[n - 4000 + i] * (1 - f) } }
      this.g = c.createGain(); this.g.gain.value = 0; this.g.connect(c.destination); const src = c.createBufferSource(); src.buffer = b; src.loop = true; src.loopEnd = (n - 4000) / c.sampleRate; src.start()
      const bed = c.createBiquadFilter(); bed.type = 'lowpass'; bed.frequency.value = 420; const bg = c.createGain(); bg.gain.value = .5; src.connect(bed).connect(bg).connect(this.g)
      for (const [f, r, a] of [[900, .083, .34], [1700, .061, .22], [2900, .107, .10]]) { const q = c.createBiquadFilter(); q.type = 'bandpass'; q.frequency.value = f; q.Q.value = .5; const v = c.createGain(); v.gain.value = a * .5; const o = c.createOscillator(); o.frequency.value = r; const og = c.createGain(); og.gain.value = a * .5; o.connect(og).connect(v.gain); o.start(); src.connect(q).connect(v).connect(this.g) }
    }
    this.c.resume(); this.g!.gain.setTargetAtTime(this.on ? .5 : 0, this.c.currentTime, .7)
  }
}
