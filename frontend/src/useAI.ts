import { useState, useCallback } from 'react'
import { JobResult, JobScores } from './api'

interface ExplainState {
  loading: boolean
  text: string | null
  error: string | null
}

interface CoverLetterState {
  loading: boolean
  text: string
  done: boolean
  error: string | null
}

export function useExplainFit(resumeText: string) {
  const [state, setState] = useState<ExplainState>({
    loading: false, text: null, error: null,
  })

  const explain = useCallback(async (job: JobResult) => {
    setState({ loading: true, text: null, error: null })
    try {
      const resp = await fetch('/api/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_text: resumeText,
          job_title: job.title,
          job_company: job.company,
          job_description: job.description ?? '',
          skill_overlap: job.scores.skill_overlap,
          role_similarity: job.scores.role_similarity,
          seniority_fit: job.scores.seniority_fit,
        }),
      })
      if (!resp.ok) {
        const err = await resp.json().catch(() => ({ detail: resp.statusText }))
        throw new Error(err.detail ?? 'Request failed')
      }
      const data = await resp.json()
      setState({ loading: false, text: data.explanation, error: null })
    } catch (e) {
      setState({ loading: false, text: null, error: e instanceof Error ? e.message : 'Unknown error' })
    }
  }, [resumeText])

  return { ...state, explain }
}

export function useCoverLetter(resumeText: string) {
  const [state, setState] = useState<CoverLetterState>({
    loading: false, text: '', done: false, error: null,
  })

  const generate = useCallback(async (job: JobResult) => {
    setState({ loading: true, text: '', done: false, error: null })
    try {
      const resp = await fetch('/api/cover-letter', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_text: resumeText,
          job_title: job.title,
          job_company: job.company,
          job_description: job.description ?? '',
        }),
      })
      if (!resp.ok) throw new Error(resp.statusText)

      const reader = resp.body!.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() ?? ''

        for (const line of lines) {
          if (line.startsWith('event: done')) {
            setState(s => ({ ...s, loading: false, done: true }))
          } else if (line.startsWith('event: error')) {
            // error event — next data line has the message
          } else if (line.startsWith('data: ')) {
            const chunk = line.slice(6).replace(/\\n/g, '\n')
            if (chunk !== '[DONE]') {
              setState(s => ({ ...s, text: s.text + chunk }))
            }
          }
        }
      }
    } catch (e) {
      setState(s => ({ ...s, loading: false, error: e instanceof Error ? e.message : 'Unknown error' }))
    }
  }, [resumeText])

  const reset = useCallback(() => {
    setState({ loading: false, text: '', done: false, error: null })
  }, [])

  return { ...state, generate, reset }
}

// Extend JobResult to optionally carry description for AI features
declare module './api' {
  interface JobResult {
    description?: string
  }
}
