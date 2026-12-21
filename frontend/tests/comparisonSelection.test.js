import { expect, it } from 'vitest'
import { useComparisonSelection } from '../src/services/comparisonSelection.js'

it('跨页使用稳定编号选择和移除同名对象，最多保留四个', () => {
  const selection = useComparisonSelection()
  const rows = ['a', 'b', 'c', 'd', 'e'].map((id) => ({ id, title: '同名样品', metrics: ['大字段'] }))
  rows.forEach(selection.toggle)
  expect(selection.ids.value).toEqual(['a', 'b', 'c', 'd'])
  expect(selection.items.value[0]).toEqual({ id: 'a', title: '同名样品' })
  selection.toggle({ ...rows[1] })
  selection.remove('c')
  selection.toggle(rows[4])
  expect(selection.ids.value).toEqual(['a', 'd', 'e'])
  selection.clear()
  expect(selection.ids.value).toEqual([])
})
