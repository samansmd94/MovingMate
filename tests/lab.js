// Executed only by the isolated browser fixture. Metrics stay in the page.
const lab = {lcp: null, cls: 0, interaction: null, frames: 0}
function observe(type, callback) {
  if (PerformanceObserver.supportedEntryTypes.includes(type)) {
    new PerformanceObserver(list => list.getEntries().forEach(callback))
      .observe({type, buffered: true, durationThreshold: 16})
  }
}
observe('largest-contentful-paint', entry => { lab.lcp = Math.round(entry.startTime) })
let first = 0, last = 0, shift = 0
observe('layout-shift', entry => {
  if (entry.hadRecentInput) return
  if (entry.startTime - last > 1000 || entry.startTime - first > 5000) {
    first = entry.startTime
    shift = 0
  }
  last = entry.startTime
  shift += entry.value
  lab.cls = Math.max(lab.cls, shift)
})
observe('event', entry => {
  if (entry.interactionId) lab.interaction = Math.max(lab.interaction || 0, entry.duration)
})
let start, previous
const frames = []
function sample(now) {
  start ??= now
  if (previous) frames.push(now - previous)
  previous = now
  if (now - start < 5000) requestAnimationFrame(sample)
  else {
    lab.frames = frames.length
    lab.frameMedian = Math.round(frames.sort((a, b) => a - b)[Math.floor(frames.length / 2)])
  }
}
requestAnimationFrame(sample)
function report() {
  const resources = performance.getEntriesByType('resource')
  const transferred = extension => resources.filter(r => new URL(r.name).pathname.endsWith(extension))
    .reduce((sum, r) => sum + r.transferSize, 0)
  document.documentElement.dataset.lab = JSON.stringify({
    ...lab, js: transferred('.js'), css: transferred('.css'), fonts: transferred('.woff2'),
    ttfb: Math.round(performance.getEntriesByType('navigation')[0].responseStart)
  })
}
addEventListener('load', () => {
  report()
  setInterval(report, 500)
})
