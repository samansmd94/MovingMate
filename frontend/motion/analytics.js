const config = document.querySelector('#measurement')
const csrf = config.querySelector('input').value

function record(event) {
  fetch(config.dataset.endpoint, {
    method: 'POST', mode: 'same-origin', keepalive: true,
    headers: {'X-CSRFToken': csrf}, body: new URLSearchParams({event})
  }).catch(() => {})
}

if (config.dataset.page.startsWith('service_')) record('service_view')
document.querySelector('#quote-form')?.addEventListener('input', () => record('quote_start'), {once: true})
document.addEventListener('click', event => {
  const control = event.target.closest('a,button')
  if (!control) return
  if (control.matches('.chat-launch')) record('chat_open')
  else if (control.matches('button[name="action"][value="estimate"]')) record('chat_estimate_start')
  else if (control.matches('a[href^="tel:"]')) record('phone_click')
  else if (control.matches('a[href^="mailto:"],a[href$="/contact/"]')) record('contact_click')
  else if (control.matches('a[href$="/quote/"]')) record('estimate_click')
})
document.querySelectorAll('video').forEach(video => {
  video.addEventListener('play', () => record('video_play'), {once: true})
})
