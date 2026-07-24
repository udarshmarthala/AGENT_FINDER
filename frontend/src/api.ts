export interface ResumeInfo {
  skills: string[]
  seniority: string
  years_experience: number | null
  role_hints: string[]
  resume_text: string
}

export interface JobScores {
  skill_overlap: number
  role_similarity: number
  seniority_fit: number
  total: number
}

export interface JobResult {
  title: string
  company: string
  location: string
  url: string
  source: string
  posted_date: string
  description: string
  scores: JobScores
}

export interface MatchResponse {
  resume: ResumeInfo
  results: JobResult[]
}

export interface MatchParams {
  resume: File
  role?: string
  location?: string
  top?: number
}

export async function fetchMatches(params: MatchParams): Promise<MatchResponse> {
  const form = new FormData()
  form.append('resume', params.resume)
  form.append('role', params.role ?? 'software engineer')
  form.append('location', params.location ?? 'remote')
  form.append('top', String(params.top ?? 20))

  const resp = await fetch('/api/match', { method: 'POST', body: form })

  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }))
    throw new Error(err.detail ?? 'Request failed')
  }

  return resp.json() as Promise<MatchResponse>
}
