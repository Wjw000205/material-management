import { mkdir, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import {
  buildCategoryGroups,
  createAiPreview,
  createTraceSteps,
  createVisualModel,
  createWorkbenchModel,
  moduleCatalog,
  promptForModule,
} from '../frontend/src/data/modules.js'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const outputPath = path.resolve(__dirname, '..', 'backend', 'app', 'mock_data.json')

const modules = moduleCatalog.map((item) => ({ ...item }))
const pages = Object.fromEntries(
  modules.map((module) => [
    module.key,
    {
      module,
      visual_model: createVisualModel(module),
      workbench: createWorkbenchModel(module),
      trace_steps: createTraceSteps(module),
      ai_prompt: promptForModule(module),
      ai_preview: createAiPreview(module),
    },
  ]),
)

const seed = {
  version: '2026-07-12-material-form-workbench-v36',
  initial_key: modules[0]?.key || 'overview',
  modules,
  groups: buildCategoryGroups(modules),
  pages,
}

await mkdir(path.dirname(outputPath), { recursive: true })
await writeFile(outputPath, `${JSON.stringify(seed, null, 2)}\n`, 'utf8')
console.log(`Exported ${modules.length} modules to ${outputPath}`)
