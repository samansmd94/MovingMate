// Run with the supported Codex browser tab and viewport capability.
// The companion pytest fixture creates the disposable site. No browser install is needed.
const prompts = {
  en: ['Packing', 'North Vancouver', 'Moving costs', 'Photo upload', 'Moving checklist'],
  fa: ['بسته‌بندی', 'نورث ونکوور', 'هزینه', 'عکس', 'چک‌لیست'],
  pa: ['ਪੈਕਿੰਗ', 'North Vancouver', 'ਖਰਚਾ', 'ਫੋਟੋ', 'ਚੈੱਕਲਿਸਟ'],
  'zh-hans': ['打包', 'North Vancouver', '费用', '照片', '清单']
}
const routes = ['services/packing-services', 'service-areas/north-vancouver', 'pricing',
  'quote', 'moving-checklist', 'blog/qa-moving-guide']

function assert(ok, reason) {
  if (!ok) throw new Error(reason)
}

export async function runBrowserQA(tab, viewport, origin, messengerOnly = false) {
  assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(origin), 'Use the isolated loopback fixture')
  const pw = tab.playwright
  const loc = selector => pw.locator(selector)
  const click = selector => loc(selector).click({timeoutMs: 4000})
  const wait = selector => loc(selector).waitFor({state: 'visible', timeoutMs: 5000})
  const go = path => tab.goto(origin + path)
  const fill = (name, value) => loc('[name="' + name + '"]').fill(value)
  const text = selector => loc(selector).innerText({timeoutMs: 4000})
  const input = loc('#question')

  async function job(topic, scenario) {
    await fill('topic', topic)
    await fill('audience', 'Renters')
    await loc('[name=service]').selectOption({value: 'packing-services'})
    await loc('[name=scenario]').selectOption({value: scenario})
    await click('main form.panel button')
  }

  async function completed(count) {
    for (let i = 0; i < 10; i++) {
      if (await loc('main article a').count() === count) return
      await tab.reload()
    }
    throw new Error('Missing completed job')
  }

  async function staff() {
    await go('/staff/ai/')
    assert((await tab.url()).includes('/staff/login/'), 'Anonymous access')
    await click('main form button')
    assert((await tab.url()).endsWith('/staff/verify/'), 'MFA missing')
    await click('main form button')
    await go('/staff/ai/')
    await job('QA packing for renters', 'success')
    await completed(1)
    await click('main article a')
    assert((await text('main')).includes('EN · draft'), 'Article status')
    assert(await loc('main form.editor-form').evaluate(el =>
      el.querySelector('[name=body]').value.includes('/moving-checklist/')), 'Article body')
    assert(!await loc('main button[value=publish]').count(), 'Draft publication')
    await click('main nav a[href="/staff/content/"]')
    await pw.getByRole('link', {name: 'Page · about'}).click()
    const source = await loc('form[action$="/translate/"]').getAttribute('action')
    for (const code of ['fa', 'pa']) await loc('[name=target][value=' + code + ']').check()
    await click('form[action$="/translate/"] button')
    await completed(3)
    const links = await loc('main article a').evaluateAll(els => els.map(e => e.getAttribute('href')))
    for (const code of ['fa', 'pa']) {
      await go(links.find(href => href.endsWith('/' + code + '/')))
      const editor = await text('main')
      assert(editor.includes(code.toUpperCase() + ' · draft') &&
        editor.includes('Based on English revision #' + source.split('/')[3]), 'Translation provenance')
    }
    await go('/staff/ai/')
    await job('QA retry', 'failure')
    for (let i = 0; i < 10 && !await loc('main article button').count(); i++) await tab.reload()
    assert((await text('main')).includes('provider_failure'), 'Provider failure')
    await click('main article button')
    await completed(4)
    await job('QA malformed', 'malformed')
    for (let i = 0; i < 10 && !(await text('main')).includes('invalid_or_stale'); i++) await tab.reload()
    assert((await text('main')).includes('invalid_or_stale') &&
      !await loc('main article button').count(), 'Malformed response policy')
  }

  async function openChat() {
    await click('.chat-launch')
    await wait('dialog[open] .chat-body')
    if (await loc('dialog button[value=start]').isVisible()) await click('dialog button[value=start]')
    await wait('#question')
  }

  async function ask(question) {
    const turn = loc('.chat-turn').nth(await loc('.chat-turn').count())
    await input.fill(question)
    await input.press('Enter')
    await turn.or(loc('.chat-error')).waitFor({state: 'visible', timeoutMs: 5000})
    if (await loc('.chat-error').isVisible()) {
      // The four-locale sweep can hit the site's 30 POSTs per minute limit.
      // Keep the limiter intact and allow one retry after its window expires.
      await new Promise(resolve => setTimeout(resolve, 60000))
      await click('.chat-retry')
      await turn.waitFor({state: 'visible', timeoutMs: 5000})
    }
    assert(await turn.locator('time').count() === 2, 'Message timestamps')
    return turn
  }

  async function messenger() {
    await go('/en/')
    if (await loc('button[name=dismiss]').isVisible()) await click('button[name=dismiss]')
    for (const [width, height] of [[1440, 900], [768, 1024], [390, 844], [320, 740]]) {
      await viewport.set({width, height})
      assert(await pw.evaluate(() => {
        const launcher = document.querySelector('.chat-launch')
        const r = launcher.getBoundingClientRect()
        const controls = document.querySelectorAll('.journey-nav a,.journey-nav button,header a[href*="/quote/"],.hero-copy a')
        return r.height >= 44 && document.documentElement.scrollWidth === document.documentElement.clientWidth &&
          document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)?.closest('a') === launcher &&
          !Array.from(controls).some(e => {
            const c = e.getBoundingClientRect()
            return c.left < r.right && c.right > r.left && c.bottom > r.top && c.top < r.bottom
          })
      }), 'Launcher geometry at ' + width)
      await click('.chat-launch')
      await wait('dialog[open] .chat-body')
      await click('.chat-close')
      assert(await loc('.chat-launch').evaluate(e => e === document.activeElement), 'Close focus')
    }
    await openChat()
    const greeting = await ask('Hi')
    assert((await greeting.innerText({timeoutMs: 4000})).includes('Welcome to MoveMate'), 'Greeting')
    const moving = await ask('I’m moving next month')
    assert((await moving.innerText({timeoutMs: 4000})).includes('another city'), 'Moving question')
    await ask('Local')
    const checklist = await ask('Yes')
    assert(await checklist.locator('a').getAttribute('href') === '/en/moving-checklist/', 'Checklist')
    await input.fill(' ')
    await click('.chat-composer button')
    await wait('.chat-error')
    await click('.chat-retry')
    assert(await loc('.chat-error').evaluate(e => e.hidden) &&
      await input.evaluate(e => e === document.activeElement), 'Retry focus')
    await input.fill('Packing')
    await input.press('Shift+Enter')
    assert(await input.evaluate(e => e.value.endsWith('\n')), 'Line break')
    await input.press('Enter')
    await wait('.chat-loading')
    await wait('.chat-turn a[href*="packing-services"]')
    await ask('Moving costs')
    assert(await loc('.chat-transcript').evaluate(e => e.scrollHeight > e.clientHeight &&
      e.scrollHeight - e.clientHeight - e.scrollTop < 36), 'Conversation scrolling')
    const unsafe = await ask('<img src=x onerror=alert(1)> javascript:alert(1)')
    assert(!await unsafe.locator('img,script,a').count(), 'Untrusted markup')
    await input.press('Escape')
    assert(await loc('.chat-launch').evaluate(e => e === document.activeElement), 'Escape focus')
    await viewport.reset()
  }

  async function destinations() {
    for (const [code, questions] of Object.entries(prompts)) {
      for (const [index, question] of [...questions, 'QA moving guide'].entries()) {
        await go('/' + code + '/')
        await openChat()
        if (code === 'fa') assert(await loc('html').getAttribute('dir') === 'rtl', 'RTL')
        const turn = await ask(question)
        const link = turn.locator('a').first()
        const path = '/' + code + '/' + routes[index] + '/'
        assert(await link.getAttribute('href') === path, 'Unexpected destination')
        await link.click()
        assert(await tab.url() === origin + path && await loc('main h1').count() === 1, path)
      }
    }
  }

  async function quote(name) {
    await fill('full_name', 'QA ' + name)
    await fill('phone', '604-555-0142')
    await fill('email', name + '@example.test')
    await fill('moving_date', new Date(Date.now() + 14 * 86400000).toISOString().slice(0, 10))
    await loc('[name=acknowledge]').check()
  }

  try {
    if (!messengerOnly) await staff()
    await messenger()
    if (!messengerOnly) {
      await destinations()
      await go('/en/')
      await openChat()
      await click('dialog button[name=action][value=estimate]')
      await quote('chat')
      await click('dialog button[value=review]')
      await click('dialog button[value=confirm]')
      await wait('dialog a[href$="/received/"]')
      const reference = await text('dialog bdi')
      await click('dialog a[href$="/received/"]')
      assert((await text('main')).includes(reference), 'Confirmation')
      await go('/en/quote/')
      await quote('standard')
      await click('#quote-form button.btn')
      await wait('main.confirmation, .confirmation')
      await go('/staff/')
      assert((await text('main')).includes(reference), 'Staff reference')
      await pw.getByRole('button', {name: /Sign out/}).click()
    }
    assert(!(await tab.dev.logs({levels: ['error']})).length, 'Browser errors')
  } finally {
    await viewport.reset()
    await tab.close()
  }
}
