import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="border-t border-apple-border bg-apple-gray mt-20">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-10 grid grid-cols-2 md:grid-cols-4 gap-8">
        <div>
          <div className="flex items-center gap-2 mb-3">
            <span className="text-xl">🎓</span>
            <span className="font-bold text-apple-text">UniExplorer</span>
          </div>
          <p className="text-xs text-apple-muted leading-relaxed">
            Helping Year 12 students and parents make confident university decisions.
          </p>
        </div>
        <div>
          <p className="label mb-3">Explore</p>
          <ul className="space-y-2 text-sm text-apple-muted">
            <li><Link to="/universities" className="hover:text-apple-text">Universities</Link></li>
            <li><Link to="/fields" className="hover:text-apple-text">Study Areas</Link></li>
            <li><Link to="/calculator" className="hover:text-apple-text">ATAR Calculator</Link></li>
            <li><Link to="/compare" className="hover:text-apple-text">Compare Courses</Link></li>
          </ul>
        </div>
        <div>
          <p className="label mb-3">Popular Fields</p>
          <ul className="space-y-2 text-sm text-apple-muted">
            <li><Link to="/fields/medicine" className="hover:text-apple-text">Medicine</Link></li>
            <li><Link to="/fields/engineering" className="hover:text-apple-text">Engineering</Link></li>
            <li><Link to="/fields/it" className="hover:text-apple-text">IT & Computer Science</Link></li>
            <li><Link to="/fields/law" className="hover:text-apple-text">Law</Link></li>
          </ul>
        </div>
        <div>
          <p className="label mb-3">Data Sources</p>
          <p className="text-xs text-apple-muted leading-relaxed">
            Data sourced from the Graduate Outcomes Survey 2025, UAC, VTAC, QTAC, SATAC and TISC.
            Updated annually.
          </p>
          <p className="text-xs text-apple-muted mt-2">© 2026 UniExplorer</p>
        </div>
      </div>
    </footer>
  )
}
