import { useState } from 'react'
import { JobResult } from '../api'
import { useExplainFit, useCoverLetter } from '../useAI'
import { ScoreBar } from './ScoreBar'
import { FitExplanation } from './FitExplanation'
import { CoverLetterModal } from './CoverLetterModal'

interface Props {
  job: JobResult
  rank: number
  resumeText: string
}

const SOURCE_COLORS: Record<string, string> = {
  remotive: '#10b981',
  remoteok: '#6366f1',
  adzuna:   '#f59e0b',
  usajobs:  '#3b82f6',
}

export function JobCard({ job, rank, resumeText }: Props) {
  const totalPct = Math.round(job.scores.total * 100)
  const [showCoverLetter, setShowCoverLetter] = useState(false)

  const fitExplain = useExplainFit(resumeText)
  const coverLetter = useCoverLetter(resumeText)

  const handleExplain = () => fitExplain.explain(job)

  const handleCoverLetter = () => {
    setShowCoverLetter(true)
    if (!coverLetter.text && !coverLetter.loading) {
      coverLetter.generate(job)
    }
  }

  const handleCloseModal = () => {
    setShowCoverLetter(false)
    coverLetter.reset()
  }

  return (
    <>
      <div style={styles.card}>
        {/* Header */}
        <div style={styles.header}>
          <span style={styles.rank}>#{rank}</span>
          <div style={styles.meta}>
            <a href={job.url} target="_blank" rel="noopener noreferrer" style={styles.title}>
              {job.title}
            </a>
            <span style={styles.company}>{job.company}</span>
          </div>
          <div style={styles.totalBadge}>
            <span style={styles.totalPct}>{totalPct}%</span>
            <span style={styles.totalLabel}>match</span>
          </div>
        </div>

        {/* Tags */}
        <div style={styles.tags}>
          <span style={{ ...styles.tag, background: SOURCE_COLORS[job.source] ?? '#6b7280' }}>
            {job.source}
          </span>
          <span style={styles.tagGray}>{job.location}</span>
          {job.posted_date && (
            <span style={styles.tagGray}>{job.posted_date.slice(0, 10)}</span>
          )}
        </div>

        {/* Sub-scores */}
        <div style={styles.scores}>
          <ScoreBar value={job.scores.skill_overlap}   label="Skill overlap"   accent />
          <ScoreBar value={job.scores.role_similarity}  label="Role similarity" />
          <ScoreBar value={job.scores.seniority_fit}    label="Seniority fit"   />
        </div>

        {/* AI fit explanation */}
        <FitExplanation
          loading={fitExplain.loading}
          text={fitExplain.text}
          error={fitExplain.error}
          onRequest={handleExplain}
        />

        {/* Cover letter trigger */}
        <div>
          <button onClick={handleCoverLetter} style={styles.coverBtn}>
            ✉ Write cover letter
          </button>
        </div>
      </div>

      {/* Cover letter modal */}
      {showCoverLetter && (
        <CoverLetterModal
          jobTitle={job.title}
          jobCompany={job.company}
          loading={coverLetter.loading}
          text={coverLetter.text}
          done={coverLetter.done}
          error={coverLetter.error}
          onClose={handleCloseModal}
        />
      )}
    </>
  )
}

const styles: Record<string, React.CSSProperties> = {
  card: {
    background: 'var(--surface)', border: '1px solid var(--border)',
    borderRadius: 'var(--radius)', padding: '20px 24px',
    display: 'flex', flexDirection: 'column', gap: 14,
    boxShadow: '0 1px 3px rgba(0,0,0,0.04), 0 4px 16px -8px rgba(0,0,0,0.08)',
  },
  header: { display: 'flex', alignItems: 'flex-start', gap: 12 },
  rank: { fontFamily: "'JetBrains Mono', monospace", fontSize: 12, fontWeight: 700, color: 'var(--text-secondary)', marginTop: 3, flexShrink: 0 },
  meta: { flex: 1, display: 'flex', flexDirection: 'column', gap: 3 },
  title: { fontWeight: 700, fontSize: 15, color: 'var(--text-main)', textDecoration: 'none' },
  company: { fontSize: 13, color: 'var(--text-secondary)' },
  totalBadge: { display: 'flex', flexDirection: 'column', alignItems: 'center', flexShrink: 0, minWidth: 48 },
  totalPct: { fontFamily: "'JetBrains Mono', monospace", fontWeight: 800, fontSize: 18, color: 'var(--primary)' },
  totalLabel: { fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', textTransform: 'uppercase', color: 'var(--text-secondary)' },
  tags: { display: 'flex', gap: 6, flexWrap: 'wrap' },
  tag: { padding: '2px 8px', borderRadius: 99, fontSize: 11, fontWeight: 700, color: '#fff', letterSpacing: '0.04em' },
  tagGray: { padding: '2px 8px', borderRadius: 99, fontSize: 11, fontWeight: 600, color: 'var(--text-secondary)', background: '#f3f4f6' },
  scores: { display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 12 },
  coverBtn: {
    display: 'inline-flex', alignItems: 'center', gap: 6,
    padding: '5px 12px', borderRadius: 6,
    border: '1px solid var(--border)', background: 'var(--surface)',
    fontSize: 12, fontWeight: 600, cursor: 'pointer', color: 'var(--text-main)',
  },
}
