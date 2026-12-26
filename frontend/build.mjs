import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises'

const out = 'static/motion'
const three = 'node_modules/three'
await mkdir(out, { recursive: true })
for (const name of ['three.core.min.js', 'three.module.min.js']) {
  await copyFile(three + '/build/' + name, out + '/' + name)
}
const rounded = await readFile(three + '/examples/jsm/geometries/RoundedBoxGeometry.js', 'utf8')
await writeFile(out + '/rounded.js', rounded.replace("'three'", "'./three.module.min.js'"))
for (const name of ['start', 'navigation', 'chapters', 'carousel', 'scene', 'opening', 'timeline', 'models', 'landscape']) {
  const code = await readFile('frontend/motion/' + name + '.js', 'utf8')
  await writeFile(out + '/' + name + '.js', code
    .replaceAll("'three'", "'./three.module.min.js'")
    .replace("'three/addons/geometries/RoundedBoxGeometry.js'", "'./rounded.js'"))
}
