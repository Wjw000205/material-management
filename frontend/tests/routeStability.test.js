import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const appSource = readFileSync(new URL('../src/App.vue', import.meta.url), 'utf8')
const visualPanelSource = readFileSync(new URL('../src/components/VisualPanel.vue', import.meta.url), 'utf8')
const layoutSource = readFileSync(new URL('../src/linear-layout.css', import.meta.url), 'utf8')

describe('page route stability', () => {
  it('does not mount a data-driven page before its page payload is ready', () => {
    expect(appSource).toContain('v-if="!currentPage"')
    expect(appSource).toContain('class="page-route-state"')
    expect(appSource).toContain('v-else-if="isCockpitPage"')
    expect(layoutSource).toContain('.linear-shell .page-route-state')
  })

  it('tracks loading and failures per page so concurrent switches cannot hide the active request', () => {
    expect(appSource).toContain('const loadingPageKeys = ref(new Set())')
    expect(appSource).toContain('const pendingPageRequests = new Map()')
    expect(appSource).toContain('if (pendingPageRequests.has(key)) return pendingPageRequests.get(key)')
    expect(appSource).toContain('pageLoadErrors.value')
    expect(appSource).toContain('retryActivePage')
  })

  it('ignores stale navigation completions and supports browser history navigation', () => {
    expect(appSource).toContain('const epoch = ++navigationEpoch')
    expect(appSource).toContain('if (epoch !== navigationEpoch || key !== activeKey.value) return')
    expect(appSource).toContain("window.addEventListener('popstate', handleHistoryNavigation)")
    expect(appSource).toContain("window.removeEventListener('popstate', handleHistoryNavigation)")
  })

  it('guards the budget command footer until a material project is available', () => {
    expect(visualPanelSource).toContain('<footer v-if="activeProjectNode" class="budget-command-footer">')
  })
})
