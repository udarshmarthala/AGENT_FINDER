interface Props {
  value: number   // 0–1
  label: string
  accent?: boolean
}

export function ScoreBar({ value, label, accent = false }: Props) {
  const pct = Math.round(value * 100)
  return (
    <div style={styles.wrap}>
      <div style={styles.row}>
        <span style={styles.label}>{label}</span>
        <span style={{ ...styles.pct, color: accent ? 'var(--primary)' : 'var(--text-secondary)' }}>
          {pct}%
        </span>
      </div>
      <div style={styles.track}>
        <div
          style={{
            ...styles.fill,
            width: `${pct}%`,
            background: accent ? 'var(--primary)' : '#9ca3af',
            opacity: accent ? 1 : 0.55,
          }}
        />
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  wrap: { display: 'flex', flexDirection: 'column', gap: 3 },
  row: { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' },
  label: { fontSize: 11, fontWeight: 600, letterSpacing: '0.06em', textTransform: 'uppercase', color: 'var(--text-secondary)' },
  pct: { fontSize: 12, fontWeight: 700, fontFamily: "'JetBrains Mono', monospace" },
  track: { height: 4, borderRadius: 2, background: 'var(--primary-soft)', overflow: 'hidden' },
  fill: { height: '100%', borderRadius: 2, transition: 'width 0.4s ease' },
}
