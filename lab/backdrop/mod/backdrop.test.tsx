import { expect, test } from 'claude-code/testing'
import type { On } from 'claude-code'
import { PAGE_SHA } from './hooks/page.gen'

const BACKDROP = { plugin: 'treespeak-backdrop', component: 'Backdrop', props: { scene: 'treespeak', plugin: 'treespeak-backdrop', glass: { blur: 0, tint: '#faf9f5', opacity: 0.2 } } } as const
const FILE = (p: string, ln: number) => ({ p, s: 'M', t: 1795000000, n: 1, m: '', mt: 1795000000, ln, ln0: ln - 3, ch: 2, kind: 'authored' })
const SNAPSHOT = {
  generated: 1795000100, start: 1794000000, tracked: 3, start_tracked: 3, changed: 3, name: 'fixture',
  files: [FILE('src/a.py', 120), FILE('src/b.ts', 60), FILE('README.md', 30)], cfg: { leaf_cap: 24, warn_lines: 400 },
}
const SCENE = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 1000'><g opacity='0.9'></g></svg>"
const DENO_OUT = '{"list":{"width":1600,"height":1000,"items":[],"clips":{}},"W":1600,"H":1000,"middle":800,"placement":null}'

function engine(on: On, { deno = true, snapExit = 0, gate = Promise.resolve() } = {}) {
  const seen = { runs: [] as string[][], stdin: '', stored: false, toasts: [] as string[] }
  on('theme.set', () => ({ value: { isDrawn: true } }))
  on('ui.toast', (_, e) => { seen.toasts.push(String(e.text)); return { value: undefined } })
  on('env.get', () => ({ value: '/home/someone' }))
  on('store.get', () => ({ value: undefined }))
  on('store.set', () => { seen.stored = true; return { value: undefined } })
  on('fs.read', () => ({ value: SCENE }))
  on('process.run', async (_, e) => {
    const argv = [...e.argv]
    seen.runs.push(argv)
    const ok = (stdout: string) => ({ value: { exitCode: 0, stderr: '', stdout } })
    if (argv[1] === '--version') {
      if (argv[0] === 'python3') return ok('Python 3.14.7')
      if (deno && argv[0] === '/opt/homebrew/bin/deno') return ok('deno 2.7.2')
      throw new Error('not found')
    }
    await gate
    if (argv[2] === 'snap') {
      if (snapExit) return { value: { exitCode: snapExit, stdout: '', stderr: 'Traceback\nOSError: the disk said no' } }
      return ok(JSON.stringify({ root: '/r', id: 'r-1', dir: '/s/backdrop', page_sha: PAGE_SHA, placement: null, snapshot: SNAPSHOT }))
    }
    if (argv[1] === 'run') return ok(DENO_OUT)
    seen.stdin = e.init?.stdin ?? ''
    return ok(JSON.stringify({ changed: true, path: '/s/backdrop/scene.svg', escaped: 99, recorded: 9, kept: 9, problems: [] }))
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => e)
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  return seen
}

async function settled(seen: { runs: string[][] }, done: () => boolean) {
  for (let i = 0; i < 300 && !done(); i++) await new Promise(ok => setTimeout(ok, 10))
}

test('the backdrop is the engine\'s until the refresh lands, then the drawn scene', async ($, on) => {
  let release = () => {}
  const seen = engine(on, { gate: new Promise<void>(ok => { release = ok }) })
  const t0 = Date.now()
  await $.session.start({ cwd: '/r', surface: 'desktop', isInteractive: true })
  console.log(`session.start returned after ${Date.now() - t0} ms`)

  const before = await $.ui.mount({ ...BACKDROP, surface: 'desktop' })
  expect(JSON.stringify(await before.drawn())).toContain('engine')
  await before.unmount()

  release()
  await settled(seen, () => seen.stored)
  expect(seen.stored).toBe(true)

  const after = await $.ui.mount({ ...BACKDROP, surface: 'desktop' })
  const tree = JSON.stringify(await after.drawn())
  expect(tree).toContain('Svg')
  expect(tree).toContain('directories are limbs')
  await after.unmount()

  const mobile = await $.ui.mount({ ...BACKDROP, surface: 'mobile' })
  expect(JSON.stringify(await mobile.drawn())).toContain('engine')
  await mobile.unmount()
})

test('with deno answering, its output is what reaches store', async ($, on) => {
  const seen = engine(on, { deno: true })
  await $.session.start({ cwd: '/r', surface: 'desktop', isInteractive: true })
  await settled(seen, () => seen.stored)
  const run = seen.runs.find(r => r[1] === 'run')
  expect(run?.[0]).toBe('/opt/homebrew/bin/deno')
  expect(run?.slice(1)).toEqual(['run', run?.[2] ?? '', '-', '-'])
  expect(run?.[2]).toMatch(/\/\.\.\/draw\.mjs$/)
  expect(seen.stdin).toBe(DENO_OUT)
  expect(seen.toasts).toEqual([])
})

test('with no deno answering, the engine draw reaches store', async ($, on) => {
  const seen = engine(on, { deno: false })
  await $.session.start({ cwd: '/r', surface: 'desktop', isInteractive: true })
  await settled(seen, () => seen.stored)
  expect(seen.runs.some(r => r[1] === 'run')).toBe(false)
  expect(seen.runs.filter(r => r[1] === '--version').map(r => r[0])).toContain('/home/someone/.deno/bin/deno')
  const drawn = JSON.parse(seen.stdin)
  expect(drawn.W).toBe(1600)
  expect(drawn.list.items.length).toBeGreaterThan(0)
})

test('a snap that fails toasts once and is not retried', async ($, on) => {
  const seen = engine(on, { snapExit: 1 })
  await $.session.start({ cwd: '/r', surface: 'desktop', isInteractive: true })
  await settled(seen, () => seen.toasts.length > 0)
  await $.prompt.submit({ text: 'go on' }).catch(() => {})
  await new Promise(ok => setTimeout(ok, 50))
  expect(seen.toasts.length).toBe(1)
  expect(seen.toasts[0]).toContain('the disk said no')
  expect(seen.runs.filter(r => r[2] === 'snap').length).toBe(1)
  expect(seen.runs.some(r => r[2] === 'store')).toBe(false)
})

test('a snap that finds nothing to draw is silent', async ($, on) => {
  const seen = engine(on, { snapExit: 3 })
  await $.session.start({ cwd: '/r', surface: 'desktop', isInteractive: true })
  await settled(seen, () => seen.runs.some(r => r[2] === 'snap'))
  await new Promise(ok => setTimeout(ok, 50))
  expect(seen.toasts).toEqual([])
  expect(seen.runs.some(r => r[2] === 'store')).toBe(false)
})
