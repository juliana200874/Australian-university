import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import Footer from './components/Footer.jsx'
import Home from './pages/Home.jsx'
import Universities from './pages/Universities.jsx'
import UniversityDetail from './pages/UniversityDetail.jsx'
import Fields from './pages/Fields.jsx'
import CourseDetail from './pages/CourseDetail.jsx'
import Calculator from './pages/Calculator.jsx'
import Compare from './pages/Compare.jsx'

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/"                      element={<Home />} />
          <Route path="/universities"          element={<Universities />} />
          <Route path="/universities/:id"      element={<UniversityDetail />} />
          <Route path="/fields"                element={<Fields />} />
          <Route path="/fields/:fieldId"       element={<Fields />} />
          <Route path="/courses/:id"           element={<CourseDetail />} />
          <Route path="/calculator"            element={<Calculator />} />
          <Route path="/compare"               element={<Compare />} />
          <Route path="*"                      element={
            <div className="text-center py-32 text-apple-muted">
              <p className="text-5xl mb-4">🎓</p>
              <p className="font-semibold text-apple-text text-lg mb-2">Page not found</p>
              <a href="/" className="text-apple-blue text-sm hover:underline">Go home →</a>
            </div>
          } />
        </Routes>
      </main>
      <Footer />
    </div>
  )
}
