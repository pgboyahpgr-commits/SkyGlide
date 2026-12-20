// Measure only local text routing. Never dispatch commands or start a microphone.
const assert = require('node:assert/strict')
const { direct } = require('../ui/engine.js')
const inputs = [
  ['Open Pictures', 'open'], ['Snap right', 'window'], ['Show grid', 'grid'],
  ['Scroll down', 'scroll'], ['Maximize', 'window'], ['Show desktop', 'window'],
  ['Restore windows', 'window'], ['Center this window', 'window'],
  ['Switch to Atlas', 'switch'], ['Large icons', 'key'],
]
const samples = new Float64Array(20000)
for (let i = -2000; i < samples.length; i++) {
  const [text, expected] = inputs[(i + 2000) % inputs.length]
  const start = process.hrtime.bigint()
  const result = direct(text)
  const elapsed = process.hrtime.bigint() - start
  assert.equal(result?.kind, expected, text)
  if (i >= 0) samples[i] = Number(elapsed) / 1e6
}
samples.sort()
const percentile = p => Number(samples[Math.ceil(samples.length * p) - 1].toFixed(5))
console.log({node: process.version, platform: process.platform, samples: samples.length,
  median_ms: percentile(.5), p95_ms: percentile(.95), p99_ms: percentile(.99)})
