import { carousel } from './carousel.js'
import { chapterAt } from './chapters.js'

const journey = document.querySelector('.journey')
const stage = journey.querySelector('.stage')
const canvas = stage.querySelector('canvas')
const slides = [...stage.querySelectorAll('.hero-copy,.chapter')]
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const desktop = matchMedia('(hover:hover) and (pointer:fine)')
let scene, frame, active = -1, visible = true, failed = false
const playback=stage.querySelector('.playback')
let elapsed=0, last=0, paused=false
let dx=0,dy=0
playback.onclick=()=>{
  if(elapsed>=5400) elapsed=0
  else paused=!paused
  playback.textContent=paused?playback.dataset.play:playback.dataset.pause
  last=0
  schedule()
}

function reset(){
  cancelAnimationFrame(frame)
  frame=0
  scene?.dispose()
  scene=undefined
  journey.classList.remove('cinematic')
  stage.classList.remove('started')
  stage.style.removeProperty('--intro')
  stage.style.removeProperty('--night')
  stage.style.removeProperty('--progress')
  slides.forEach(s=>{s.inert=false;s.classList.remove('current')})
  active=-1
  journey.dataset.motion=reduced.matches?'reduced':'static'
}
function fallback(){
  failed=true
  reset()
  journey.dataset.motion='fallback'
}
function render(now){
  frame=0
  if(!scene || !visible || document.hidden) return
  if(active===0 && now-last<27){
    frame=requestAnimationFrame(render)
    return
  }
  const bounds=journey.getBoundingClientRect()
  // Scroll can move the stage out of view before IntersectionObserver runs.
  if(bounds.bottom<=0 || bounds.top>=innerHeight) {
    last=0
    return
  }
  const distance=bounds.height-stage.offsetHeight
  const travel=stage.getBoundingClientRect().top-bounds.top
  const intro=Math.min(1,Math.max(0,travel/stage.offsetHeight))
  const progress=Math.min(1,(travel-stage.offsetHeight)/(distance-stage.offsetHeight))
  const isHero=progress<0
  if(isHero && !paused && last) elapsed=Math.min(5400,elapsed+Math.min(80,now-last))
  const opening=Math.min(1,elapsed/5400)
  const blend=intro*intro*(3-2*intro)
  const next=chapterAt(progress)
  if(next!==active){
    slides.forEach((s,i)=>{
      s.inert=i!==next
      s.classList.toggle('current',i===next)
    })
    active=next
    stage.querySelector('.steps span').textContent='0'+Math.max(1,next)
    stage.classList.toggle('started',next>0)
  }
  stage.style.setProperty('--progress',Math.max(0,progress))
  stage.style.setProperty('--night',1-blend)
  stage.style.setProperty('--intro',intro)
  slides[0].inert=intro>.55
  if(isHero && intro>.55) {
    slides[1].inert=false
    slides[1].classList.add('current')
  } else if(isHero){
    slides[1].inert=true
    slides[1].classList.remove('current')
  }
  const label=elapsed>=5400?playback.dataset.replay:paused?playback.dataset.play:playback.dataset.pause
  if(playback.textContent!==label) playback.textContent=label
  scene.draw(Math.max(0,progress),dx,dy,opening,blend)
  last=now
  if(isHero && !paused && elapsed<5400) frame=requestAnimationFrame(render)
}
function scheduleNext(){
  frame=requestAnimationFrame(render)
}
function schedule(){
  if(!frame && visible && scene && !document.hidden) scheduleNext()
}
async function start(){
  if(reduced.matches || failed || scene || !visible) return
  try{
    const {createScene}=await import('./scene.js')
    if(reduced.matches || scene || failed || !visible) return
    scene=createScene(canvas)
    journey.classList.add('cinematic')
    journey.dataset.motion='webgl'
    scene.resize()
    last=0
    render(performance.now())
  }catch(error){
    console.warn('Using the illustrated journey.',error)
    fallback()
  }
}
canvas.addEventListener('webglcontextlost',fallback)
reduced.addEventListener('change',()=>reduced.matches?reset():start())
window.addEventListener('resize',()=>{scene?.resize();schedule()})
window.addEventListener('scroll',()=>{
  schedule()
},{passive:true})
window.addEventListener('pageshow',schedule)
window.addEventListener('pagehide',event=>{if(!event.persisted) reset()})
document.addEventListener('visibilitychange',()=>{last=0;schedule()})
stage.addEventListener('pointermove',event=>{
  if(!desktop.matches || event.pointerType!=='mouse') return
  dx=(event.clientX/innerWidth-.5)*.05
  dy=(event.clientY/innerHeight-.5)*.035
  schedule()
})
stage.addEventListener('pointerleave',()=>{dx=dy=0;schedule()})
new IntersectionObserver(([entry])=>{
  visible=entry.isIntersecting
  if(visible){ start();schedule() }
  else {cancelAnimationFrame(frame);frame=0;last=0}
}).observe(journey)
const reveal=new IntersectionObserver(entries=>{
  for(const entry of entries) if(entry.isIntersecting){
    entry.target.classList.add('revealed')
    reveal.unobserve(entry.target)
  }
},{threshold:.1})
document.querySelectorAll('.area-art, .service-heading, .about, #faq, .closing').forEach(el=>reveal.observe(el))
carousel(reduced)
