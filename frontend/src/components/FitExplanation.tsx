interface Props {
  loading: boolean
  text: string | null
  error: string | null
  onRequest: () => void
}

export function FitExplanation({ loading, text, error, onRequest }: Props) {
  if (!text && !loading && !error) {
    return (
      <button onClick={onRequest} style={styles.trigger}>
        ✦ Why am I a fit?
      </button>
    )
  }

  return (
    <div style={styles.wrap}>
      <div style={styles.header}>
        <span style={styles.label}>AI fit analysis</span>
        {!loading && (
          <button onClick={onRequest} style={styles.refresh} title="Regenerate">↻</button>
        )}
      </div>

      {loading && (
        <div style={styles.skeleton}>
          <div style={{ ...styles.skeletonLine, width: '92%' }} />
          <div style={{ ...styles.skeletonLine, width: '78%' }} />
          <div style={{ ...styles.skeletonLine, width: '85%' }} />
        </div>
      )}

      {error && (
        <p style={styles.error}>{error}</p>
      )}

      {text && !loading && (
        <p style={styles.text}>{text}</p>
      )}
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  trigger: {
    display: 'inline-flex', alignItems: 'center', gap: 6,
    padding: '5px 12px', borderRadius: 6,
    border: '1px solid rgba(47,84,235,0.28)',
    background: 'var(--primary-soft)', color: 'var(--primary)',
    fontSize: 12, fontWeight: 700, cursor: 'pointer', letterSpacing: '0.02em',
  },
  wrap: {
    background: 'rgba(231,238,255,0.35)', borderRadius: 8,
    padding: '12px 14px', border: '1px solid rgba(47,84,235,0.14)',
  },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  label: { fontSize: 11, fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--primary)' },
  refresh: { background: 'none', border: 'none', cursor: 'pointer', fontSize: 14, color: 'var(--text-secondary)', padding: 2 },
  skeleton: { display: 'flex', flexDirection: 'column', gap: 6 },
  skeletonLine: { height: 10, borderRadius: 4, background: 'rgba(47,84,235,0.12)', animation: 'pulse 1.4s ease infinite' },
  error: { color: '#dc2626', fontSize: 13 },
  text: { fontSize: 13, lineHeight: 1.65, color: 'var(--text-main)', margin: 0 },
}
