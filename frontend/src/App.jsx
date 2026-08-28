import { useCallback, useEffect, useState } from 'react'
import { api, ApiError } from './api.js'
import Alert from './components/Alert.jsx'
import GeneratorForm from './components/GeneratorForm.jsx'
import NumbersDisplay from './components/NumbersDisplay.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'

const DEFAULTS = { num_from: 1, num_to: 100, count: 1 }

export default function App() {
  const [values, setValues] = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const loadHistory = useCallback(async () => {
    try {
      const data = await api.history()
      setHistory(data.items)
    } catch {
      /* history is non-critical on first paint */
    }
  }, [])

  useEffect(() => {
    loadHistory()
  }, [loadHistory])

  const submit = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.generate({
        num_from: Number(values.num_from),
        num_to: Number(values.num_to),
        count: Number(values.count) || 1,
      })
      setResult(data)
      setHistory((prev) => [data, ...prev].slice(0, 50))
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError('Неизвестная ошибка'))
    } finally {
      setLoading(false)
    }
  }

  const clearHistory = async () => {
    try {
      await api.clearHistory()
      setHistory([])
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError('Не удалось очистить историю'))
    }
  }

  const reuse = (item) => {
    setValues({
      num_from: item.num_from,
      num_to: item.num_to,
      count: Math.min(item.count, 20),
    })
  }

  return (
    <div className="page">
      <main className="card">
        <header className="card__head">
          <h1>
            Генератор <span className="grad">случайных чисел</span>
          </h1>
          <p className="card__sub">Задайте диапазон — получите результат</p>
        </header>

        <Alert error={error} onDismiss={() => setError(null)} />

        <GeneratorForm
          values={values}
          onChange={setValues}
          onSubmit={submit}
          loading={loading}
        />

        <NumbersDisplay result={result} />

        <HistoryPanel items={history} onClear={clearHistory} onReuse={reuse} />
      </main>

      <footer className="page__foot">
        <a href="/api/docs" target="_blank" rel="noreferrer">
          API-документация
        </a>
      </footer>
    </div>
  )
}
