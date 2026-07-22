import { useRef, useState } from 'react'

interface Props {
  onSubmit: (file: File, role: string, location: string) => void
  loading: boolean
}

export function ResumeUpload({ onSubmit, loading }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [role, setRole] = useState('software engineer')
  const [location, setLocation] = useState('remote')
  const [dragOver, setDragOver] = useState(false)

  const handleFile = (f: File) => {
    if (f.type === 'application/pdf' || f.name.endsWith('.pdf')) setFile(f)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const f = e.dataTransfer.files[0]
    if (f) handleFile(f)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (file) onSubmit(file, role, location)
  }

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <h1 style={styles.heading}>JobMatch</h1>
      <p style={styles.sub}>Upload your resume. Get ranked jobs back.</p>

      {/* Drop zone */}
      <div
        style={{ ...styles.dropzone, ...(dragOver ? styles.dropzoneActive : {}) }}
        onDragOver={e => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        role="button"
        tabIndex={0}
        onKeyDown={e => e.key === 'Enter' && inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          style={{ display: 'none' }}
          onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])}
        />
        {file ? (
          <span style={styles.fileName}>📄 {file.name}</span>
        ) : (
          <span style={styles.dropHint}>Drop PDF here or <u>browse</u></span>
        )}
      </div>

      {/* Fields */}
      <div style={styles.fields}>
        <label style={styles.label}>
          Role / query
          <input
            style={styles.input}
            value={role}
            onChange={e => setRole(e.target.value)}
            placeholder="e.g. backend engineer"
          />
        </label>
        <label style={styles.label}>
          Location
          <input
            style={styles.input}
            value={location}
            onChange={e => setLocation(e.target.value)}
            placeholder="e.g. remote or New York"
          />
        </label>
      </div>

      <button type="submit" disabled={!file || loading} style={styles.btn}>
        {loading ? 'Searching…' : 'Find matches'}
      </button>
    </form>
  )
}

const styles: Record<string, React.CSSProperties> = {
  form: { maxWidth: 520, margin: '80px auto 0', padding: '0 24px', display: 'flex', flexDirection: 'column', gap: 20 },
  heading: { fontWeight: 800, fontSize: 32, letterSpacing: '-0.03em' },
  sub: { color: 'var(--text-secondary)', fontSize: 15 },
  dropzone: {
    border: '1.5px dashed var(--border)', borderRadius: 'var(--radius)',
    padding: '36px 24px', textAlign: 'center', cursor: 'pointer',
    background: 'var(--surface)', transition: 'border-color 0.15s',
  },
  dropzoneActive: { borderColor: 'var(--primary)', background: 'var(--primary-soft)' },
  dropHint: { color: 'var(--text-secondary)', fontSize: 14 },
  fileName: { color: 'var(--text-main)', fontWeight: 600, fontSize: 14 },
  fields: { display: 'flex', gap: 12 },
  label: { flex: 1, display: 'flex', flexDirection: 'column', gap: 6, fontSize: 13, fontWeight: 600, color: 'var(--text-secondary)' },
  input: { padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 6, fontSize: 14, fontFamily: 'inherit', outline: 'none' },
  btn: {
    height: 44, background: 'var(--primary)', color: '#fff', border: 'none',
    borderRadius: 6, fontWeight: 700, fontSize: 15, cursor: 'pointer',
    opacity: 1, transition: 'opacity 0.15s',
  },
}
