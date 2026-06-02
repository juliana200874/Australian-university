import { useParams, Link } from 'react-router-dom'
import fields from '../data/fields.json'
import courses from '../data/courses.json'
import CourseCard from '../components/CourseCard.jsx'
import FieldCard from '../components/FieldCard.jsx'

export default function Fields() {
  const { fieldId } = useParams()

  // Show all fields
  if (!fieldId) {
    return (
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-12">
        <div className="mb-10">
          <p className="label text-apple-muted mb-1">Discover</p>
          <h1 className="section-title mb-2">Study Areas</h1>
          <p className="text-apple-muted text-sm">Browse courses by field of study across Australian universities.</p>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {fields.map(f => <FieldCard key={f.id} field={f} />)}
        </div>
      </div>
    )
  }

  // Show courses in a specific field
  const field = fields.find(f => f.id === fieldId)
  const fieldCourses = courses.filter(c => c.fieldId === fieldId)

  if (!field) return (
    <div className="max-w-4xl mx-auto px-4 py-20 text-center">
      <p className="text-apple-muted">Field not found.</p>
      <Link to="/fields" className="text-apple-blue text-sm mt-2 inline-block">← Back to fields</Link>
    </div>
  )

  const avgSalary = fieldCourses.length
    ? Math.round(fieldCourses.reduce((s, c) => s + c.medianSalary, 0) / fieldCourses.length)
    : 0
  const avgEmp = fieldCourses.length
    ? Math.round(fieldCourses.reduce((s, c) => s + c.employmentRate, 0) / fieldCourses.length)
    : 0
  const minAtar = fieldCourses.length ? Math.min(...fieldCourses.map(c => c.atarCutoff)) : 0
  const maxAtar = fieldCourses.length ? Math.max(...fieldCourses.map(c => c.atarCutoff)) : 0

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12">
      <Link to="/fields" className="text-apple-blue text-sm hover:underline mb-8 inline-block">← All Study Areas</Link>

      {/* Hero */}
      <div className={`rounded-3xl p-8 mb-10 ${field.color}`}>
        <div className="text-5xl mb-3">{field.icon}</div>
        <h1 className="text-3xl font-bold mb-2">{field.name}</h1>
        <p className="text-sm opacity-70">{field.description}</p>
      </div>

      {/* Summary stats */}
      {fieldCourses.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-10">
          {[
            { label: 'Courses in Database', value: fieldCourses.length },
            { label: 'ATAR Range', value: `${minAtar} – ${maxAtar}` },
            { label: 'Avg Graduate Salary', value: `$${(avgSalary / 1000).toFixed(0)}k` },
            { label: 'Avg Employment Rate', value: `${avgEmp}%` },
          ].map(s => (
            <div key={s.label} className="card p-4 text-center">
              <p className="label mb-1">{s.label}</p>
              <p className="text-2xl font-bold text-apple-blue">{s.value}</p>
            </div>
          ))}
        </div>
      )}

      {/* Course list */}
      <h2 className="section-title mb-6">{field.name} Courses</h2>
      {fieldCourses.length === 0 ? (
        <div className="bg-apple-gray rounded-2xl p-10 text-center text-apple-muted text-sm">
          No courses loaded yet for this field. More data coming soon.
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {fieldCourses.map(c => <CourseCard key={c.id} course={c} />)}
        </div>
      )}
    </div>
  )
}
