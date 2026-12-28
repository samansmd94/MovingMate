export function carousel(reduced){
  const track=document.querySelector('.carousel')
  track.classList.add('interactive')
  const rtl = getComputedStyle(track).direction === 'rtl'
  const cards=[...track.children]
  const [prev,next]=document.querySelectorAll('.controls button')
  const center=card=>card.offsetLeft+(card.offsetWidth-track.clientWidth)/2
  const closest=()=>cards.reduce((best,c,i)=>Math.abs(center(c)-track.scrollLeft)<Math.abs(center(cards[best])-track.scrollLeft)?i:best,0)
  const move=i=>track.scrollTo({left:center(cards[Math.min(cards.length-1,Math.max(i,0))]),behavior:reduced.matches?'instant':'smooth'})
  function update(){
    const current=closest()
    prev.disabled=current===0
    next.disabled=current===cards.length-1
    cards.forEach(card=>{
      const delta=Math.max(-2,Math.min(2,(center(card)-track.scrollLeft)/card.offsetWidth))
      card.style.setProperty('--offset',delta)
      card.style.setProperty('--depth',Math.abs(delta))
    })
  }
  prev.onclick=()=>move(closest()-1)
  next.onclick=()=>move(closest()+1)
  track.addEventListener('keydown',event=>{
    if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return
    event.preventDefault()
    const offset=(event.key==='ArrowRight') !== rtl ? 1 : -1
    move(event.key==='Home'?0:event.key==='End'?cards.length-1:closest()+offset)
  })
  let drag, moved=false
  track.addEventListener('pointerdown',event=>{
    moved=false
    if(event.pointerType!=='mouse'||event.button!==0) return
    drag={x:event.clientX,left:track.scrollLeft,last:event.clientX,time:event.timeStamp,speed:0}
  })
  track.addEventListener('pointermove',event=>{
    if(!drag||!event.buttons) return
    if(!moved && Math.abs(event.clientX-drag.x)<6) return
    if(!moved){track.setPointerCapture(event.pointerId);track.classList.add('dragging')}
    moved=true
    track.scrollLeft=drag.left+drag.x-event.clientX
    drag.speed=(drag.last-event.clientX)/Math.max(10,event.timeStamp-drag.time)
    drag.last=event.clientX
    drag.time=event.timeStamp
  })
  function release(event){
    if(!drag) return
    if(moved){
      track.classList.remove('dragging')
      const speed=event.timeStamp-drag.time<90&&!reduced.matches?drag.speed:0
      move(closest()+(rtl?-1:1)*Math.sign(speed)*Math.min(1,Math.round(Math.abs(speed)*1.5)))
    }
    drag=null
  }
  track.addEventListener('pointerup',release)
  track.addEventListener('pointercancel',release)
  track.addEventListener('click',event=>{if(moved&&event.detail)event.preventDefault()},true)
  track.addEventListener('dragstart',event=>event.preventDefault())
  track.addEventListener('scroll',update,{passive:true})
  new ResizeObserver(update).observe(track)
  track.scrollLeft=center(cards[0])
  update()
}
