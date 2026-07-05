import { Link, useLocation } from 'react-router-dom'

function Navbar() {
  const location = useLocation()

  const links = [
    { path: '/', label: 'Chat' },
    { path: '/conteudos', label: 'Conteúdos' },
    { path: '/conversas', label: 'Conversas' },
    { path: '/mensagens', label: 'Mensagens' },
    { path: '/agendamentos', label: 'Agendamentos' },
  ]

  return (
    <nav className="bg-white border-b border-slate-200 px-6 py-4 flex items-center gap-8 shadow-sm">
      <span className="font-bold text-blue-600 text-lg">Clínica Vida Plena</span>
      <div className="flex gap-6">
        {links.map((link) => (
          <Link
            key={link.path}
            to={link.path}
            className={`text-sm font-medium transition-colors ${
              location.pathname === link.path
                ? 'text-blue-600'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            {link.label}
          </Link>
        ))}
      </div>
    </nav>
  )
}

export default Navbar