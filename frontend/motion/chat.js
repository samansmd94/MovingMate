const open = document.querySelector('.chat-launch')
const dialog = document.querySelector('.chat-dialog')
const panel = dialog.querySelector('.chat-panel')
const error = dialog.querySelector('.chat-error')
const loading = dialog.querySelector('.chat-loading')
let pending = false

function showResponse(html) {
  const body = new DOMParser().parseFromString(html, 'text/html').querySelector('.chat-body')
  if (!body) throw new Error('Unavailable')
  const transcript = panel.querySelector('.chat-transcript')
  const turn = body.querySelector('.chat-turn')
  if (transcript && turn) {
    transcript.append(turn)
    panel.querySelector('#question').value = ''
  } else {
    panel.replaceChildren(body)
    panel.scrollTop = 0
  }
  if (dialog.open) (panel.querySelector('#question') || panel).focus({preventScroll: true})
}

async function load(data) {
  if (pending) return
  pending = true
  // The loading indicator changes the available transcript height.
  const transcript = panel.querySelector('.chat-transcript')
  const following = transcript && transcript.scrollHeight - transcript.clientHeight - transcript.scrollTop < 36
  error.hidden = true
  loading.hidden = false
  panel.setAttribute('aria-busy', 'true')
  const composer = panel.querySelector('#question')
  if (composer) composer.readOnly = true
  try {
    const response = await fetch(open.href, {
      method: data ? 'POST' : 'GET', body: data, mode: 'same-origin',
      headers: {'X-Chat-Panel': '1'}, signal: AbortSignal.timeout(10000)
    })
    if (!response.ok) throw new Error('Unavailable')
    showResponse(await response.text())
  } catch {
    error.hidden = false
    if (dialog.open) error.querySelector('button').focus()
  } finally {
    if (composer) composer.readOnly = false
    pending = false
    loading.hidden = true
    if (following) transcript.scrollTop = transcript.scrollHeight
    panel.removeAttribute('aria-busy')
  }
}

open.addEventListener('click', event => {
  if (typeof dialog.showModal !== 'function') return
  event.preventDefault()
  dialog.showModal()
  if (!panel.firstChild) load()
  else panel.querySelector('#question')?.focus()
})
dialog.querySelector('.chat-close').addEventListener('click', () => dialog.close())
dialog.addEventListener('close', () => open.focus())
error.querySelector('button').addEventListener('click', () => {
  const input = panel.querySelector('#question')
  if (!panel.firstChild) load()
  else {
    error.hidden = true
    const target = input || panel
    target.focus()
    if (input?.value.trim()) input.form.requestSubmit()
  }
})
panel.addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && event.target.name === 'message') {
    event.preventDefault()
    if (event.target.value.trim()) event.target.form.requestSubmit()
  }
})
panel.addEventListener('submit', event => {
  event.preventDefault()
  const data = new FormData(event.target, event.submitter)
  load(new URLSearchParams(data))
})
