import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const SCENE = 'scene.svg'
const EVERY_MS = 30_000

const tick = atom({ plugin: 'treespeak-backdrop', key: 'tick' } as const, 0, { shape: 'tick-1' })

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    try {
      await $.theme.set({ backdrop: { scene: 'treespeak', glass: { blur: 3, tint: '#1b1b1d', opacity: 0.35 } }, overrideColorScheme: 'dark' })
    } catch {
      // older builds take no backdrop scene
    }
    $.clock.every(EVERY_MS, () => update($, tick, n => n + 1))

    return next(e)
  })

  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    if (e.surface !== 'desktop' && e.surface !== 'mobile') {
      return next(e)
    }
    await read($, tick)
    const { Svg } = $.ui.resolve(e)
    let source: string
    try {
      source = await $.fs.read(`${$.plugin.root}/${SCENE}`)
    } catch {
      return next(e)
    }

    return <Svg source={source} alt="The repository as a tree: directories are limbs, files are leaves" />
  })
}
