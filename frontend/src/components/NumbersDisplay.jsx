import { useEffect, useState } from 'react'

function useCopy() {
  const [copied, setCopied] = useState(false)
  useEffect(() => {
    if (!copied) return
    const t = setTimeout(() => setCopied(false), 1600)
    return () => clearTimeout(t)
  }, [copied])
  return [copied, setCopied]
}

export default function NumbersDisplay({ result }) {
  const [copied, setCopied] = useCopy()

  if (!result) {
    return (
      <div className="result result--empty" aria-live="polite">
        <p>Здесь появится результат</p>
      </div>
    )
  }

  const { numbers } = result
  const single = numbers.length === 1

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(numbers.join(', '))
      setCopied(true)
    } catch {
      /* clipboard unavailable — ignore */
    }
  }

  return (
    <div className="result" aria-live="polite">
      <div
        className={single ? 'result__single' : 'result__grid'}
        key={result.id}
      >
        {numbers.map((n, i) => (
          <span
            className="result__num"
            style={{ animationDelay: `${i * 45}ms` }}
            key={`${result.id}-${i}`}
          >
            {n}
          </span>
        ))}
      </div>
      <button type="button" className="result__copy" onClick={copy}>
        {copied ? 'Скопировано ✓' : 'Копировать'}
      </button>
    </div>
  )
}
