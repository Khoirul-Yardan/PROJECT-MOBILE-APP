// Step 1 ticks itself once the icon is on Chrome's toolbar. Chrome has no
// event for that before version 130, so the page also asks again every second
// while it is visible.
const pinStep = document.getElementById('step-pin')
const showPinned = (pinned) => {
  document.body.classList.toggle('pinned', pinned)
  pinStep.classList.toggle('done', pinned)
}
const readPinned = () =>
  chrome.action
    .getUserSettings()
    .then((settings) => showPinned(settings.isOnToolbar))
    .catch(() => {})
if (globalThis.chrome?.action?.getUserSettings) {
  readPinned()
  chrome.action.onUserSettingsChanged?.addListener((settings) =>
    showPinned(settings.isOnToolbar)
  )
  setInterval(() => {
    if (document.visibilityState === 'visible') readPinned()
  }, 1000)
}

// Step 2 opens the user's site in a new tab, where a click on the icon opens
// the viewer. Chrome does not let the viewer run on its own pages or on the
// Web Store, so those get a message here instead of a dead click there.
// A dev server on the user's own machine or network mostly speaks plain
// http, so an address with no scheme gets http:// when its host is local.
// `hostname` comes from URL: lowercase, and IPv4 in dotted decimal.
const isLocal = (hostname) => {
  if (
    hostname === 'localhost' ||
    hostname.endsWith('.localhost') ||
    hostname === '[::1]' ||
    hostname === '0.0.0.0'
  )
    return true
  const ip = hostname.split('.').map(Number)
  if (ip.length !== 4 || ip.some((n) => !Number.isInteger(n))) return false
  const [a, b] = ip
  return (
    a === 127 ||
    a === 10 ||
    (a === 172 && b >= 16 && b <= 31) ||
    (a === 192 && b === 168)
  )
}

const toSiteUrl = (text) => {
  const value = text.trim()
  if (!value) return { error: 'Type an address, like localhost:3000.' }
  let url
  try {
    if (/^[a-z][a-z0-9+.-]*:\/\//i.test(value)) url = new URL(value)
    else {
      const { hostname } = new URL(`http://${value}`)
      url = new URL(`${isLocal(hostname) ? 'http' : 'https'}://${value}`)
    }
  } catch {
    return { error: 'Not a web address. Try localhost:3000.' }
  }
  if (
    (url.protocol !== 'http:' && url.protocol !== 'https:') ||
    !url.hostname
  ) {
    return { error: 'Use an http or https address.' }
  }
  if (
    url.hostname === 'chromewebstore.google.com' ||
    (url.hostname === 'chrome.google.com' &&
      url.pathname.startsWith('/webstore'))
  ) {
    return { error: 'Extensions cannot run on the Web Store.' }
  }
  return { url: url.href }
}

const form = document.getElementById('open')
const input = document.getElementById('site')
const note = document.getElementById('note')
const error = document.getElementById('site-error')
// The error line is a live region that stays in the page, so a screen reader
// reads each new message. It fades in over the "In the new tab" line; when it
// fades out, its text goes too, so nothing stale is left to read.
let clearing
const showError = (message) => {
  clearTimeout(clearing)
  if (message) error.textContent = message
  else if (note.classList.contains('failed'))
    clearing = setTimeout(() => (error.textContent = ''), 150)
  note.classList.toggle('failed', Boolean(message))
  input.setAttribute('aria-invalid', message ? 'true' : 'false')
}
form.addEventListener('submit', (event) => {
  event.preventDefault()
  const { url, error: message } = toSiteUrl(input.value)
  showError(message)
  if (!url) {
    input.focus()
    return
  }
  chrome.tabs.create({ url }).catch(() => window.open(url, '_blank'))
})
input.addEventListener('input', () => showError(''))

// The demo plays on its own, unless the user asked the system for less
// motion: then it waits, with controls, for a click on play. The Pause button
// (and a click on the video) stops and restarts it, since moving content that
// runs for more than 5 s needs a way to pause it.
const demo = document.getElementById('demo')
const toggle = document.getElementById('toggle')
const label = toggle.querySelector('span')

const show = () => {
  toggle.classList.toggle('paused', demo.paused)
  label.textContent = demo.paused ? 'Play' : 'Pause'
  toggle.setAttribute(
    'aria-label',
    demo.paused ? 'Play the demo video' : 'Pause the demo video'
  )
}
const flip = () => {
  if (demo.paused) demo.play().catch(() => {})
  else demo.pause()
}

toggle.addEventListener('click', flip)
demo.addEventListener('click', () => {
  // Native controls already pause on a click.
  if (!demo.controls) flip()
})
demo.addEventListener('play', show)
demo.addEventListener('pause', show)
show()
toggle.hidden = false

if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
  demo.controls = true
} else {
  demo.play().catch(() => {})
}
