import { useId } from 'react'

export default function GeneratorForm({ values, onChange, onSubmit, loading }) {
  const fromId = useId()
  const toId = useId()
  const countId = useId()

  const set = (key) => (e) => {
    const raw = e.target.value
    onChange({ ...values, [key]: raw === '' ? '' : Number(raw) })
  }

  const rangeInvalid =
    values.num_from !== '' &&
    values.num_to !== '' &&
    Number(values.num_to) <= Number(values.num_from)

  return (
    <form
      className="form"
      onSubmit={(e) => {
        e.preventDefault()
        if (!rangeInvalid) onSubmit()
      }}
    >
      <div className="form__row">
        <div className="field">
          <label htmlFor={fromId}>От</label>
          <input
            id={fromId}
            type="number"
            inputMode="numeric"
            value={values.num_from}
            onChange={set('num_from')}
            required
          />
        </div>
        <div className="field">
          <label htmlFor={toId}>До</label>
          <input
            id={toId}
            type="number"
            inputMode="numeric"
            value={values.num_to}
            onChange={set('num_to')}
            aria-invalid={rangeInvalid}
            required
          />
        </div>
      </div>

      <div className="field">
        <label htmlFor={countId}>
          Количество <span className="field__hint">{values.count}</span>
        </label>
        <input
          id={countId}
          type="range"
          min="1"
          max="20"
          value={values.count || 1}
          onChange={set('count')}
        />
      </div>

      {rangeInvalid && (
        <p className="form__error" role="status">
          «До» должно быть больше, чем «От».
        </p>
      )}

      <button type="submit" className="btn" disabled={loading || rangeInvalid}>
        {loading ? <span className="btn__spinner" aria-hidden="true" /> : null}
        {loading ? 'Генерируем…' : 'Сгенерировать'}
      </button>
    </form>
  )
}
