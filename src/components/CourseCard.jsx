import { Link } from 'react-router-dom'
import universities from '../data/universities.json'

export default function CourseCard({ course, showUniversity = true }) {
  const uni = universities.find(u => u.id === course.universityId)

  const empColor =
    course.employmentRate >= 90 ? 'bg-green-100 text-green-700' :
    course.employmentRate >= 80 ? 'bg-yellow-100 text-yellow-700' :
                                   'bg-red-100 text-red-700'

  return (
    <Link to={`/courses/${course.id}`} className="card block p-5 hover:scale-[1.01] transition-transform duration-150">
      {showUniversity && uni && (
        <p className="label mb-1">{uni.abbr} · {uni.state}</p>
      )}
      <h3 className="font-semibold text-apple-text text-base leading-snug mb-3">{course.name}</h3>

      <div className="flex flex-wrap gap-2 mb-4">
        {/* ATAR */}
        <div className="flex flex-col items-center bg-apple-gray rounded-xl px-3 py-2 min-w-[72px]">
          <span className="text-[10px] font-semibold text-apple-muted uppercase tracking-wider">ATAR</span>
          <span className="text-lg font-bold text-apple-blue">{course.atarCutoff}</span>
        </div>
        {/* IB */}
        <div className="flex flex-col items-center bg-apple-gray rounded-xl px-3 py-2 min-w-[72px]">
          <span className="text-[10px] font-semibold text-apple-muted uppercase tracking-wider">IB</span>
          <span className="text-lg font-bold text-apple-blue">{course.ibCutoff}</span>
        </div>
        {/* Salary */}
        <div className="flex flex-col items-center bg-apple-gray rounded-xl px-3 py-2 min-w-[72px]">
          <span className="text-[10px] font-semibold text-apple-muted uppercase tracking-wider">Salary</span>
          <span className="text-lg font-bold text-apple-text">${(course.medianSalary / 1000).toFixed(0)}k</span>
        </div>
        {/* Employment */}
        <div className={`flex flex-col items-center rounded-xl px-3 py-2 min-w-[72px] ${empColor}`}>
          <span className="text-[10px] font-semibold uppercase tracking-wider opacity-70">Employed</span>
          <span className="text-lg font-bold">{course.employmentRate}%</span>
        </div>
      </div>

      <p className="text-xs text-apple-muted line-clamp-2">{course.description}</p>

      <div className="mt-3 flex items-center justify-between">
        <span className="text-xs text-apple-muted">{course.duration}</span>
        <span className="text-apple-blue text-xs font-semibold">View details →</span>
      </div>
    </Link>
  )
}
