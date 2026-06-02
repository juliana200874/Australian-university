import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useState } from 'react'

export default function Navbar() {
  const [query, setQuery] = useState('')
  const [menuOpen, setMenuOpen] = useState(false)
  const navigate = useNavigate()

  function handleSearch(e) {
    e.preventDefault()
    if (query.trim()) {
      navigate(`/calculator?q=${encodeURIComponent(query.trim())}`)
      setQuery('')
    }
  }

  const navLinks = [
    { to: '/universities', label: 'Universities' },
    { to: '/fields', label: 'Majors' },
    { to: '/calculator', label: 'ATAR Calculator' },
    { to: '/compare', label: 'Compare' },
  ]

  return (
    <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-xl border-b border-apple-border">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 flex items-center justify-between h-14">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-2 font-bold text-apple-text text-lg tracking-tight">
          <span className="text-apple-blue text-2xl">🎓</span>
          <span>UniExplorer</span>
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-1">
          {navLinks.map(l => (
            <NavLink
              key={l.to}
              to={l.to}
              className={({ isActive }) =>
                `px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-apple-gray text-apple-text'
                    : 'text-apple-muted hover:text-apple-text hover:bg-apple-gray'
                }`
              }
            >
              {l.label}
            </NavLink>
          ))}
        </div>

        {/* Search */}
        <form onSubmit={handleSearch} className="hidden md:flex items-center">
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-apple-muted text-sm">🔍</span>
            <input
              type="text"
              value={query}
              onChange={e => setQuery(e.target.value)}
              placeholder="Search courses..."
              className="pl-9 pr-4 py-1.5 bg-apple-gray rounded-full text-sm text-apple-text placeholder-apple-muted outline-none focus:ring-2 focus:ring-apple-blue w-44"
            />
          </div>
        </form>

        {/* Mobile hamburger */}
        <button
          className="md:hidden p-2 text-apple-muted hover:text-apple-text"
          onClick={() => setMenuOpen(o => !o)}
          aria-label="Toggle menu"
        >
          {menuOpen ? '✕' : '☰'}
        </button>
      </div>

      {/* Mobile menu */}
      {menuOpen && (
        <div className="md:hidden border-t border-apple-border bg-white px-4 pb-4 pt-2 space-y-1">
          {navLinks.map(l => (
            <NavLink
              key={l.to}
              to={l.to}
              onClick={() => setMenuOpen(false)}
              className={({ isActive }) =>
                `block px-4 py-2 rounded-xl text-sm font-medium ${
                  isActive ? 'bg-apple-gray text-apple-text' : 'text-apple-muted'
                }`
              }
            >
              {l.label}
            </NavLink>
          ))}
        </div>
      )}
    </nav>
  )
}
