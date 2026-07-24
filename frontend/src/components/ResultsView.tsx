import { MatchResponse } from '../api'
import { JobCard } from './JobCard'

interface Props {
  data: MatchResponse
  onReset: () => void
}

export function ResultsView({ data, onReset }: Props) {
  const { resume, results } = data

  return (
    <div style={styles.wrap}>
      {/* Resume summary bar */}
      <div style={styles.resumeBar}>
        <div style={styles.resumeMeta}>
          <span style={styles.label}>Skills detected</span>
          <div style={styles.chips}>
            {resume.skills.slice(0, 8).map(s => (
              <span key={s} style={styles.chip}>{s}</span>
            ))}
            {resume.skills.length > 8 && (
              <span style={styles.chipMore}>+{resume.skills.length - 8} more</span>
            )}
          </div>
        </div>
        <div style={styles.resumeMeta}>
          <span style={styles.label}>Seniority</span>
          <span style={styles.value}>{resume.seniority}{resume.years_experience ? ` · ${resume.years_experience} yrs` : ''}</span>
        </div>
        <div style={styles.resumeMeta}>
          <span style={styles.label}>Results</span>
          <span style={styles.value}>{results.length} matches</span>
        </div>
        <button onClick={onReset} style={styles.resetBtn}>New search</button>
      </div>

      {/* Job list */}
      <div style={styles.list}>
        {results.length === 0 ? (
          <p style={{ color: 'var(--text-secondary)', textAlign: 'center', padding: '48px 0' }}>
            No matches found. Try a different role or location.
          </p>
        ) : (
          results.map((job, i) => (
            <JobCard key={job.url || i} job={job} rank={i + 1} resumeText={data.resume.resume_text} />
          ))
        )}
      </div>

      <p style={styles.disclaimer}>
        Scores are estimated fit — not a guarantee of interview or hire.
      </p>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  wrap: { maxWidth: 780, margin: '0 auto', padding: '32px 24px 80px' },
  resumeBar: {
    display: 'flex', alignItems: 'center', gap: 24, flexWrap: 'wrap',
    background: 'var(--surface)', border: '1px solid var(--border)',
    borderRadius: 'var(--radius)', padding: '16px 20px', marginBottom: 24,
  },
  resumeMeta: { display: 'flex', flexDirection: 'column', gap: 4 },
  label: { fontSize: 11, fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--text-secondary)' },
  value: { fontSize: 14, fontWeight: 600, color: 'var(--text-main)' },
  chips: { display: 'flex', gap: 4, flexWrap: 'wrap' },
  chip: { padding: '2px 8px', borderRadius: 99, fontSize: 11, fontWeight: 700, background: 'var(--primary-soft)', color: 'var(--primary)' },
  chipMore: { padding: '2px 8px', fontSize: 11, color: 'var(--text-secondary)' },
  resetBtn: {
    marginLeft: 'auto', padding: '7px 16px', borderRadius: 6,
    border: '1px solid var(--border)', background: 'transparent',
    fontSize: 13, fontWeight: 600, cursor: 'pointer', color: 'var(--text-main)',
  },
  list: { display: 'flex', flexDirection: 'column', gap: 12 },
  disclaimer: { marginTop: 32, textAlign: 'center', fontSize: 12, color: 'var(--text-secondary)', fontStyle: 'italic' },
}
