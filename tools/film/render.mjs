import { bundle } from '@remotion/bundler'
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer'
import { resolve } from 'node:path'
import { readFileSync, mkdirSync, cpSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
const timeline = JSON.parse(readFileSync('timeline.json'))
mkdirSync('out', { recursive: true })
// Include only the source artwork. Pin the pictured release independently of the live gallery.
mkdirSync('out/public', { recursive: true })
for (const asset of [
  'glide.svg',
  'skyscape.webp',
  'DMSans_400Regular.woff',
  'DMSans_700Bold.woff',
  'Fraunces_400Regular_Italic.woff',
]) {
  cpSync('../../website/' + asset, 'out/public/' + asset)
}
cpSync('stills', 'out/public/android', { recursive: true })
cpSync('panels', 'out/public/windows', { recursive: true })
const serveUrl = await bundle({
  entryPoint: resolve('Tour.jsx'),
  publicDir: resolve('out/public'),
})
const opts = {
  serveUrl,
  browserExecutable: process.env.CHROME || null,
  timeoutInMilliseconds: 90000,
}
for (const id of process.argv.slice(2)) {
  const composition = await selectComposition({ ...opts, id })
  if (process.env.PROOF) {
    for (const [i, scene] of timeline.entries()) {
      if (process.env.SHOTS && !process.env.SHOTS.split(',').includes(scene.key)) continue
      await renderStill({
        ...opts,
        composition,
        frame: scene.cues[1].start + 27,
        output: 'out/' + id + i + '.png',
      })
    }
    continue
  }
  let last = -1
  await renderMedia({
    ...opts,
    composition,
    codec: 'h264',
    crf: 19,
    jpegQuality: 94,
    concurrency: Number(process.env.RENDER_WORKERS || 3),
    muted: true,
    outputLocation: 'out/' + id + '-silent.mp4',
    onProgress: ({ progress }) => {
      const now = Math.floor(progress * 20)
      if (now > last) {
        console.log(id, now * 5 + '%')
        last = now
      }
    },
  })
  execFileSync('ffmpeg', [
    '-loglevel',
    'error',
    '-y',
    '-i',
    'out/' + id + '-silent.mp4',
    '-i',
    'out/audio.m4a',
    '-c',
    'copy',
    '-movflags',
    '+faststart',
    'out/' + id + '.mp4',
  ])
}
