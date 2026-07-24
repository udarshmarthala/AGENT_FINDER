import { useEffect } from 'react'

interface Props {
  jobTitle: string
  jobCompany: string
  loading: boolean
  text: string
  done: boolean
  error: string | null
  onClose: () => void
}

export function CoverLetterModal({ jobTitle, jobCompany, loading, text, done, error, onClose }: Props) {
  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [onClose])

  const handleCopy = () => {
    navigator.clipboard.writeText(text).catch(() => {})
  }

  return (
    <div style={styles.overlay} onClick={e => e.target === e.currentTarget && onClose()}>
      <div style={styles.modal}>
        <div style={styles.header}>
          <div>
            <p style={styles.label}>Cover letter</p>
            <p style={styles.title}>{jobTitle} · {jobCompany}</p>
          </div>
          <div style={styles.actions}>
            {done && (
              <button onClick={handleCopy} style={styles.copyBtn}>Copy</button>
            )}
            <button onClick={onClose} style={styles.closeBtn}>✕</button>
          </div>
        </div>

        <div style={styles.body}>
          {loading && !text && (
            <div style={styles.skeleton}>
              {[92, 78, 85, 70, 88, 60].map((w, i) => (
                <div key={i} style={{ ...styles.skeletonLine, width: `${w}%` }} />
              ))}
            </div>
          )}

          {error && <p style={styles.error}>{error}</p>}

          {text && (
            <div style={styles.content}>
              {text.split('\n').map((para, i) =>
                para.trim() ? <p key={i} style={styles.para}>{para}</p> : <br key={i} />
              )}
              {loading && <span style={styles.cursor}>▌</span>}
            </div>
          )}
        </div>

        <div style={styles.footer}>
          <span style={styles.disclaimer}>
            AI-generated — review and personalise before sending.
          </span>
          {done && (
            <button onClick={handleCopy} style={styles.copyBtnLg}>Copy to clipboard</button>
          )}
        </div>
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  overlay: {
    position: 'fixed', inset: 0, background: 'rgba(28,28,30,0.5)',
    backdropFilter: 'blur(4px)', zIndex: 200,
    display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24,
  },
  modal: {
    background: 'var(--surface)', borderRadius: 12, width: '100%', maxWidth: 640,
    maxHeight: '80vh', display: 'flex', flexDirection: 'column',
    boxShadow: '0 4px 8px rgba(0,0,0,0.06), 0 24px 64px rgba(0,0,0,0.18)',
  },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start',
    padding: '18px 22px 14px', borderBottom: '1px solid var(--border)',
  },
  label: { fontSize: 11, fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--primary)', margin: '0 0 3px' },
  title: { fontWeight: 700, fontSize: 15, color: 'var(--text-main)', margin: 0 },
  actions: { display: 'flex', gap: 8, alignItems: 'center', flexShrink: 0 },
  copyBtn: { padding: '5px 12px', fontSize: 12, fontWeight: 600, border: '1px solid var(--border)', borderRadius: 6, cursor: 'pointer', background: 'transparent', color: 'var(--text-main)' },
  closeBtn: { width: 28, height: 28, display: 'grid', placeItems: 'center', border: 'none', background: 'none', cursor: 'pointer', fontSize: 14, color: 'var(--text-secondary)', borderRadius: 4 },
  body: { flex: 1, overflowY: 'auto', padding: '20px 22px' },
  skeleton: { display: 'flex', flexDirection: 'column', gap: 10 },
  skeletonLine: { height: 12, borderRadius: 4, background: 'rgba(107,114,128,0.12)', animation: 'pulse 1.4s ease infinite' },
  error: { color: '#dc2626', fontSize: 14 },
  content: { position: 'relative' },
  para: { margin: '0 0 16px', fontSize: 14, lineHeight: 1.75, color: 'var(--text-main)' },
  cursor: { color: 'var(--primary)', fontWeight: 700, animation: 'blink 1s step-end infinite' },
  footer: {
    padding: '12px 22px', borderTop: '1px solid var(--border)',
    display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 16,
  },
  disclaimer: { fontSize: 12, color: 'var(--text-secondary)', fontStyle: 'italic' },
  copyBtnLg: { padding: '8px 18px', fontSize: 13, fontWeight: 700, background: 'var(--primary)', color: '#fff', border: 'none', borderRadius: 6, cursor: 'pointer', flexShrink: 0 },
}
