import { useState } from 'react'
import { fetchMatches, MatchResponse } from './api'
import { ResumeUpload } from './components/ResumeUpload'
import { ResultsView } from './components/ResultsView'

type State =
  | { phase: 'idle' }
  | { phase: 'loading' }
  | { phase: 'results'; data: MatchResponse }
  | { phase: 'error'; message: string }

export default function App() {
  const [state, setState] = useState<State>({ phase: 'idle' })

  const handleSubmit = async (file: File, role: string, location: string) => {
    setState({ phase: 'loading' })
    try {
      const data = await fetchMatches({ resume: file, role, location })
      setState({ phase: 'results', data })
    } catch (err) {
      setState({ phase: 'error', message: err instanceof Error ? err.message : 'Unknown error' })
    }
  }

  const reset = () => setState({ phase: 'idle' })

  return (
    <div style={{ minHeight: '100vh', background: '#f5f5f7' }}>
      {/* Nav */}
      <nav style={styles.nav}>
        <button onClick={reset} style={styles.brand}>JobMatch</button>
      </nav>

      {/* Content */}
      {state.phase === 'idle' && (
        <ResumeUpload onSubmit={handleSubmit} loading={false} />
      )}

      {state.phase === 'loading' && (
        <div style={styles.center}>
          <div style={styles.spinner} />
          <p style={styles.loadingText}>Parsing resume and fetching live jobs…</p>
        </div>
      )}

      {state.phase === 'results' && (
        <ResultsView data={state.data} onReset={reset} />
      )}

      {state.phase === 'error' && (
        <div style={styles.center}>
          <p style={styles.errorText}>{state.message}</p>
          <button onClick={reset} style={styles.retryBtn}>Try again</button>
        </div>
      )}
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  nav: {
    position: 'sticky', top: 0, zIndex: 10,
    background: 'rgba(255,255,255,0.88)', backdropFilter: 'blur(12px)',
    borderBottom: '1px solid var(--border)',
    padding: '0 24px', height: 56,
    display: 'flex', alignItems: 'center',
  },
  brand: {
    background: 'none', border: 'none', cursor: 'pointer',
    fontWeight: 800, fontSize: 16, letterSpacing: '-0.02em',
    color: 'var(--text-main)', fontFamily: 'inherit',
  },
  center: {
    display: 'flex', flexDirection: 'column', alignItems: 'center',
    justifyContent: 'center', gap: 16, minHeight: 'calc(100vh - 56px)',
  },
  spinner: {
    width: 36, height: 36,
    border: '3px solid var(--primary-soft)',
    borderTop: '3px solid var(--primary)',
    borderRadius: '50%',
    animation: 'spin 0.7s linear infinite',
  },
  loadingText: { color: 'var(--text-secondary)', fontSize: 15 },
  errorText: { color: '#dc2626', fontWeight: 600, fontSize: 15, maxWidth: 400, textAlign: 'center' },
  retryBtn: {
    padding: '8px 20px', borderRadius: 6, border: '1px solid var(--border)',
    background: 'var(--surface)', cursor: 'pointer', fontSize: 14, fontWeight: 600,
  },
}
