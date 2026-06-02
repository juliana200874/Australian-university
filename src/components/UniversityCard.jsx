import { Link } from 'react-router-dom'
import courses from '../data/courses.json'

const groupColors = {
  'Go8': 'bg-blue-100 text-blue-700',
  'ATN': 'bg-purple-100 text-purple-700',
  'Other': 'bg-gray-100 text-gray-600',
}

export default function UniversityCard({ university }) {
  const courseCount = courses.filter(c => c.universityId === university.id).length

  return (
    <Link to={`/universities/${university.id}`} className="card block p-5 hover:scale-[1.01] transition-transform duration-150">
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="w-12 h-12 rounded-xl bg-apple-gray flex items-center justify-center text-xl font-bold text-apple-blue">
          {university.abbr.slice(0, 2)}
        </div>
        <span className={`badge ${groupColors[university.group] || groupColors['Other']}`}>
          {university.group}
        </span>
      </div>

      <h3 className="font-semibold text-apple-text text-sm leading-snug mb-1">{university.name}</h3>
      <p className="text-xs text-apple-muted mb-3">{university.city}, {university.state}</p>

      <p className="text-xs text-apple-muted line-clamp-2 mb-4">{university.description}</p>

      <div className="flex items-center justify-between">
        <span className="text-xs text-apple-muted">
          {courseCount > 0 ? `${courseCount} courses` : 'Est. ' + university.established}
        </span>
        <span className="text-apple-blue text-xs font-semibold">Explore →</span>
      </div>
    </Link>
  )
}
