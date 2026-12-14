export async function fetchOperations(): Promise<string[]> {
  const resp = await fetch('/api/operations')
  if (!resp.ok) throw new Error(`Could not load operations (${resp.status})`)
  return resp.json()
}

export async function calculate(operation: string, a: number, b: number): Promise<number> {
  const resp = await fetch('/api/calculate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ operation, a, b }),
  })
  const body = await resp.json()
  if (!resp.ok) {
    // 400 gives {detail: "..."}; 422 gives {detail: [{msg: "..."}]}
    const detail = Array.isArray(body.detail) ? body.detail[0]?.msg : body.detail
    throw new Error(detail ?? `Request failed (${resp.status})`)
  }
  return body.result
}
