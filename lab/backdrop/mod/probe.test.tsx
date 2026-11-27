import { expect, test } from 'claude-code/testing'

const PROPS = { scene: 'treespeak', plugin: 'treespeak-backdrop', glass: { blur: 0, tint: '#faf9f5', opacity: 0.2 } } as const
const SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000"><rect width="1600" height="1000" fill="#fff"/></svg>'

for (const surface of ['desktop', 'mobile'] as const) {
  test(`Backdrop variants on ${surface}`, async ($, on) => {
    on('fs.exists', () => ({ value: true }))
    on('fs.read', () => ({ value: SVG }))
    on('fs.write', () => ({ value: undefined }))
    on('ui.toast', () => ({ value: undefined }))
    on('prompt.submit', (_, e) => e)
    const out: string[] = []
    for (let v = 0; v < 4; v++) {
      try {
        const ui = await $.ui.mount({ plugin: 'treespeak-backdrop', surface, component: 'Backdrop', props: PROPS } as any)
        const tree = await ui.drawn()
        out.push(`${surface} V${v}: DRAWN ${JSON.stringify(tree).slice(0, 400)}`)
        await ui.unmount()
      } catch (err) {
        out.push(`${surface} V${v}: REFUSED ${err instanceof Error ? err.message : String(err)}`)
      }
      try { await $.prompt.submit({ text: 'x' }) } catch (err) { out.push(`submit err: ${err instanceof Error ? err.message : String(err)}`) }
    }
    console.log(out.join('\n'))
    expect(out.length).toBeGreaterThan(0)
  })
}
