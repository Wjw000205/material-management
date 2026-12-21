import axios from 'axios'

export const researchApi = {
  async options(kinds, projectId, signal) {
    const items = []
    for (let offset = 0; ; offset += 100) {
      const { data } = await axios.get('/research/object-options', {
        params: { kinds, project_id: projectId || undefined, limit: 100, offset },
        paramsSerializer: { indexes: null }, signal,
      })
      items.push(...data)
      if (data.length < 100) return items
    }
  },
  objects: async (params, signal) => (await axios.get('/research/objects', { params, signal })).data,
  object: async (id) => (await axios.get('/research/objects/' + encodeURIComponent(id))).data,
  create: async (data) => (await axios.post('/research/objects', data)).data,
  update: async (resource, id, data) => (await axios.patch('/research/' + resource + '/' + encodeURIComponent(id), data)).data,
  statistics: async (params) => (await axios.get('/research/statistics', { params })).data,
  search: async (params, signal) => (await axios.get('/research/materials/search', { params, signal })).data,
  profile: async (id, signal) => (await axios.get('/research/material-objects/' + encodeURIComponent(id) + '/profile', { signal })).data,
  suggestions: async (id, signal) => (await axios.get('/research/material-objects/' + encodeURIComponent(id) + '/suggested-evidence', { signal })).data,
  compare: async (object_ids, signal) => (await axios.post('/research/material-objects/compare', { object_ids }, { signal })).data,
  history: async (params, signal) => (await axios.get('/research/history', { params, signal })).data,
  import: async (id, action, data) => (await axios.post('/testing/data-uploads/' + encodeURIComponent(id) + '/' + action, data)).data,
  agent: async (data) => (await axios.post('/assistant/runs', data)).data,
  drafts: async (params, signal) => (await axios.get('/assistant/drafts', { params, signal })).data,
  work: async (path, data) => (await axios.post('/research/' + path, data)).data,
  member: async (id, data) => (await axios.put('/research/projects/' + encodeURIComponent(id) + '/members', data)).data,
  formula: async (id) => (await axios.get('/research/formulas/' + encodeURIComponent(id) + '/versions')).data,
  attachment: async (targetId, file) => {
    const body = new FormData()
    body.append('object_id', targetId)
    body.append('file', file)
    return (await axios.post('/testing/attachments', body)).data
  },
  transition: async (id, action) => (await axios.post('/assistant/drafts/' + encodeURIComponent(id) + '/' + action)).data,
}

export function requestError(error) {
  const detail = error?.response?.data?.detail
  if (Array.isArray(detail)) return detail.map((item) => (item.loc || []).join('.') + ' ' + item.msg).join('；')
  return typeof detail === 'string' ? detail : detail?.message || error.message
}
