import { useParams, Link } from 'react-router-dom'
import courses from '../data/courses.json'
import universities from '../data/universities.json'
import fields from '../data/fields.json'
import TrendChart from '../components/TrendChart.jsx'

function generateInsight(history, key, label, formatter) {
  if (!history || history.length < 2) return null
  const first = history[0][key]
  const last = history[history.length - 1][key]
  const diff = last - first
  const years = history[history.length - 1].year - history[0].year

  if (key === 'medianSalary') {
    const pct = ((diff / first) * 100).toFixed(0)
    return diff > 0
      ? `Salary grew ${pct}% over ${years} years (${formatter(first)} → ${formatter(last)})`
      : `Salary declined ${Math.abs(pct)}% over ${years} years`
  }
  if (key === 'atarCutoff') {
    return diff > 0
      ? `Cutoff rose ${diff.toFixed(1)} points — this course is getting more competitive`
      : diff < 0
      ? `Cutoff fell ${Math.abs(diff).toFixed(1)} points since ${history[0].year}`
      : `Cutoff has been stable since ${history[0].year}`
  }
  if (key === 'employmentRate') {
    return diff > 0
      ? `Employment rate improved ${diff.toFixed(0)} percentage points since ${history[0].year}`
      : `Employment rate fell ${Math.abs(diff).toFixed(0)} points since ${history[0].year}`
  }
  return null
}

export default function CourseDetail() {
  const { id } = useParams()
  const course = courses.find(c => c.id === id)
  const uni = course ? universities.find(u => u.id === course.universityId) : null
  const field = course ? fields.find(f => f.id === course.fieldId) : null

  if (!course) return (
    <div className="max-w-4xl mx-auto px-4 py-20 text-center">
      <p className="text-apple-muted">Course not found.</p>
      <Link to="/" className="text-apple-blue text-sm mt-2 inline-block">← Back to home</Link>
    </div>
  )

  const empColor = course.employmentRate >= 90 ? 'text-green-600' : course.employmentRate >= 80 ? 'text-yellow-600' : 'text-red-600'

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-xs text-apple-muted mb-8">
        <Link to="/universities" className="hover:text-apple-blue">Universities</Link>
        <span>›</span>
        {uni && <Link to={`/universities/${uni.id}`} className="hover:text-apple-blue">{uni.abbr}</Link>}
        <span>›</span>
        <span className="text-apple-text">{course.name}</span>
      </div>

      {/* Header */}
      <div className="mb-8">
        {field && (
          <span className={`badge ${field.color} mb-3 inline-flex`}>{field.icon} {field.name}</span>
        )}
        <h1 className="text-2xl sm:text-3xl font-bold text-apple-text mb-1">{course.name}</h1>
        {uni && (
          <p className="text-apple-muted text-sm">{uni.name} · {uni.city}, {uni.state}</p>
        )}
        <p className="text-apple-muted text-sm mt-3 max-w-2xl leading-relaxed">{course.description}</p>
        <p className="text-xs text-apple-muted mt-2">⏱ Duration: {course.duration} · 📅 Data: {course.dataYear} Graduate Outcomes Survey</p>
      </div>

      {/* Key stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-10">
        {[
          { label: 'ATAR Cutoff', value: course.atarCutoff, sub: '2025', color: 'text-apple-blue' },
          { label: 'IB Cutoff', value: course.ibCutoff, sub: '2025', color: 'text-apple-blue' },
          { label: 'Median Salary', value: `$${(course.medianSalary / 1000).toFixed(0)}k`, sub: 'per year', color: 'text-apple-text' },
          { label: 'Employment Rate', value: `${course.employmentRate}%`, sub: 'within 4 months', color: empColor },
        ].map(s => (
          <div key={s.label} className="card p-5 text-center">
            <p className="label mb-1">{s.label}</p>
            <p className={`text-3xl font-bold ${s.color}`}>{s.value}</p>
            <p className="text-xs text-apple-muted mt-1">{s.sub}</p>
          </div>
        ))}
      </div>

      {/* Trend charts */}
      <div className="mb-10">
        <h2 className="section-title mb-2">5-Year Trends</h2>
        <p className="text-apple-muted text-sm mb-6">Historical data from the Graduate Outcomes Survey (2021–2025)</p>
        <div className="grid md:grid-cols-3 gap-5">
          <TrendChart
            data={course.history}
            dataKey="atarCutoff"
            label="ATAR Cutoff"
            color="#0071e3"
            insight={generateInsight(course.history, 'atarCutoff', 'ATAR')}
          />
          <TrendChart
            data={course.history}
            dataKey="medianSalary"
            label="Median Graduate Salary"
            color="#34c759"
            formatter={v => `$${(v / 1000).toFixed(0)}k`}
            insight={generateInsight(course.history, 'medianSalary', 'Salary', v => `$${(v/1000).toFixed(0)}k`)}
          />
          <TrendChart
            data={course.history}
            dataKey="employmentRate"
            label="Employment Rate (%)"
            color="#ff9f0a"
            formatter={v => `${v}%`}
            insight={generateInsight(course.history, 'employmentRate', 'Employment')}
          />
        </div>
      </div>

      {/* Job titles */}
      <div className="grid md:grid-cols-2 gap-8 mb-10">
        <div>
          <h2 className="text-lg font-semibold text-apple-text mb-4">Common Job Titles</h2>
          <div className="flex flex-wrap gap-2">
            {course.jobTitles.map(j => (
              <span key={j} className="bg-apple-gray text-apple-text text-xs font-medium px-3 py-1.5 rounded-full">{j}</span>
            ))}
          </div>
        </div>
        <div>
          <h2 className="text-lg font-semibold text-apple-text mb-4">Top Employers</h2>
          <ul className="space-y-2">
            {course.topEmployers.map(e => (
              <li key={e} className="flex items-center gap-2 text-sm text-apple-text">
                <span className="w-2 h-2 rounded-full bg-apple-blue shrink-0" />
                {e}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* CTA */}
      <div className="bg-apple-gray rounded-2xl p-6 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div>
          <p className="font-semibold text-apple-text">Interested in this course?</p>
          <p className="text-xs text-apple-muted">Compare it with other courses or check your eligibility.</p>
        </div>
        <div className="flex gap-3">
          <Link to="/compare" className="btn-secondary text-sm">Compare Courses</Link>
          {uni && (
            <a href={uni.website} target="_blank" rel="noopener noreferrer" className="btn-primary text-sm">
              Visit {uni.abbr} ↗
            </a>
          )}
        </div>
      </div>
    </div>
  )
}
