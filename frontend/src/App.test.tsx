import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App.tsx'

const OPERATIONS = ['add', 'divide', 'multiply', 'power', 'subtract']

function jsonResponse(body: unknown, status = 200) {
  return Promise.resolve(new Response(JSON.stringify(body), { status }))
}

function mockApi(calculateResponse: () => Promise<Response>) {
  const fetchMock = vi.fn((url: string) =>
    url === '/api/operations' ? jsonResponse(OPERATIONS) : calculateResponse(),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

async function fillAndSubmit(a: string, op: string, b: string) {
  const user = userEvent.setup()
  await screen.findByRole('option', { name: op })
  await user.type(screen.getByLabelText('First number'), a)
  await user.selectOptions(screen.getByLabelText('Operation'), op)
  await user.type(screen.getByLabelText('Second number'), b)
  await user.click(screen.getByRole('button', { name: 'Calculate' }))
}

afterEach(() => vi.unstubAllGlobals())

describe('App', () => {
  it('loads the operations into the dropdown', async () => {
    mockApi(() => jsonResponse({ result: 0 }))
    render(<App />)
    for (const op of OPERATIONS) {
      expect(await screen.findByRole('option', { name: op })).toBeInTheDocument()
    }
  })

  it('shows the result from the API', async () => {
    const fetchMock = mockApi(() => jsonResponse({ result: 42 }))
    render(<App />)
    await fillAndSubmit('6', 'multiply', '7')
    expect(await screen.findByRole('status')).toHaveTextContent('Result: 42')
    expect(fetchMock).toHaveBeenLastCalledWith(
      '/api/calculate',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ operation: 'multiply', a: 6, b: 7 }),
      }),
    )
  })

  it('shows the API error message', async () => {
    mockApi(() => jsonResponse({ detail: 'Cannot divide by zero' }, 400))
    render(<App />)
    await fillAndSubmit('1', 'divide', '0')
    expect(await screen.findByRole('alert')).toHaveTextContent('Cannot divide by zero')
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
  })

  it('shows an error when operations cannot load', async () => {
    vi.stubGlobal('fetch', vi.fn(() => jsonResponse({}, 500)))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not load operations (500)')
  })
})
