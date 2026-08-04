import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const root = resolve(import.meta.dirname, '..')
const styles = readFileSync(resolve(root, 'src/styles.css'), 'utf8')
const app = readFileSync(resolve(root, 'src/App.vue'), 'utf8')

describe('layout scrolling behavior', () => {
  it('keeps sidebar dashboard and workspace as independent scroll containers', () => {
    expect(styles).toMatch(/html,\s*body,\s*#app\s*{[^}]*height:\s*100%[^}]*overflow:\s*hidden/s)
    expect(styles).toMatch(/\.app-shell\s*{[^}]*height:\s*100vh[^}]*overflow:\s*hidden/s)
    expect(styles).toMatch(/\.sidebar\s*{[^}]*height:\s*100vh/s)
    expect(styles).toMatch(/\.menu\s*{[^}]*overflow-y:\s*auto/s)
    expect(styles).toMatch(/\.workspace\s*{[^}]*height:\s*100vh[^}]*overflow-y:\s*auto/s)
  })

  it('resets only the right workspace scroll when switching modules', () => {
    expect(app).toContain('ref="workspaceRef"')
    expect(app).toContain('workspaceRef.value.scrollTop = 0')
    expect(app).not.toContain('window.scrollTo')
  })

  it('lets sidebar category headers collapse and expand their child pages', () => {
    expect(app).toContain('@click="toggleMenuGroup(group.category)"')
    expect(app).toContain(':aria-expanded="!isMenuGroupCollapsed(group.category)"')
    expect(app).toContain('v-if="collapsed || !isMenuGroupCollapsed(group.category)"')
    expect(app).toContain('function toggleMenuGroup(category)')
    expect(app).toContain('const collapsedMenuGroups = ref(new Set())')
  })
})
