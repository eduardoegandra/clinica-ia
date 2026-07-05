import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Chat from './pages/Chat'
import Conteudos from './pages/Conteudos'
import Conversas from './pages/Conversas'
import Mensagens from './pages/Mensagens'
import Agendamentos from './pages/Agendamentos'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <Routes>
          <Route path="/" element={<Chat />} />
          <Route path="/conteudos" element={<Conteudos />} />
          <Route path="/conversas" element={<Conversas />} />
          <Route path="/mensagens" element={<Mensagens />} />
          <Route path="/agendamentos" element={<Agendamentos />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App