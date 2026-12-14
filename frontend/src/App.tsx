import { useEffect, useState, type FormEvent } from 'react'
import { calculate, fetchOperations } from './api.ts'

export default function App() {
  const [operations, setOperations] = useState<string[]>([])
  const [operation, setOperation] = useState('add')
  const [a, setA] = useState('')
  const [b, setB] = useState('')
  const [result, setResult] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchOperations()
      .then(setOperations)
      .catch((err: Error) => setError(err.message))
  }, [])

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    setResult(null)
    setError(null)
    try {
      setResult(await calculate(operation, Number(a), Number(b)))
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <main>
      <h1>Calculator</h1>
      <form onSubmit={onSubmit}>
        <input
          aria-label="First number"
          type="number"
          step="any"
          required
          value={a}
          onChange={(e) => setA(e.target.value)}
        />
        <select
          aria-label="Operation"
          value={operation}
          onChange={(e) => setOperation(e.target.value)}
        >
          {operations.map((op) => (
            <option key={op} value={op}>
              {op}
            </option>
          ))}
        </select>
        <input
          aria-label="Second number"
          type="number"
          step="any"
          required
          value={b}
          onChange={(e) => setB(e.target.value)}
        />
        <button type="submit">Calculate</button>
      </form>
      {result !== null && (
        <p className="result" role="status">
          Result: <strong>{result}</strong>
        </p>
      )}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </main>
  )
}
