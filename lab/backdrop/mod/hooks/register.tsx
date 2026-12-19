import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'
import { PAGE_SHA, scene } from './page.gen'

const VEIL = { backgroundColor: '#faf9f5e0', radius: 12, paddingX: 12, paddingY: 6, shadow: { x: 0, y: 0, blur: 14, color: '#faf9f5cc' } } as const
const LOOK = { backdrop: { scene: 'treespeak', glass: { blur: 0, tint: '#faf9f5', opacity: 0.2 } } } as const
const ALT = 'The repository as a tree: directories are limbs, files are leaves'
const AGAIN_MS = 10 * 60_000
const STEP_MS = 60_000

type Host = EngineInterface

const shown = atom({ plugin: 'treespeak-backdrop', key: 'shown' } as const, 0, { shape: 'shown-1' })
let cwd: string | null = null
let text: string | null = null
let nothing = false
let running = false
let finished = 0
let told = false
let tools: Promise<{ python: string | null; deno: string | null }> | null = null

function fail($: Host, why: string) {
  if (!told) $.ui.toast(`treespeak-backdrop: ${why}`)
  told = true
}

async function first($: Host, candidates: readonly string[]) {
  for (const exe of candidates) {
    try {
      if ((await $.process.run([exe, '--version'], { timeoutMs: STEP_MS })).exitCode === 0) return exe
    } catch {}
  }
  return null
}

function resolve($: Host) {
  tools ??= (async () => {
    const home = await $.env.get('HOME')
    const python = await first($, ['python3', '/opt/homebrew/bin/python3', '/usr/local/bin/python3', '/usr/bin/python3'])
    const deno = await first($, ['deno', '/opt/homebrew/bin/deno', '/usr/local/bin/deno', ...(home ? [`${home}/.deno/bin/deno`] : [])])
    return { python, deno }
  })()
  return tools
}

async function drawn($: Host, deno: string | null, at: string, got: { snapshot: unknown; placement: unknown }) {
  if (deno) {
    try {
      const out = await $.process.run([deno, 'run', `${$.plugin.root}/../draw.mjs`, '-', '-'],
        { cwd: at, stdin: JSON.stringify({ snapshot: got.snapshot, dark: true, placement: got.placement }), timeoutMs: STEP_MS })
      if (out.exitCode === 0 && out.stdout.trim()) return out.stdout
    } catch {}
  }
  return JSON.stringify(scene(got.snapshot, { dark: true, placement: got.placement }))
}

async function refresh($: Host, at: string) {
  if (running || nothing) return
  running = true
  try {
    const { python, deno } = await resolve($)
    if (!python) {
      nothing = true
      fail($, 'no python3 found, nothing to draw')
      return
    }
    const script = `${$.plugin.root}/../scene.py`
    const snap = await $.process.run([python, script, 'snap', at], { cwd: at, timeoutMs: STEP_MS })
    if (snap.exitCode !== 0) {
      nothing = true
      if (snap.exitCode !== 3) fail($, `scene.py snap failed: ${snap.stderr.trim().split('\n').slice(-1)[0] ?? ''}`)
      return
    }
    const got = JSON.parse(snap.stdout)
    if (got.page_sha !== PAGE_SHA) {
      nothing = true
      fail($, 'the page changed; rebuild the backdrop module (python3 lab/backdrop/build.py)')
      return
    }
    const kept = await $.process.run([python, script, 'store', got.dir], { cwd: at, stdin: await drawn($, deno, at, got), timeoutMs: STEP_MS })
    if (kept.exitCode !== 0) {
      fail($, `storing the scene failed: ${kept.stderr.trim().split('\n').slice(-1)[0] ?? ''}`)
      return
    }
    const report = JSON.parse(kept.stdout)
    if (report.problems.length) return
    const svg = await $.fs.read(report.path)
    await $.store.set(`scene:${at}`, report.path)
    if (svg !== text) {
      text = svg
      await update($, shown, n => n + 1)
    }
  } catch (err) {
    fail($, `refresh failed: ${err instanceof Error ? err.message : String(err)}`)
  } finally {
    running = false
    finished = Date.now()
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    cwd = e.cwd
    try {
      try {
        await $.theme.set({ ...LOOK, style: { AssistantMessage: VEIL, ToolUse: VEIL } })
      } catch {
        await $.theme.set(LOOK)
      }
    } catch (err) {
      fail($, `theme.set failed: ${err instanceof Error ? err.message : String(err)}`)
    }
    void refresh($, e.cwd)
    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    if (cwd && !running && Date.now() - finished > AGAIN_MS) void refresh($, cwd)
    return next(e)
  })

  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    if (e.surface !== 'desktop') return next(e)
    await read($, shown)
    const { Svg } = $.ui.resolve(e)
    if (text) return <Svg source={text} alt={ALT} />
    try {
      const at = cwd ?? (await $.session.cwd())
      const path = await $.store.get(`scene:${at}`)
      if (typeof path === 'string') {
        const cached = await $.fs.read(path)
        if (cached.trimEnd().endsWith('</svg>')) return <Svg source={cached} alt={ALT} />
      }
    } catch {}
    return next(e)
  })
}
