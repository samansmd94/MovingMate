const header = document.querySelector('header')
const menu = header.querySelector('details')
window.addEventListener('scroll',()=>header.classList.toggle('scrolled',scrollY>10),{passive:true})
menu.addEventListener('click',event=>{if(event.target.closest('a')) menu.open=false})
header.addEventListener('keydown',event=>{
  if(event.key==='Escape' && menu.open){menu.open=false;menu.querySelector('summary').focus()}
})
document.addEventListener('pointerdown',event=>{if(!menu.contains(event.target)) menu.open=false})
