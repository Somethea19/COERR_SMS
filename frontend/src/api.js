// API: the only place that talks to Django.
// Example: await api('teachers')  or  await api('teachers', { method: 'POST', body: { ... } })
// When Django refuses, it throws an ApiError. `message` is the text, `fields` has one message for each box.

export class ApiError extends Error {
  constructor(message, status, fields = {}) {
    super(message)
    this.status = status
    this.fields = fields
  }
}

let onLoggedOut = () => {}
export const whenLoggedOut = (callback) => { onLoggedOut = callback }

// Django needs this token to accept a save. It proves the request came from our website.
function csrfToken() {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] ?? ''
}

export async function api(path, { method = 'GET', body, query } = {}) {
  const params = new URLSearchParams(
    Object.entries(query ?? {}).filter(([, value]) => value !== '' && value != null),
  )
  let response
  try {
    response = await fetch(`/api/${path}/${params.size ? `?${params}` : ''}`, {
      method,
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
      body: body && JSON.stringify(body),
    })
  } catch {
    throw new ApiError('Cannot reach the server. Check your connection and try again.', 0)
  }
  if (response.status === 204) return null

  const data = await response.json().catch(() => null)
  if (response.ok) return data
  if (response.status === 403 && !path.startsWith('auth/')) onLoggedOut()
  if (response.status === 429) throw new ApiError('Too many tries. Wait a little and try again.', 429)
  if (!data) throw new ApiError('The server had a problem. Please try again.', response.status)

  // Django sends {field: [messages]}; flatten to one message per field.
  const fields = Object.fromEntries(Object.entries(data).map(([key, value]) => [key, [value].flat().join(' ')]))
  const message = fields.detail ?? fields.non_field_errors ?? Object.values(fields).join(' ')
  return Promise.reject(new ApiError(message, response.status, fields))
}
