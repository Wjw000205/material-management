import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const root = resolve(import.meta.dirname, '..')
const app = readFileSync(resolve(root, 'src/App.vue'), 'utf8')
const visualPanel = readFileSync(resolve(root, 'src/components/VisualPanel.vue'), 'utf8')
const main = readFileSync(resolve(root, 'src/main.js'), 'utf8')
const layout = readFileSync(resolve(root, 'src/linear-layout.css'), 'utf8')

describe('continuous workspace layout', () => {
  it('loads the linear layout after the legacy component styles', () => {
    expect(main.indexOf("import './linear-layout.css'")).toBeGreaterThan(main.indexOf("import './styles.css'"))
    expect(app).toContain('class="app-shell linear-shell"')
    expect(visualPanel).toContain('class="panel visual-panel analysis-workspace"')
    expect(app).toContain("'cockpit-shell': isCockpitPage")
  })

  it('flattens structural surfaces into ruled workspace sections', () => {
    expect(layout).toMatch(/\.linear-shell \.workspace-header,[\s\S]*border-bottom:\s*1px solid var\(--shell-line\)/)
    expect(layout).toMatch(/\.linear-shell \.operation-launcher,[\s\S]*border-radius:\s*0;[\s\S]*box-shadow:\s*none/)
    expect(layout).toMatch(/\.linear-shell \.analysis-workspace \.special-card,[\s\S]*border-radius:\s*0;[\s\S]*box-shadow:\s*none/)
    expect(layout).toContain('.linear-shell .process-timeline')
  })

  it('keeps narrow viewports usable without a fixed desktop canvas', () => {
    expect(layout).toMatch(/body\s*{[^}]*min-width:\s*0/s)
    expect(layout).toContain('@media (max-width: 1100px)')
    expect(layout).toContain('@media (max-width: 720px)')
    expect(layout).toMatch(/\.linear-shell \.workbench-page-grid,[\s\S]*grid-template-columns:\s*1fr/)
  })

  it('uses a calm, readable AI work surface below the dark application header', () => {
    expect(visualPanel).toMatch(/\.special-view-tabs\s*{[^}]*background:\s*#f8fbfc/s)
    expect(layout).toMatch(/\.ai-command-workflow > header\s*{[^}]*color:\s*#1d3c38;[^}]*background:\s*#e8f0ee/s)
    expect(layout).not.toContain('border-left: 5px solid #d86282')
  })

  it('keeps process-family headings readable on their light work surface', () => {
    expect(visualPanel).toMatch(/\.special-view-identity strong\s*{[^}]*color:\s*#263e4d/s)
    expect(visualPanel).toContain('activeSpecialRenderer')
  })

  it('brings the specialized interaction station into the first viewport', () => {
    expect(app).toContain("'compact-special-page': isSpecializedPage")
    expect(layout).toMatch(/\.compact-special-page \.topbar\s*{[^}]*min-height:\s*94px/s)
    expect(layout).toMatch(/\.compact-special-page \.metric-card\s*{[^}]*min-height:\s*68px/s)
    expect(layout).toMatch(/\.compact-special-page \.operation-launcher\s*{[^}]*min-height:\s*58px/s)
  })

  it('renders the selected research object as a flat material-lineage strip', () => {
    expect(layout).toMatch(/\.research-context-bar\s*{[^}]*grid-template-columns:[^}]*border-bottom:/s)
    expect(layout).toContain('.research-context-routes button.active::after')
    expect(layout).toContain('.linear-shell .research-object-workspace')
    expect(layout).toContain('.linear-shell .research-lineage-track')
    expect(layout).toContain('.linear-shell .research-property-list')
    expect(layout).toContain('.linear-shell .research-evidence-list')
    expect(layout).toContain('.linear-shell .material-comparison-workspace')
    expect(layout).toContain('.linear-shell .comparison-score-view')
    expect(layout).toContain('.linear-shell .comparison-matrix-row')
    expect(layout).toMatch(/@media \(max-width: 720px\)[\s\S]*\.research-context-routes\s*{[^}]*overflow-x:\s*auto/s)
  })

  it('keeps material context and lineage controls above the readable text floor', () => {
    expect(layout).toMatch(/\.research-context-identity > div > span\s*{[^}]*font-size:\s*12px/s)
    expect(layout).toMatch(/\.research-context-meta strong\s*{[^}]*font-size:\s*13px/s)
    expect(layout).toMatch(/\.research-object-workspace-head > nav button\s*{[^}]*font-size:\s*13px/s)
    expect(layout).toMatch(/\.research-lineage-track strong\s*{[^}]*font-size:\s*13px/s)
    expect(layout).toMatch(/\.research-property-list button strong\s*{[^}]*font-size:\s*13px/s)
    expect(layout).toMatch(/\.research-object-actions button\s*{[^}]*font-size:\s*12px/s)
  })

  it('keeps the shared business-operation tabs and summaries readable', () => {
    expect(layout).toMatch(/\.operation-tabs button span\s*{[^}]*font-size:\s*12px/s)
    expect(layout).toMatch(/\.operation-tabs button \.operation-tab-status\s*{[^}]*font-size:\s*12px/s)
    expect(layout).toMatch(/\.operation-mode-summary span,[\s\S]*?\.operation-mode-summary em\s*{[^}]*font-size:\s*13px/s)
    expect(layout).toMatch(/\.operation-mode-summary strong\s*{[^}]*font-size:\s*16px/s)
  })

  it('joins the cockpit to its navigation without a light workspace gutter', () => {
    expect(layout).toMatch(/\.linear-shell\.cockpit-shell \.cockpit-workspace\s*{[^}]*padding:\s*0;[^}]*background:\s*#061115/s)
    expect(layout).toMatch(/\.linear-shell\.cockpit-shell \.sidebar\s*{[^}]*#071817[^}]*#061312/s)
  })

  it('uses a material lattice brand mark without product-count tags', () => {
    expect(app).toContain('<MaterialLattice />')
    expect(app).not.toContain('class="brand-tags"')
    expect(app).not.toContain('{{ pageCount }}页')
  })
})
