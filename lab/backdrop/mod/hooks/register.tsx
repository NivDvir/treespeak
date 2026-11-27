import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const SCENE = 'scene.svg'
const VEIL = { backgroundColor: '#faf9f5e0', radius: 12, paddingX: 12, paddingY: 6, shadow: { x: 0, y: 0, blur: 14, color: '#faf9f5cc' } } as const
const EVERY_MS = 30_000
let warned = false
const LOG = 'backdrop.log'
const lines: string[] = []
const seen = new Set<string>()

async function trace($: { plugin: { root: string }; fs: { write(path: string, text: string): Promise<unknown> } }, line: string) {
  lines.push(`${new Date().toISOString()} ${line}`)
  try {
    await $.fs.write(`${$.plugin.root}/${LOG}`, lines.join('\n') + '\n')
  } catch {}
}

const STALE_MS = 30 * 60_000
const PYTHON = '/opt/homebrew/bin/python3'

type Host = {
  plugin: { root: string }
  fs: { stat(path: string): Promise<{ mtimeMs: number }>; write(path: string, text: string): Promise<unknown> }
  process: {
    run(argv: readonly string[], init?: { cwd?: string; timeoutMs?: number }): Promise<{ exitCode: number | null; stdout: string; stderr: string }>
  }
}

async function refresh($: Host) {
  try {
    const scene = `${$.plugin.root}/${SCENE}`
    const stat = await $.fs.stat(scene)
    if (Date.now() - stat.mtimeMs < STALE_MS) return
    const repo = `${$.plugin.root}/../../..`
    const run = await $.process.run(
      [PYTHON, `${repo}/lab/backdrop/capture.py`, repo, '--center', '0.9', '--install', scene],
      { cwd: repo, timeoutMs: 300_000 },
    )
    await trace($, `refresh exit ${run.exitCode}: ${run.stdout.trim().split('\n').slice(-1)[0] ?? ''}${run.exitCode ? ' ' + run.stderr.slice(-300) : ''}`)
  } catch (err) {
    await trace($, `refresh failed: ${err instanceof Error ? err.message : String(err)}`)
  }
}

const tick = atom({ plugin: 'treespeak-backdrop', key: 'tick' } as const, 0, { shape: 'tick-1' })
const flip = atom({ plugin: 'treespeak-backdrop', key: 'flip' } as const, 0, { shape: 'flip-1' })

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const look = { backdrop: { scene: 'treespeak', glass: { blur: 0, tint: '#faf9f5', opacity: 0.2 } } } as const
    try {
      let set
      try {
        set = await $.theme.set({ ...look, style: { AssistantMessage: VEIL, ToolUse: VEIL } })
      } catch (err) {
        await trace($, `session.start style refused, backdrop alone: ${err instanceof Error ? err.message : String(err)}`)
        set = await $.theme.set(look)
      }
      const said = set.isDrawn ? 'treespeak-backdrop: backdrop set' : `treespeak-backdrop: not drawn: ${set.reason}`
      $.ui.toast(said)
      await trace($, `session.start ${said}`)
    } catch (err) {
      const said = `treespeak-backdrop: theme.set failed: ${err instanceof Error ? err.message : String(err)}`
      $.ui.toast(said)
      await trace($, `session.start ${said}`)
    }
    $.clock.every(EVERY_MS, () => update($, tick, n => n + 1))
    void refresh($)
    $.clock.every(15_000, async () => {
      try {
        if (await $.fs.exists(`${$.plugin.root}/probe`)) await update($, flip, n => n + 1)
      } catch {}
    })

    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    try {
      if (await $.fs.exists(`${$.plugin.root}/probe`)) await update($, flip, n => n + 1)
    } catch {}
    return next(e)
  })

  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    if (!seen.has(e.surface)) {
      seen.add(e.surface)
      await trace($, `ui.render Backdrop asked on ${e.surface}`)
      if (e.surface === 'desktop') $.ui.toast('treespeak-backdrop: the desktop asked for the tree')
    }
    if (e.surface !== 'desktop') {
      return next(e)
    }
    await read($, tick)
    const { Svg, Box } = $.ui.resolve(e)
    if (await $.fs.exists(`${$.plugin.root}/probe`)) {
      try {
        const n = await read($, flip)
        const v = n % 5
        if (v === 4) {
          await trace($, 'probe on, variant V4, the known scene alone')
          return <Svg source={await $.fs.read(`${$.plugin.root}/${SCENE}`)} alt="The repository as a tree" />
        }
        const top = Math.floor(n / 4) % 2 === 0 ? 'probe-b.svg' : 'probe-b2.svg'
        const [a0, b] = await Promise.all([$.fs.read(`${$.plugin.root}/probe-a.svg`), $.fs.read(`${$.plugin.root}/${top}`)])
        const a = a0.replace('</svg>', `<text x="800" y="960" font-size="72" text-anchor="middle" fill="#0050c8">V${v}</text></svg>`)
        await trace($, `probe on, variant V${v}, ${top} over probe-a.svg`)
        if (v === 0) return <Svg source={a} alt="Probe layer A" />
        if (v === 1) {
          return (
            <Box>
              <Svg source={a} alt="Probe layer A" />
              <Box position="absolute" top={0} left={0} right={0} bottom={0}>
                <Svg source={b} alt="Probe layer B" />
              </Box>
            </Box>
          )
        }
        if (v === 2) {
          return (
            <Box>
              <Svg source={a} alt="Probe layer A" />
              <Svg source={b} alt="Probe layer B" />
            </Box>
          )
        }
        return (
          <>
            <Svg source={a} alt="Probe layer A" />
            <Box position="absolute" top={0} left={0} right={0} bottom={0}>
              <Svg source={b} alt="Probe layer B" />
            </Box>
          </>
        )
      } catch (err) {
        await trace($, `probe error: ${err instanceof Error ? err.message : String(err)}`)
        return next(e)
      }
    }
    let source: string
    try {
      source = await $.fs.read(`${$.plugin.root}/${SCENE}`)
    } catch (err) {
      if (!warned) $.ui.toast(`treespeak-backdrop: cannot read ${SCENE}: ${err instanceof Error ? err.message : String(err)}`)
      warned = true
      await trace($, `cannot read ${SCENE}: ${err instanceof Error ? err.message : String(err)}`)
      return next(e)
    }

    return <Svg source={source} alt="The repository as a tree: directories are limbs, files are leaves" />
  })
}
