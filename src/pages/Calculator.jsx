import { useState, useEffect } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import courses from '../data/courses.json'
import fields from '../data/fields.json'
import universities from '../data/universities.json'
import CourseCard from '../components/CourseCard.jsx'

export default function Calculator() {
  const [searchParams] = useSearchParams()
  const [atar, setAtar] = useState(searchParams.get('atar') || '')
  const [useIB, setUseIB] = useState(false)
  const [field, setField] = useState('All')
  const [sort, setSort] = useState('atar')

  const score = parseFloat(atar)

  const filtered = courses
    .filter(c => {
      if (!atar || isNaN(score)) return true
      const cutoff = useIB ? c.ibCutoff : c.atarCutoff
      return score >= cutoff
    })
    .filter(c => field === 'All' || c.fieldId === field)
    .sort((a, b) => {
      if (sort === 'atar')   return (useIB ? b.ibCutoff : b.atarCutoff) - (useIB ? a.ibCutoff : a.atarCutoff)
      if (sort === 'salary') return b.medianSalary - a.medianSalary
      if (sort === 'employment') return b.employmentRate - a.employmentRate
      return 0
    })

  const maxScore = useIB ? 45 : 99.95

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-12">
      {/* Header */}
      <div className="mb-10">
        <p className="label text-apple-muted mb-1">Find Your Options</p>
        <h1 className="section-title mb-2">ATAR / IB Calculator</h1>
        <p className="text-apple-muted text-sm">Move the slider to your score and instantly see every course you qualify for.</p>
      </div>

      {/* Score input */}
      <div className="bg-apple-gray rounded-3xl p-6 mb-8">
        {/* Toggle ATAR / IB */}
        <div className="flex items-center gap-1 bg-white rounded-full p-1 w-fit mb-6 shadow-sm">
          <button
            onClick={() => { setUseIB(false); setAtar('') }}
            className={`px-5 py-1.5 rounded-full text-sm font-semibold transition-colors ${!useIB ? 'bg-apple-blue text-white' : 'text-apple-muted hover:text-apple-text'}`}
          >
            ATAR
          </button>
          <button
            onClick={() => { setUseIB(true); setAtar('') }}
            className={`px-5 py-1.5 rounded-full text-sm font-semibold transition-colors ${useIB ? 'bg-apple-blue text-white' : 'text-apple-muted hover:text-apple-text'}`}
          >
            IB
          </button>
        </div>

        <div className="flex items-center gap-6">
          <div className="flex-1">
            <input
              type="range"
              min={useIB ? 24 : 50}
              max={maxScore}
              step={useIB ? 1 : 0.05}
              value={atar || (useIB ? 24 : 50)}
              onChange={e => setAtar(e.target.value)}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-apple-muted mt-1">
              <span>{useIB ? '24' : '50.00'}</span>
              <span>{useIB ? '45' : '99.95'}</span>
            </div>
          </div>
          <div className="text-center min-w-[90px]">
            <input
              type="number"
              min={useIB ? 24 : 50}
              max={maxScore}
              step={useIB ? 1 : 0.05}
              value={atar}
              onChange={e => setAtar(e.target.value)}
              placeholder={useIB ? '—' : '—'}
              className="w-full text-center text-3xl font-bold text-apple-blue bg-white rounded-2xl py-2 px-3 outline-none focus:ring-2 focus:ring-apple-blue border border-apple-border"
            />
            <p className="text-xs text-apple-muted mt-1">{useIB ? 'IB score' : 'ATAR'}</p>
          </div>
        </div>

        {atar && !isNaN(score) && (
          <p className="mt-4 text-sm font-semibold text-apple-text">
            ✅ {filtered.length} course{filtered.length !== 1 ? 's' : ''} match your score of <span className="text-apple-blue">{score}</span>
          </p>
        )}
      </div>

      {/* Filters & sort */}
      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <select
          value={field}
          onChange={e => setField(e.target.value)}
          className="px-4 py-2 rounded-full border border-apple-border text-sm text-apple-text bg-white outline-none focus:ring-2 focus:ring-apple-blue"
        >
          <option value="All">All Fields</option>
          {fields.map(f => <option key={f.id} value={f.id}>{f.icon} {f.name}</option>)}
        </select>

        <div className="flex gap-1 bg-apple-gray p-1 rounded-full ml-auto">
          {[
            { key: 'atar', label: 'By ATAR' },
            { key: 'salary', label: 'By Salary' },
            { key: 'employment', label: 'By Employment' },
          ].map(s => (
            <button
              key={s.key}
              onClick={() => setSort(s.key)}
              className={`px-3 py-1 rounded-full text-xs font-semibold transition-colors ${
                sort === s.key ? 'bg-white shadow-sm text-apple-blue' : 'text-apple-muted hover:text-apple-text'
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>

      {/* Results */}
      {filtered.length === 0 ? (
        <div className="text-center py-20 text-apple-muted">
          <p className="text-2xl mb-2">🎓</p>
          <p className="font-semibold mb-1">No courses found</p>
          <p className="text-sm">Try adjusting your score or removing the field filter.</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {filtered.map(c => <CourseCard key={c.id} course={c} />)}
        </div>
      )}
    </div>
  )
}
