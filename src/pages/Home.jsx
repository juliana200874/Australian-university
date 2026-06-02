import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import courses from '../data/courses.json'
import fields from '../data/fields.json'
import FieldCard from '../components/FieldCard.jsx'
import CourseCard from '../components/CourseCard.jsx'

const STATS = [
  { label: 'Universities', value: '20+' },
  { label: 'Courses', value: '22+' },
  { label: 'Fields of Study', value: '13' },
  { label: 'Years of Trend Data', value: '5' },
]

export default function Home() {
  const [atar, setAtar] = useState('')
  const navigate = useNavigate()

  function handleSearch(e) {
    e.preventDefault()
    navigate(`/calculator?atar=${atar}`)
  }

  // Featured courses — highest salary
  const featured = [...courses].sort((a, b) => b.medianSalary - a.medianSalary).slice(0, 3)

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-b from-white to-apple-gray pt-16 pb-20 px-4 text-center">
        <p className="label text-apple-blue mb-3">2025 Graduate Outcomes Survey Data</p>
        <h1 className="text-4xl sm:text-5xl md:text-6xl font-bold tracking-tight text-apple-text mb-4 leading-tight">
          Find your perfect<br />
          <span className="text-apple-blue">university course.</span>
        </h1>
        <p className="text-lg text-apple-muted max-w-xl mx-auto mb-10">
          Enter your ATAR or IB score and instantly discover every course you qualify for —
          with real salary data, employment rates and 5-year trends.
        </p>

        <form onSubmit={handleSearch} className="flex items-center justify-center gap-3 max-w-md mx-auto">
          <input
            type="number"
            min="0"
            max="99.95"
            step="0.05"
            value={atar}
            onChange={e => setAtar(e.target.value)}
            placeholder="Enter your ATAR (e.g. 85.00)"
            className="flex-1 px-5 py-3.5 rounded-full border border-apple-border text-apple-text text-sm outline-none focus:ring-2 focus:ring-apple-blue shadow-sm"
          />
          <button type="submit" className="btn-primary whitespace-nowrap">
            See Courses
          </button>
        </form>

        <p className="mt-4 text-xs text-apple-muted">
          Or <a href="/fields" className="text-apple-blue underline-offset-2 hover:underline">browse by study area</a>
          {' '}· <a href="/calculator" className="text-apple-blue underline-offset-2 hover:underline">use IB score instead</a>
        </p>
      </section>

      {/* Stats strip */}
      <section className="border-y border-apple-border bg-white">
        <div className="max-w-6xl mx-auto px-4 py-6 grid grid-cols-2 md:grid-cols-4 divide-x divide-apple-border">
          {STATS.map(s => (
            <div key={s.label} className="text-center px-4 py-2">
              <p className="text-3xl font-bold text-apple-blue">{s.value}</p>
              <p className="text-xs text-apple-muted mt-1">{s.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Browse by field */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 py-16">
        <div className="flex items-end justify-between mb-8">
          <div>
            <p className="label text-apple-muted mb-1">Discover</p>
            <h2 className="section-title">Browse by study area</h2>
          </div>
          <a href="/fields" className="text-apple-blue text-sm font-semibold hover:underline">See all →</a>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {fields.map(f => <FieldCard key={f.id} field={f} />)}
        </div>
      </section>

      {/* Featured courses */}
      <section className="bg-apple-gray py-16">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="flex items-end justify-between mb-8">
            <div>
              <p className="label text-apple-muted mb-1">Top Graduate Salaries</p>
              <h2 className="section-title">High-demand courses</h2>
            </div>
            <a href="/calculator" className="text-apple-blue text-sm font-semibold hover:underline">See all →</a>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {featured.map(c => <CourseCard key={c.id} course={c} />)}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="max-w-5xl mx-auto px-4 sm:px-6 py-20 text-center">
        <p className="label text-apple-muted mb-2">Simple</p>
        <h2 className="section-title mb-12">How UniExplorer works</h2>
        <div className="grid md:grid-cols-3 gap-8">
          {[
            { icon: '🎯', step: '1', title: 'Enter your score', desc: 'Type your ATAR or IB score to filter every course you qualify for across Australian universities.' },
            { icon: '📊', step: '2', title: 'Compare courses', desc: 'See ATAR cutoffs, median salaries, employment rates, and 5-year historical trends side by side.' },
            { icon: '🏢', step: '3', title: 'Discover careers', desc: 'Explore job titles and top employers in each field so you can picture life after graduation.' },
          ].map(item => (
            <div key={item.step} className="flex flex-col items-center">
              <div className="text-4xl mb-4">{item.icon}</div>
              <p className="text-xs font-bold text-apple-blue uppercase tracking-widest mb-1">Step {item.step}</p>
              <h3 className="font-semibold text-apple-text text-lg mb-2">{item.title}</h3>
              <p className="text-sm text-apple-muted leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA banner */}
      <section className="bg-apple-blue mx-4 sm:mx-6 mb-16 rounded-3xl p-10 text-center text-white max-w-4xl md:mx-auto">
        <h2 className="text-3xl font-bold mb-3">Ready to explore?</h2>
        <p className="text-white/80 mb-6 text-sm">Compare courses, check your ATAR eligibility, and find your future career in minutes.</p>
        <a href="/calculator" className="inline-block bg-white text-apple-blue font-semibold px-8 py-3 rounded-full text-sm hover:bg-blue-50 transition-colors">
          Try ATAR Calculator
        </a>
      </section>
    </div>
  )
}
