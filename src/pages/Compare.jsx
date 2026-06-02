import { useState } from 'react'
import { Link } from 'react-router-dom'
import courses from '../data/courses.json'
import universities from '../data/universities.json'
import fields from '../data/fields.json'

const MAX_COMPARE = 3

function StatRow({ label, values, formatter, highlight }) {
  const max = highlight === 'max' ? Math.max(...values.filter(v => v != null)) : null
  const min = highlight === 'min' ? Math.min(...values.filter(v => v != null)) : null

  return (
    <tr className="border-b border-apple-border">
      <td className="py-3 px-4 text-xs font-semibold text-apple-muted uppercase tracking-wider w-36">{label}</td>
      {values.map((v, i) => {
        const isBest = (highlight === 'max' && v === max) || (highlight === 'min' && v === min)
        return (
          <td key={i} className={`py-3 px-4 text-sm font-semibold text-center ${isBest ? 'text-apple-blue' : 'text-apple-text'}`}>
            {v != null ? (formatter ? formatter(v) : v) : '—'}
            {isBest && <span className="ml-1 text-xs">★</span>}
          </td>
        )
      })}
      {/* Fill empty slots */}
      {Array.from({ length: MAX_COMPARE - values.length }).map((_, i) => (
        <td key={`empty-${i}`} className="py-3 px-4" />
      ))}
    </tr>
  )
}

export default function Compare() {
  const [selected, setSelected] = useState([])
  const [search, setSearch] = useState('')
  const [showPicker, setShowPicker] = useState(false)

  function addCourse(course) {
    if (selected.find(c => c.id === course.id)) return
    if (selected.length >= MAX_COMPARE) return
    setSelected(prev => [...prev, course])
    setSearch('')
  }

  function removeCourse(id) {
    setSelected(prev => prev.filter(c => c.id !== id))
  }

  const results = search.length > 1
    ? courses.filter(c =>
        c.name.toLowerCase().includes(search.toLowerCase()) ||
        universities.find(u => u.id === c.universityId)?.abbr.toLowerCase().includes(search.toLowerCase())
      ).slice(0, 8)
    : []

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12">
      <div className="mb-10">
        <p className="label text-apple-muted mb-1">Side-by-Side</p>
        <h1 className="section-title mb-2">Compare Courses</h1>
        <p className="text-apple-muted text-sm">Select up to 3 courses to compare ATAR, salary, employment and more. ★ highlights the best value in each row.</p>
      </div>

      {/* Add course */}
      {selected.length < MAX_COMPARE && (
        <div className="relative mb-8 max-w-md">
          <input
            type="text"
            placeholder="Search and add a course..."
            value={search}
            onFocus={() => setShowPicker(true)}
            onChange={e => { setSearch(e.target.value); setShowPicker(true) }}
            onBlur={() => setTimeout(() => setShowPicker(false), 150)}
            className="w-full px-5 py-3 rounded-full border border-apple-border text-sm text-apple-text outline-none focus:ring-2 focus:ring-apple-blue shadow-sm"
          />
          {showPicker && results.length > 0 && (
            <div className="absolute top-full mt-2 w-full bg-white rounded-2xl shadow-cardHover border border-apple-border overflow-hidden z-20">
              {results.map(c => {
                const uni = universities.find(u => u.id === c.universityId)
                const already = !!selected.find(s => s.id === c.id)
                return (
                  <button
                    key={c.id}
                    onMouseDown={() => addCourse(c)}
                    disabled={already}
                    className={`w-full text-left px-4 py-3 text-sm hover:bg-apple-gray transition-colors ${already ? 'opacity-40' : ''}`}
                  >
                    <span className="font-semibold text-apple-text">{c.name}</span>
                    <span className="text-apple-muted ml-2">— {uni?.abbr}</span>
                  </button>
                )
              })}
            </div>
          )}
        </div>
      )}

      {selected.length === 0 ? (
        <div className="bg-apple-gray rounded-3xl p-12 text-center text-apple-muted">
          <p className="text-4xl mb-4">📊</p>
          <p className="font-semibold text-apple-text mb-1">Nothing to compare yet</p>
          <p className="text-sm">Search for a course above to get started. You can add up to 3.</p>
        </div>
      ) : (
        <div className="card overflow-hidden">
          {/* Column headers */}
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-apple-gray border-b border-apple-border">
                  <th className="py-4 px-4 text-left w-36" />
                  {selected.map(c => {
                    const uni = universities.find(u => u.id === c.universityId)
                    return (
                      <th key={c.id} className="py-4 px-4 text-center">
                        <div className="flex flex-col items-center gap-1">
                          <p className="text-xs font-bold text-apple-text leading-snug">{c.name}</p>
                          <p className="text-xs text-apple-muted">{uni?.abbr}</p>
                          <button
                            onClick={() => removeCourse(c.id)}
                            className="text-xs text-red-400 hover:text-red-600 mt-1"
                          >
                            Remove
                          </button>
                        </div>
                      </th>
                    )
                  })}
                  {Array.from({ length: MAX_COMPARE - selected.length }).map((_, i) => (
                    <th key={`empty-th-${i}`} className="py-4 px-4 text-center">
                      <p className="text-xs text-apple-muted italic">Empty slot</p>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <StatRow label="ATAR Cutoff"       values={selected.map(c => c.atarCutoff)}      highlight="min" />
                <StatRow label="IB Cutoff"         values={selected.map(c => c.ibCutoff)}         highlight="min" />
                <StatRow label="Duration"          values={selected.map(c => c.duration)} />
                <StatRow label="Median Salary"     values={selected.map(c => c.medianSalary)}     highlight="max" formatter={v => `$${(v/1000).toFixed(0)}k`} />
                <StatRow label="Employment Rate"   values={selected.map(c => c.employmentRate)}   highlight="max" formatter={v => `${v}%`} />
                <StatRow label="IB Score (2025)"   values={selected.map(c => c.ibCutoff)}         highlight="min" />
              </tbody>
            </table>
          </div>

          {/* Employers */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-0 border-t border-apple-border">
            {selected.map(c => (
              <div key={c.id} className="p-4 border-r last:border-r-0 border-apple-border">
                <p className="label mb-2">Top Employers</p>
                <ul className="space-y-1">
                  {c.topEmployers.slice(0, 4).map(e => (
                    <li key={e} className="text-xs text-apple-text flex items-center gap-1.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-apple-blue shrink-0" />
                      {e}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          {/* View detail links */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-0 border-t border-apple-border bg-apple-gray">
            {selected.map(c => (
              <div key={c.id} className="p-4 border-r last:border-r-0 border-apple-border text-center">
                <Link to={`/courses/${c.id}`} className="text-apple-blue text-xs font-semibold hover:underline">
                  View full details →
                </Link>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
