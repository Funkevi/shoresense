// Interface matrix in an isolated headless Chrome. Usage: node matrix.mjs config.json
import { spawn } from 'node:child_process'
import { readFileSync, writeFileSync } from 'node:fs'
import { setTimeout as delay } from 'node:timers/promises'

const config = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const chrome = spawn('C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', [
  '--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + config.profile, '--no-first-run',
  '--no-default-browser-check', '--disable-gpu', '--disable-background-networking', '--disable-sync',
  '--disable-component-update', '--disable-breakpad', '--disable-extensions',
  '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
const endpoint = await new Promise((accept, reject) => {
  let text = ''
  chrome.stderr.on('data', chunk => {
    text += chunk
    const match = /DevTools listening on (ws:\S+)/.exec(text)
    if (match) accept(match[1])
  })
  chrome.on('exit', () => reject(new Error('Chrome closed early ' + text.slice(-300))))
  setTimeout(() => reject(new Error('Chrome did not start')), 30000).unref()
})
const ws = new WebSocket(endpoint)
await new Promise(accept => ws.addEventListener('open', accept, { once: true }))
const pending = new Map(), external = new Set(), failures = []
let sequence = 0, tab
const own = new URL(config.url)
ws.addEventListener('message', ({ data }) => {
  const message = JSON.parse(data)
  if (message.method === 'Network.requestWillBeSent') {
    const uri = new URL(message.params.request.url)
    if (uri.protocol.startsWith('http') && uri.origin !== own.origin) external.add(uri.origin)
  }
  const done = pending.get(message.id)
  if (done) { pending.delete(message.id); message.error ? done[1](new Error(message.error.message)) : done[0](message.result) }
})
const send = (method, params = {}, sessionId = tab) => new Promise((accept, reject) => {
  const id = ++sequence
  pending.set(id, [accept, reject])
  ws.send(JSON.stringify({ id, method, params, sessionId: sessionId ?? undefined }))
})
async function js(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 300))
  return r.result.value
}
async function until(expression, tries = 80) {
  for (let i = 0; i < tries; i++) { if (await js(expression).catch(() => false)) return true; await delay(100) }
  return false
}
const report = (ok, label, extra = '') => { console.log((ok ? 'PASS ' : 'FAIL ') + label + (extra ? ' | ' + extra : '')); if (!ok) failures.push(label) }
const KEYS = { Tab: 9, Escape: 27, Enter: 13, ArrowRight: 39, ArrowLeft: 37, ArrowDown: 40, ArrowUp: 38, Space: 32 }
async function press(key, modifiers = 0) {
  const base = { key: key === 'Space' ? ' ' : key, code: key, windowsVirtualKeyCode: KEYS[key], modifiers }
  const text = key === 'Enter' ? '\r' : key === 'Space' ? ' ' : undefined
  await send('Input.dispatchKeyEvent', { type: text ? 'keyDown' : 'rawKeyDown', text, ...base })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })
}
const theme = value => js(`(()=>{const s=document.getElementById('theme');s.value=${JSON.stringify(value)};s.dispatchEvent(new Event('change'))})()`)
const media = value => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value }] })
const size = (width, height, scale = 1) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: false })
const open = async () => { await send('Page.navigate', { url: config.url }); if (!await until(config.ready)) throw new Error('Page never became ready') }
const CONTRAST = `(()=>{
  const parse=c=>{const m=c.match(/[\\d.]+/g).map(Number);return [m[0],m[1],m[2],m[3]??1]}
  const lum=c=>[.2126,.7152,.0722].reduce((s,w,i)=>{const v=c[i]/255;return s+w*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)},0)
  const out=[];let n=0
  for(const e of document.querySelectorAll('body *')){
    if(e.closest('svg,script,style,option')||e.disabled||!e.checkVisibility({visibilityProperty:true}))continue
    const own=[...e.childNodes].some(t=>t.nodeType===3&&t.textContent.trim())
    if(!own&&!['SELECT','INPUT','TEXTAREA'].includes(e.tagName))continue
    if(e.tagName==='INPUT'&&['range','checkbox'].includes(e.type))continue
    let b=e,bg;while(b){bg=parse(getComputedStyle(b).backgroundColor);if(bg[3]===1)break;b=b.parentElement}
    if(!b)bg=[255,255,255,1]
    const s=getComputedStyle(e),a=lum(parse(s.color)),z=lum(bg),r=(Math.max(a,z)+.05)/(Math.min(a,z)+.05),px=parseFloat(s.fontSize)
    const need=px>=24||(px>=18.66&&+s.fontWeight>=700)?3:4.5;n++
    if(r<need)out.push(e.tagName+'#'+e.id+' '+r.toFixed(2)+' "'+e.textContent.trim().slice(0,30)+'"')
  }
  return {n,out}})()`
try {
  const page = (await send('Target.getTargets')).targetInfos.find(t => t.type === 'page')
  tab = (await send('Target.attachToTarget', { targetId: page.targetId, flatten: true })).sessionId
  for (const domain of ['Page', 'Runtime', 'Network', 'Accessibility']) await send(domain + '.enable')
  await size(1280, 900)
  await media('light')
  await open()
  const [system, light, dark] = config.themes || ['System', 'Light', 'Dark']
  for (const mode of [light, dark]) {
    await theme(mode); await delay(250)
    const { n, out } = await js(CONTRAST)
    if (process.env.MATRIX_SHOTS) writeFileSync(`${process.env.MATRIX_SHOTS}-${mode}.png`, Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64'))
    report(!out.length, `contrast ${mode}`, `${n} text elements ${out.slice(0, 6).join('; ')}`)
  }
  await theme(system)
  const shades = []
  for (const value of ['dark', 'light']) { await media(value); await delay(250); shades.push(await js('getComputedStyle(document.body).backgroundColor')) }
  report(shades[0] === 'rgb(7, 26, 51)' && shades[1] === 'rgb(255, 255, 255)', 'open page follows device light/dark change', shades.join(' then '))

  const { nodes } = await send('Accessibility.getFullAXTree')
  const roles = ['button', 'combobox', 'textbox', 'searchbox', 'slider', 'checkbox', 'link', 'image', 'img']
  const unnamed = nodes.filter(x => !x.ignored && roles.includes(x.role?.value) && !x.name?.value?.trim())
  report(!unnamed.length, 'controls and images have accessible names', unnamed.map(x => x.role.value).join(','))

  await js(`window.tabbable=[...document.querySelectorAll('a[href],button,select,input,textarea,summary,[tabindex="0"]')].filter(e=>!e.disabled&&e.checkVisibility({visibilityProperty:true}));document.activeElement.blur();scrollTo(0,0)`)
  const total = await js('tabbable.length'), seen = new Map()
  for (let i = 0; i < total * 2 + 6 && seen.size < total; i++) {
    await press('Tab')
    const at = await js(`(()=>{const e=document.activeElement,i=tabbable.indexOf(e),s=getComputedStyle(e);return [i,(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2)||s.boxShadow!=='none',e.tagName+'#'+e.id+' '+(e.textContent||'').trim().slice(0,18)]})()`)
    if (at[0] >= 0) seen.set(at[0], at)
  }
  const missed = await js(`tabbable.map((e,i)=>[i,e.tagName+'#'+e.id]).filter(([i])=>!${JSON.stringify([...seen.keys()])}.includes(i)).map(x=>x[1])`)
  report(!missed.length, 'Tab reaches every control', `${seen.size}/${total} ${missed.join(',')}`)
  const dim = [...seen.values()].filter(x => !x[1]).map(x => x[2])
  report(!dim.length, 'visible focus outline on every control', dim.slice(0, 8).join('; '))

  for (const [label, w, h, scale] of [['360 px', 360, 780, 1], ['125% scale', 1024, 720, 1.25], ['150% scale', 853, 600, 1.5], ['200% scale', 640, 450, 2]]) {
    await size(w, h, scale); await delay(250)
    const over = await js(`(()=>{const w=innerWidth;return document.documentElement.scrollWidth<=w?'':document.documentElement.scrollWidth+'>'+w+' '+[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>w+1).slice(0,3).map(e=>e.tagName+'#'+e.id)})()`)
    report(!over, 'no sideways scrolling at ' + label, over)
  }
  await size(360, 780); await delay(200)
  const tiny = await js(`[...document.querySelectorAll('a[href],button,select,input,textarea,summary')].filter(e=>!e.disabled&&e.checkVisibility({visibilityProperty:true})).map(e=>{const r=(e.type==='checkbox'?e.closest('label')||e:e).getBoundingClientRect();return [Math.round(Math.min(r.width,r.height)),e.tagName+'#'+e.id]}).sort((a,b)=>a[0]-b[0])`)
  report(tiny[0][0] >= 24, 'touch targets are at least 24 px', 'smallest ' + tiny[0].join(' '))
  await size(1280, 900)
  for (const step of config.steps || []) {
    if (step.offline !== undefined) await send('Network.emulateNetworkConditions', { offline: step.offline, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
    if (step.reload) await open()
    if (step.do) await js(step.do)
    for (const key of step.keys || []) { await press(key); await delay(60) }
    if (step.type) await send('Input.insertText', { text: step.type })
    if (step.expect) { const ok = await until(step.expect, step.tries || 50); report(ok, step.label, ok ? '' : String(await js(step.show || "''").catch(e => e.message))) }
  }
  await send('Page.addScriptToEvaluateOnNewDocument', { source: "Object.defineProperty(window,'localStorage',{get(){throw Error('Storage unavailable')}})" })
  await open()
  await theme(dark); await delay(300)
  report(await js("getComputedStyle(document.body).backgroundColor==='rgb(7, 26, 51)'"), 'works with browser storage blocked')
  report(!external.size, 'no outside network requests', [...external].join(','))
  await send('Browser.close', {}, null).catch(() => {})
} catch (error) { report(false, 'run completed', error.message) }
finally { ws.close(); setTimeout(() => chrome.kill(), 1500) }
process.exitCode = failures.length ? 1 : 0
