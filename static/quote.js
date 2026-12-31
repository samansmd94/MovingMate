const form = document.querySelector('#quote-form')
const photos = form.querySelector('#photos')
const submit = form.querySelector('button[type=submit], button.btn')
const label = submit.textContent
form.addEventListener('submit', event => {
  if (event.submitter !== submit) return
  submit.disabled = true
  submit.textContent = submit.dataset.busy
})
window.addEventListener('pageshow', () => {
  submit.disabled = false
  submit.textContent = label
})

if (photos && typeof DataTransfer !== 'undefined') {
  const list = form.querySelector('#photo-list')
  const count = form.querySelector('#photo-count')
  const refresh = () => {
    list.replaceChildren()
    count.textContent = new Intl.NumberFormat(document.documentElement.lang).format(photos.files.length) + ' / 10'
    Array.from(photos.files).forEach((file, index) => {
      const row = document.createElement('li')
      const name = document.createElement('bdi')
      name.textContent = file.name
      const remove = document.createElement('button')
      remove.type = 'button'
      remove.textContent = list.dataset.remove
      remove.setAttribute('aria-label', list.dataset.remove + ' ' + file.name)
      remove.onclick = () => {
        const remaining = new DataTransfer()
        Array.from(photos.files).forEach((item, i) => {
          if (i !== index) remaining.items.add(item)
        })
        photos.files = remaining.files
        refresh()
        ;(list.querySelectorAll('button')[index] || photos).focus()
      }
      row.append(name, remove)
      list.append(row)
    })
  }
  photos.addEventListener('change', refresh)
  refresh()
}
