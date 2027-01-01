import { createHash } from 'node:crypto'
import { mkdir, readFile, writeFile } from 'node:fs/promises'

const out = 'static/motion'
const three = 'node_modules/three'
await mkdir(out, { recursive: true })
const modules = new Map()
for (const name of ['three.core.min.js', 'three.module.min.js']) {
  modules.set(name, await readFile(three + '/build/' + name, 'utf8'))
}
const rounded = await readFile(three + '/examples/jsm/geometries/RoundedBoxGeometry.js', 'utf8')
modules.set('rounded.js', rounded.replace("'three'", "'./three.module.min.js'"))
for (const name of ['analytics', 'chat', 'start', 'navigation', 'chapters', 'carousel', 'scene', 'opening', 'timeline', 'models', 'landscape']) {
  const code = await readFile('frontend/motion/' + name + '.js', 'utf8')
  modules.set(name + '.js', code
    .replaceAll("'three'", "'./three.module.min.js'")
    .replace("'three/addons/geometries/RoundedBoxGeometry.js'", "'./rounded.js'"))
}

// Version the complete module graph, including dynamic imports and preloaded Three.js.
const hash = createHash('sha256')
hash.update(await readFile('static/css/foundation.css'))
for (const [name, code] of modules) hash.update(name).update(code)
const version = hash.digest('hex').slice(0, 16)
for (const [name, code] of modules) {
  const output = code.replace(/(["'])(\.\/[\w.-]+\.js)\1/g, (match, quote, path) =>
    modules.has(path.slice(2)) ? quote + path + '?v=' + version + quote : match)
  await writeFile(out + '/' + name, output)
}
await writeFile(out + '/version.txt', version + '\n')
