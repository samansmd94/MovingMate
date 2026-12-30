const printButton = document.querySelector("[data-print]")
if (printButton) {
  printButton.hidden = false
  printButton.addEventListener("click", () => window.print())
}

const header = document.querySelector('header')
const menu = header.querySelector('.mobile')
window.addEventListener('scroll',()=>header.classList.toggle('scrolled',scrollY>10),{passive:true})
menu.addEventListener('click',event=>{if(event.target.closest('a')) menu.open=false})
header.addEventListener('keydown',event=>{
  if(event.key==='Escape' && menu.open){menu.open=false;menu.querySelector('summary').focus()}
})
document.addEventListener('pointerdown',event=>{if(!menu.contains(event.target)) menu.open=false})

for (const selector of header.querySelectorAll('.language-menu')) {
  selector.addEventListener('keydown', event => {
    if (event.key === 'Escape' && selector.open) {
      event.stopPropagation()
      selector.open = false
      selector.querySelector('summary').focus()
    }
  })
  document.addEventListener('pointerdown', event => {
    if (!selector.contains(event.target)) selector.open = false
  })
}

const dialog = document.querySelector('.language-dialog')
if (dialog && typeof dialog.showModal === 'function') {
  const form = dialog.querySelector('form')
  const dismiss = form.querySelector('[name=dismiss]')
  const trigger = header.querySelector('.bar > .language-menu summary')
  const selected = () => form.querySelector('input:checked')
  const invoker = document.activeElement
  dialog.showModal()
  selected().focus()
  dialog.addEventListener('keydown', event => {
    if (event.key !== 'Tab') return
    const first = selected()
    if (event.shiftKey && event.target === first) {
      event.preventDefault()
      dismiss.focus()
    } else if (!event.shiftKey && event.target === dismiss) {
      event.preventDefault()
      first.focus()
    }
  })
  dialog.addEventListener('close', () => {
    const target = invoker !== document.body && invoker.getClientRects().length
      ? invoker
      : trigger.getClientRects().length ? trigger : menu.querySelector('summary')
    target.focus({preventScroll: true})
  })
  function dismissDialog(event) {
    event.preventDefault()
    dialog.close()
    const data = new FormData(form)
    data.set('dismiss', dismiss.value)
    fetch(form.action, {
      method: 'POST', body: new URLSearchParams(data), mode: 'same-origin',
      credentials: 'same-origin', keepalive: true
    }).catch(() => {})
  }
  dialog.addEventListener('cancel', dismissDialog)
  form.addEventListener('submit', event => {
    if (event.submitter === dismiss) dismissDialog(event)
  })
}
