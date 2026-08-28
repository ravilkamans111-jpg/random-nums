const fmt = new Intl.DateTimeFormat('ru-RU', {
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
})

export default function HistoryPanel({ items, onClear, onReuse }) {
  return (
    <section className="history" aria-label="История генераций">
      <header className="history__head">
        <h2>История</h2>
        {items.length > 0 && (
          <button type="button" className="history__clear" onClick={onClear}>
            Очистить
          </button>
        )}
      </header>

      {items.length === 0 ? (
        <p className="history__empty">Пока пусто — сгенерируйте первое число.</p>
      ) : (
        <ul className="history__list">
          {items.map((it) => (
            <li key={it.id}>
              <button
                type="button"
                className="history__item"
                onClick={() => onReuse(it)}
                title="Повторить с этим диапазоном"
              >
                <span className="history__nums">{it.numbers.join(', ')}</span>
                <span className="history__meta">
                  [{it.num_from} … {it.num_to}] · {fmt.format(new Date(it.generated_at))}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
