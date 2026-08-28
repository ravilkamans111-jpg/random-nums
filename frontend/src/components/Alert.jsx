export default function Alert({ error, onDismiss }) {
  if (!error) return null

  return (
    <div className="alert" role="alert" aria-live="assertive">
      <svg className="alert__icon" viewBox="0 0 24 24" aria-hidden="true">
        <path
          fill="currentColor"
          d="M12 2 1 21h22L12 2Zm0 6c.7 0 1.2.6 1.1 1.3l-.4 4.4a.7.7 0 0 1-1.4 0l-.4-4.4A1.1 1.1 0 0 1 12 8Zm0 8.2a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4Z"
        />
      </svg>
      <div className="alert__body">
        <p className="alert__title">{error.message}</p>
        {error.detail && typeof error.detail === 'object' && !Array.isArray(error.detail) && (
          <p className="alert__meta">
            {Object.entries(error.detail)
              .map(([k, v]) => `${k}: ${v}`)
              .join(' · ')}
          </p>
        )}
      </div>
      <button
        type="button"
        className="alert__close"
        onClick={onDismiss}
        aria-label="Закрыть уведомление"
      >
        ✕
      </button>
    </div>
  )
}
