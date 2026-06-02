import { useParams, Link } from 'react-router-dom'
import universities from '../data/universities.json'
import courses from '../data/courses.json'
import CourseCard from '../components/CourseCard.jsx'

const groupColors = {
  'Go8': 'bg-blue-100 text-blue-700',
  'ATN': 'bg-purple-100 text-purple-700',
  'Other': 'bg-gray-100 text-gray-600',
}

export default function UniversityDetail() {
  const { id } = useParams()
  const uni = universities.find(u => u.id === id)
  const uniCourses = courses.filter(c => c.universityId === id)

  if (!uni) return (
    <div className="max-w-4xl mx-auto px-4 py-20 text-center">
      <p className="text-apple-muted">University not found.</p>
      <Link to="/universities" className="text-apple-blue text-sm mt-2 inline-block">← Back to universities</Link>
    </div>
  )

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12">
      {/* Breadcrumb */}
      <Link to="/universities" className="text-apple-blue text-sm hover:underline mb-8 inline-block">← All Universities</Link>

      {/* Hero */}
      <div className="flex items-start gap-5 mb-10">
        <div className="w-16 h-16 rounded-2xl bg-apple-gray flex items-center justify-center text-2xl font-bold text-apple-blue shrink-0">
          {uni.abbr.slice(0, 2)}
        </div>
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="text-2xl font-bold text-apple-text">{uni.name}</h1>
            <span className={`badge ${groupColors[uni.group]}`}>{uni.group}</span>
          </div>
          <p className="text-apple-muted text-sm">{uni.city}, {uni.state} · Est. {uni.established}</p>
          <p className="text-apple-muted text-sm mt-2 max-w-2xl">{uni.description}</p>
          <a
            href={uni.website}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block mt-3 text-apple-blue text-xs font-semibold hover:underline"
          >
            Visit official website ↗
          </a>
        </div>
      </div>

      {/* Courses */}
      <div>
        <h2 className="section-title mb-2">Courses at {uni.abbr}</h2>
        <p className="text-apple-muted text-sm mb-6">{uniCourses.length} courses in our database</p>

        {uniCourses.length === 0 ? (
          <div className="bg-apple-gray rounded-2xl p-10 text-center text-apple-muted text-sm">
            No courses loaded yet for this university. More data coming soon.
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {uniCourses.map(c => <CourseCard key={c.id} course={c} showUniversity={false} />)}
          </div>
        )}
      </div>
    </div>
  )
}
