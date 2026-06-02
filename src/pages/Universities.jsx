import { useState } from 'react'
import universities from '../data/universities.json'
import UniversityCard from '../components/UniversityCard.jsx'

const STATES = ['All', 'NSW', 'VIC', 'QLD', 'WA', 'SA', 'ACT', 'TAS']
const GROUPS = ['All', 'Go8', 'ATN', 'Other']

export default function Universities() {
  const [state, setState] = useState('All')
  const [group, setGroup] = useState('All')
  const [search, setSearch] = useState('')

  const filtered = universities.filter(u => {
    if (state !== 'All' && u.state !== state) return false
    if (group !== 'All' && u.group !== group) return false
    if (search && !u.name.toLowerCase().includes(search.toLowerCase()) && !u.city.toLowerCase().includes(search.toLowerCase())) return false
    return true
  })

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-12">
      {/* Header */}
      <div className="mb-10">
        <p className="label text-apple-muted mb-1">Explore</p>
        <h1 className="section-title mb-2">Australian Universities</h1>
        <p className="text-apple-muted text-sm">{filtered.length} universities listed — click any to browse their courses.</p>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-8">
        <input
          type="text"
          placeholder="Search university..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="px-4 py-2 rounded-full border border-apple-border text-sm text-apple-text outline-none focus:ring-2 focus:ring-apple-blue"
        />

        <div className="flex gap-1 bg-apple-gray p-1 rounded-full">
          {STATES.map(s => (
            <button
              key={s}
              onClick={() => setState(s)}
              className={`px-3 py-1 rounded-full text-xs font-semibold transition-colors ${
                state === s ? 'bg-white shadow-sm text-apple-blue' : 'text-apple-muted hover:text-apple-text'
              }`}
            >
              {s}
            </button>
          ))}
        </div>

        <div className="flex gap-1 bg-apple-gray p-1 rounded-full">
          {GROUPS.map(g => (
            <button
              key={g}
              onClick={() => setGroup(g)}
              className={`px-3 py-1 rounded-full text-xs font-semibold transition-colors ${
                group === g ? 'bg-white shadow-sm text-apple-blue' : 'text-apple-muted hover:text-apple-text'
              }`}
            >
              {g}
            </button>
          ))}
        </div>
      </div>

      {/* Grid */}
      {filtered.length === 0 ? (
        <p className="text-center text-apple-muted py-20">No universities match your filters.</p>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {filtered.map(u => <UniversityCard key={u.id} university={u} />)}
        </div>
      )}
    </div>
  )
}
