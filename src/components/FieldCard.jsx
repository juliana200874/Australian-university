import { Link } from 'react-router-dom'
import courses from '../data/courses.json'

export default function FieldCard({ field }) {
  const count = courses.filter(c => c.fieldId === field.id).length

  return (
    <Link
      to={`/fields/${field.id}`}
      className={`card block p-5 hover:scale-[1.01] transition-transform duration-150 ${field.color}`}
    >
      <div className="text-3xl mb-3">{field.icon}</div>
      <h3 className="font-semibold text-base mb-1">{field.name}</h3>
      <p className="text-xs opacity-70 line-clamp-2 mb-3">{field.description}</p>
      <p className="text-xs font-semibold opacity-60">{count} courses available</p>
    </Link>
  )
}
