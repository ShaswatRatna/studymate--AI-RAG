/**
 * Single point of contact with the backend. Every call goes through
 * `request()`, which attaches the JWT and unwraps the standard
 * { success, data, error } envelope — components never touch fetch
 * or the envelope shape directly.
 */

const BASE_URL = '/api'

function getToken() {
  return localStorage.getItem('studymate_token')
}

export function setToken(token) {
  if (token) localStorage.setItem('studymate_token', token)
  else localStorage.removeItem('studymate_token')
}

async function request(path, { method = 'GET', body, isFormData = false } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers['Authorization'] = `Bearer ${token}`
  if (!isFormData && body) headers['Content-Type'] = 'application/json'

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: isFormData ? body : body ? JSON.stringify(body) : undefined,
  })

  const json = await response.json().catch(() => null)

  if (!response.ok || !json?.success) {
    const message = json?.error?.message || `Request failed (${response.status})`
    const error = new Error(message)
    error.code = json?.error?.code
    error.details = json?.error?.details
    throw error
  }

  return json.data
}

export const api = {
  register: (name, email, password) =>
    request('/auth/register', { method: 'POST', body: { name, email, password } }),
  login: (email, password) =>
    request('/auth/login', { method: 'POST', body: { email, password } }),
  me: () => request('/auth/me'),

  listDocuments: () => request('/documents/'),
  uploadDocument: (file, subject, unit) => {
    const form = new FormData()
    form.append('file', file)
    if (subject) form.append('subject', subject)
    if (unit) form.append('unit', unit)
    return request('/documents/', { method: 'POST', body: form, isFormData: true })
  },
  deleteDocument: (id) => request(`/documents/${id}`, { method: 'DELETE' }),

  askQuestion: (question, documentIds, difficulty) =>
    request('/chat/', {
      method: 'POST',
      body: { question, document_ids: documentIds, difficulty },
    }),
  getHistory: () => request('/chat/history'),

  summarize: (documentIds, topic) =>
    request('/study-tools/summarize', { method: 'POST', body: { document_ids: documentIds, topic } }),
  generateQuiz: (documentIds, topic, numQuestions) =>
    request('/study-tools/quiz', {
      method: 'POST',
      body: { document_ids: documentIds, topic, num_questions: numQuestions },
    }),
  generateFlashcards: (documentIds, topic, numCards) =>
    request('/study-tools/flashcards', {
      method: 'POST',
      body: { document_ids: documentIds, topic, num_cards: numCards },
    }),
}
