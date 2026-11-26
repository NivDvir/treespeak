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

const tick = atom({ plugin: 'treespeak-backdrop', key: 'tick' } as const, 0, { shape: 'tick-1' })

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

    return next(e)
  })

  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    if (!seen.has(e.surface)) {
      seen.add(e.surface)
      await trace($, `ui.render Backdrop asked on ${e.surface}`)
      if (e.surface === 'desktop') $.ui.toast('treespeak-backdrop: the desktop asked for the tree')
    }
    if (e.surface !== 'desktop' && e.surface !== 'mobile') {
      return next(e)
    }
    await read($, tick)
    const { Svg } = $.ui.resolve(e)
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
