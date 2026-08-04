import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const visualPanelSource = readFileSync(new URL('../src/components/VisualPanel.vue', import.meta.url), 'utf8')
const appSource = readFileSync(new URL('../src/App.vue', import.meta.url), 'utf8')
const mainSource = readFileSync(new URL('../src/main.js', import.meta.url), 'utf8')
const stylesSource = readFileSync(new URL('../src/styles.css', import.meta.url), 'utf8')
const linearLayoutSource = readFileSync(new URL('../src/linear-layout.css', import.meta.url), 'utf8')
const modulesSource = readFileSync(new URL('../src/data/modules.js', import.meta.url), 'utf8')

describe('animated visual loading', () => {
  it('remounts page visuals so value animations replay when switching pages', () => {
    expect(appSource).toContain('pageAnimationKey')
    expect(appSource).toContain('pageAnimationEpoch.value += 1')
    expect(appSource).toMatch(/<VisualPanel[^>]+:key="pageAnimationKey"/)
    expect(appSource).toMatch(/class="metric-grid(?:\s[^"]*)?"[^>]+:key="pageAnimationKey"/)
  })

  it('keeps product motion enabled when the host requests reduced motion', () => {
    expect(mainSource).toContain("classList.add('app-motion-enabled')")
    expect(linearLayoutSource).toContain(':root:not(.app-motion-enabled)')
  })

  it('animates horizontal value fills from zero to their data-driven width', () => {
    expect(visualPanelSource).toContain('value-fill')
    expect(appSource).toContain('value-fill')
    expect(stylesSource).toContain('@keyframes horizontalValueLoad')
    expect(stylesSource).toMatch(/\.value-fill[\s\S]*transform-origin:\s*left center/)
  })

  it('animates ring and conic percent graphics from zero to their target percentage', () => {
    expect(visualPanelSource).toContain('ring-value')
    expect(stylesSource).toContain('@property --ring-value')
    expect(stylesSource).toContain('@keyframes ringValueLoad')
    expect(stylesSource).toContain('@keyframes percentValueLoad')
  })

  it('draws SVG trend and line charts progressively', () => {
    expect(visualPanelSource).toContain('animated-line-chart')
    expect(stylesSource).toContain('@keyframes lineValueDraw')
    expect(stylesSource).toContain('@keyframes lineAreaReveal')
    expect(stylesSource).toContain('@keyframes lineDataPulse')
    expect(stylesSource).toMatch(/\.animated-line-chart[\s\S]*\.line-stroke[\s\S]*stroke-dashoffset/)
  })

  it('uses a slower data-loading rhythm across progress and chart animations', () => {
    expect(stylesSource).toContain('--data-load-duration: 2.4s')
    expect(stylesSource).toContain('--data-load-duration-long: 2.8s')
    expect(stylesSource).toMatch(/\.value-fill[\s\S]*animation:\s*horizontalValueLoad var\(--data-load-duration\)/)
    expect(stylesSource).toMatch(/\.animated-line-chart \.line-stroke[\s\S]*var\(--data-load-duration-long\)/)
    expect(visualPanelSource).toContain('animation: ringValueLoad 2.8s')
  })

  it('adds a compact animated technology-screen shell to the cockpit', () => {
    expect(visualPanelSource).toContain('cockpit-screen-header')
    expect(visualPanelSource).toContain('cockpit-live-strip')
    expect(visualPanelSource).toContain('cockpit-scan-line')
    expect(visualPanelSource).toContain('cockpit-status-footer')
    expect(visualPanelSource).toContain('cockpitTime')
    expect(visualPanelSource).toContain('core-orbit-stage')
    expect(visualPanelSource).toContain('orbit-wing')
    expect(visualPanelSource).toContain('core-ring-ticks')
    expect(visualPanelSource).not.toContain('core-metric-stack')
    expect(linearLayoutSource).toContain('@keyframes cockpitWingIn')
    expect(linearLayoutSource).toContain('@keyframes cockpitScan')
    expect(linearLayoutSource).toContain('@keyframes cockpitRegionIn')
    expect(linearLayoutSource).toContain('@keyframes cockpitCoreBreath')
    expect(linearLayoutSource).toContain('@keyframes cockpitPhotonOrbit')
    expect(linearLayoutSource).toContain('@keyframes cockpitWingSweep')
    expect(linearLayoutSource).toContain('@keyframes cockpitLinkPulse')
    expect(linearLayoutSource).toMatch(/\.linear-shell \.cockpit-workspace \.trend-card\s*{[^}]*min-height:\s*205px/s)
    expect(linearLayoutSource).toMatch(/\.linear-shell \.cockpit-screen-header\s*{[^}]*min-height:\s*62px/s)
  })

  it('adds hover readings and click-to-pin details to cockpit data', () => {
    expect(visualPanelSource).toContain("@mouseenter=\"setCockpitTrendFocus(panel, point, 'primary')\"")
    expect(visualPanelSource).toContain("trendLineDots(panel, panel.compareSeries)")
    expect(visualPanelSource).toContain('trend-point-tooltip')
    expect(visualPanelSource).toContain('cockpit-context-console')
    expect(visualPanelSource).toContain('@mouseenter="setCockpitKpiFocus(item, index)"')
    expect(visualPanelSource).toContain('@mouseenter="setCockpitChartFocus(chart, item, itemIndex)"')
    expect(visualPanelSource).toContain("@click=\"pinCockpitTrendFocus(panel, point, 'primary')\"")
    expect(visualPanelSource).toContain('@click="pinCockpitKpiFocus(item, index)"')
    expect(visualPanelSource).toContain('@click="pinCockpitChartFocus(chart, item, itemIndex)"')
    expect(visualPanelSource).toContain('cockpit-chart-detail')
    expect(visualPanelSource).toContain('function cockpitChartDatum')
    expect(visualPanelSource).toContain('function clearCockpitPins')
    expect(visualPanelSource).toContain('function clearCockpitTransient')
    expect(modulesSource).toContain("detail: '高镍正极残碱和固态界面阻抗是当前主要风险源。'")
    expect(modulesSource).toContain("detail: 'SEM占用92%、XRD占用81%，结构表征任务平均等待1.8天。'")
  })

  it('connects cockpit evidence and actions to the corresponding business pages', () => {
    expect(appSource).toMatch(/class="cockpit-fullscreen"[\s\S]*@navigate="selectModule"/)
    expect(visualPanelSource).toContain("'analyze-ai-workspace'")
    expect(visualPanelSource).toContain("'upload-data-file'")
    expect(visualPanelSource).toContain('function openCockpitModule')
    expect(visualPanelSource).toContain('cockpit-context-source')
    expect(visualPanelSource).toContain('cockpit-context-action')
    expect(visualPanelSource).toContain('cockpit-system-links')
    expect(visualPanelSource).toContain('cockpit-alert-link')
    expect(visualPanelSource).toContain('cockpit-chart-action')
    expect(modulesSource).toContain("moduleKey: 'equipment-booking'")
    expect(modulesSource).toContain("moduleKey: 'risk-alert'")
    expect(modulesSource).toContain("moduleKey: 'customer-samples'")
  })

  it('keeps cockpit trend points subdued until hover or selection', () => {
    expect(visualPanelSource).toContain('.mini-line-chart circle {')
    expect(visualPanelSource).toContain('opacity: 0.74;')
    expect(visualPanelSource).toContain('drop-shadow(0 0 2px rgba(62, 196, 209, 0.24))')
    expect(visualPanelSource).toContain('opacity: 0.76;')
    expect(visualPanelSource).toContain('drop-shadow(0 0 2px rgba(198, 162, 76, 0.22))')
    expect(visualPanelSource).toContain('r: 6px;')
    expect(visualPanelSource).toContain('drop-shadow(0 0 4px rgba(94, 214, 201, 0.52))')
  })

  it('replaces native SVG click frames with component focus states', () => {
    expect(visualPanelSource).toContain("svg [role='button']:focus")
    expect(visualPanelSource).toContain("svg [role='button']:focus-visible")
    expect(visualPanelSource).toContain('svg [tabindex]:focus-visible')
    expect(visualPanelSource).toContain("svg [role='button']:focus,")
    expect(visualPanelSource).toContain('outline: none;')
    expect(visualPanelSource).toContain('button.analysis-explorer-node:focus-visible')
    expect(visualPanelSource).toContain('button.data-explorer-node:focus-visible')
  })
})
