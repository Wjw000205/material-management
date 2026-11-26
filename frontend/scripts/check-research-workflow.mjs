import assert from 'node:assert/strict'
import { chromium } from 'playwright'

const base = process.env.FRONTEND_URL || 'http://127.0.0.1:15173'
const user = process.env.WORKFLOW_USER
const other = process.env.WORKFLOW_OTHER_USER
const password = process.env.WORKFLOW_TEST_PASSWORD
if (!user || !other || !password) throw new Error('Set WORKFLOW_USER, WORKFLOW_OTHER_USER, and WORKFLOW_TEST_PASSWORD for the isolated test database.')

const prefix = '验收-' + Date.now()
const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1440, height: 950 } })
const pageErrors = []
page.on('pageerror', (error) => pageErrors.push(error.message))
const button = (name) => page.getByRole('button', { name, exact: true })
const tab = (name) => page.getByRole('tab', { name, exact: true })

async function login(name) {
  await page.getByLabel('账号').fill(name)
  await page.getByLabel('密码').fill(password)
  await button('登录系统').click()
  await page.locator('.rd-head').waitFor()
}

async function create(kind, title, label, fields = {}) {
  await button('登记研发对象').click()
  await page.getByLabel('办理类型').selectOption(kind)
  await page.getByLabel('名称', { exact: true }).fill(title)
  for (const [field, value] of Object.entries(fields)) {
    const input = page.getByLabel(field, { exact: true })
    if (await input.evaluate((node) => node.tagName === 'SELECT')) await input.selectOption(value)
    else await input.fill(value)
  }
  const saved = page.waitForResponse((response) => response.url().endsWith('/research/objects') && response.request().method() === 'POST')
  await button('保存' + label).click()
  const response = await saved
  assert.equal(response.status(), 201, await response.text())
  const row = await response.json()
  await page.getByRole('heading', { name: title + ' · 当前版本 1' }).waitFor()
  return row
}

try {
  await page.goto(base)
  await login(user)
  const project = await create('project', prefix + '项目', '项目', { 材料体系: '氧化物' })
  const material = await create('material', prefix + '材料', '材料', { 材料体系: '氧化物' })
  const formula = await create('formula', prefix + '配方', '配方版本', {
    配方名称: '氧化物', '组成配比（JSON）': '{"Li":7,"La":3,"Zr":2}',
  })
  const batch = await create('batch', prefix + '批次', '批次', { 制备日期: '2026-11-26' })
  const sample = await create('sample', prefix + '样品', '样品')
  assert.equal(sample.parent_id, batch.id)
  assert.equal(batch.parent_id, formula.id)
  assert.equal(formula.parent_id, material.id)
  assert.equal(material.parent_id, project.id)

  await button('为此样品导入').click()
  await page.locator('input[type=file]').setInputFiles({
    name: 'e2e.csv', mimeType: 'text/csv', buffer: Buffer.from('time,value,ref\n1,10,1\n2,,2\n10,30,3'),
  })
  await button('上传并解析').click()
  const mapping = page.locator('.rd-import-form')
  await mapping.getByLabel('样品编号').fill(sample.id)
  await mapping.getByLabel('数据列').selectOption('value')
  await mapping.getByLabel('指标名称').fill('电导率')
  await mapping.getByLabel('原单位').fill('mS/cm')
  await mapping.getByLabel('目标单位').fill('mS/cm')
  await mapping.getByLabel('每行必填').uncheck()
  await button('增加指标').click()
  await mapping.getByLabel('数据列').nth(1).selectOption('ref')
  await mapping.getByLabel('指标名称').nth(1).fill('参考')
  await mapping.getByLabel('原单位').nth(1).fill('1')
  await mapping.getByLabel('目标单位').nth(1).fill('1')
  await button('校验映射').click()
  const imported = page.waitForResponse((response) => response.url().endsWith('/imports') && response.request().method() === 'POST')
  await button('确认导入').click()
  const response = await imported
  assert.equal(response.status(), 200, await response.text())
  await page.getByText('正式导入已完成', { exact: false }).waitFor()
  await page.getByText('测试数据已导入', { exact: false }).waitFor()
  await tab('研发对象').click()
  await button('性能窗口').click()
  await page.getByText('20 mS/cm', { exact: true }).first().waitFor()

  await page.getByLabel('对比 ' + sample.name).check()
  await page.getByLabel('对比 ' + batch.name).check()
  await button('比较（2/4）').click()
  await button('原始属性矩阵').click()
  assert.equal(await page.getByText('20 mS/cm', { exact: true }).count(), 2)
  await tab('办理历史').click()
  await page.getByText(/ · import · /).waitFor()
  await page.reload()
  await page.getByText(/ · import · /).waitFor()
  await button('退出登录').click()
  await login(other)
  await tab('研发对象').click()
  await page.getByText('暂无符合条件的研发对象', { exact: false }).waitFor()
  await tab('数据导入').click()
  await page.getByText('暂无真实上传数据', { exact: true }).waitFor()
  assert.deepEqual(pageErrors, [])
  console.log('Browser workflow passed: project → formula → sample → import → profile → compare → history → refresh → account switch.')
} finally {
  await browser.close()
}
