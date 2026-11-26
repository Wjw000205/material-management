import { chromium } from 'playwright'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const outputDir = path.resolve(__dirname, '..', '..', 'artifacts', 'screenshots')
const baseUrl = process.env.FRONTEND_URL || 'http://127.0.0.1:5173'
const authTokenKey = 'new_material_auth_token'

await mkdir(outputDir, { recursive: true })

async function loadScreenshotPages(token) {
  const response = await fetch(`${baseUrl}/workspace/screenshot-pages`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!response.ok) {
    throw new Error(`Failed to load screenshot pages: ${response.status}`)
  }
  return response.json()
}

async function loginForScreenshots() {
  const response = await fetch(`${baseUrl}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      username: process.env.SCREENSHOT_USER || 'admin',
      password: process.env.SCREENSHOT_PASSWORD || 'admin123',
    }),
  })
  if (!response.ok) {
    throw new Error(`Failed to login for screenshots: ${response.status}`)
  }
  const session = await response.json()
  return session.token
}

const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1440, height: 980 }, deviceScaleFactor: 1 })
await page.goto(baseUrl, { waitUntil: 'networkidle' })
await page.locator('.login-shell').waitFor({ state: 'visible', timeout: 10000 })
await page.screenshot({
  path: path.join(outputDir, '00-login.png'),
  fullPage: false,
})
const screenshotToken = await loginForScreenshots()
await page.addInitScript(
  ({ key, token }) => {
    localStorage.setItem(key, token)
  },
  { key: authTokenKey, token: screenshotToken },
)
const screenshotPages = await loadScreenshotPages(screenshotToken)

for (const [index, module] of screenshotPages.entries()) {
  const pageIndex = Number.isFinite(module.index) ? module.index : index + 1
  const url = `${baseUrl}/?page=${encodeURIComponent(module.key)}`
  await page.goto(url, { waitUntil: 'networkidle' })
  await page.screenshot({
    path: path.join(outputDir, `${String(pageIndex).padStart(2, '0')}-${module.key}.png`),
    fullPage: false,
  })
}

await browser.close()
console.log(`Captured ${screenshotPages.length} screenshots into ${outputDir}`)
